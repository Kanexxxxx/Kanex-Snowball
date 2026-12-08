"""Verificação criptográfica real (OpenSSH ssh-keygen -Y verify) e confirmação externa via GitHub API.

Separação de responsabilidades:
- Nunca confia em campos textuais arbitrários em JSON local como autenticação criptográfica.
- Verifica assinaturas SSH reais (Ed25519/RSA/ECDSA) usando OpenSSH nativo (`ssh-keygen -Y verify`).
- Verifica revisões/aprovações externas no GitHub (usuário humano com papel OWNER).
"""
from __future__ import annotations

import hashlib
import json
import os
import re
import shutil
import subprocess
import urllib.request
from os import access
from pathlib import Path

NAMESPACE_PADRAO = "kanex-snowball-aprovacao"
# Provisione a política com permissões administrativas, fora do processo do agente.
POLITICA_CHAVES = None if os.name == "nt" else Path("/etc/kanex-snowball/allowed_signers")
REPOSITORIO_OFICIAL = "Kanexxxxx/Kanex-Snowball"
RE_REPO_PR = re.compile(r"^([A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+)#([0-9]+)$")


def localizar_ssh_keygen() -> str | None:
    found = shutil.which("ssh-keygen")
    if found:
        return found
    if os.name == "nt":
        win_default = Path(os.environ.get("SystemRoot", r"C:\Windows")) / "System32" / "OpenSSH" / "ssh-keygen.exe"
        if win_default.is_file():
            return str(win_default)
    return None


def sha256_arquivo(caminho: Path) -> str:
    return hashlib.sha256(caminho.read_bytes()).hexdigest()


def verificar_assinatura_ssh(
    payload_bytes: bytes,
    assinatura_path: Path,
    allowed_signers_path: Path,
    principal: str,
    projeto_raiz: Path | None = None,
    namespace: str = NAMESPACE_PADRAO,
) -> dict:
    """Executa `ssh-keygen -Y verify` real sobre os bytes exatos do comprovante."""
    if not principal or not principal.strip():
        raise ValueError("Identidade (principal) do assinante obrigatória.")
    if assinatura_path.is_symlink() or not assinatura_path.is_file():
        raise ValueError(f"Arquivo de assinatura SSH inválido ou link simbólico: {assinatura_path}")
    if allowed_signers_path.is_symlink() or not allowed_signers_path.is_file():
        raise ValueError(f"Arquivo allowed_signers inválido ou link simbólico: {allowed_signers_path}")

    keygen = localizar_ssh_keygen()
    if not keygen:
        raise ValueError("OpenSSH ssh-keygen não encontrado para verificação criptográfica real.")

    proc = subprocess.run(
        [
            keygen,
            "-Y",
            "verify",
            "-f",
            str(allowed_signers_path.resolve()),
            "-I",
            principal.strip(),
            "-n",
            namespace,
            "-s",
            str(assinatura_path.resolve()),
        ],
        input=payload_bytes,
        capture_output=True,
        timeout=15,
    )
    stdout = proc.stdout.decode("utf-8", errors="replace").strip()
    stderr = proc.stderr.decode("utf-8", errors="replace").strip()
    if proc.returncode != 0 or f'Good "{namespace}" signature' not in stdout:
        raise ValueError(
            f"Assinatura criptográfica SSH rejeitada para '{principal}': {stderr or stdout or 'falha na verificação'}"
        )

    signers = allowed_signers_path.resolve()
    separacao_permissoes = (
        POLITICA_CHAVES is not None and signers == POLITICA_CHAVES.resolve()
        and not access(signers, os.W_OK) and not access(signers.parent, os.W_OK)
        and (projeto_raiz is None or projeto_raiz.resolve() not in signers.parents)
    )

    return {
        "verificada": True,
        "algoritmo": "openssh-sshsig",
        "principal": principal.strip(),
        "namespace": namespace,
        "assinatura_sha256": sha256_arquivo(assinatura_path),
        "allowed_signers_sha256": sha256_arquivo(allowed_signers_path),
        "separacao_permissoes": separacao_permissoes,
    }


def verificar_confirmacao_github(
    referencia_pr: str,
    artefato_sha256: str,
    aprovador_esperado: str | None = None,
    api_base: str | None = None,
) -> dict:
    """Confirma aprovação humana externa em Pull Request do GitHub vinculada ao SHA-256 do artefato."""
    m = RE_REPO_PR.fullmatch(referencia_pr.strip())
    if not m:
        raise ValueError("Referência GitHub inválida. Use o formato 'owner/repo#numero'.")
    repo, pr_num = m.group(1), m.group(2)
    base = "https://api.github.com"
    if api_base and api_base.rstrip("/") != base:
        raise ValueError("A confirmação oficial exige a API pública do GitHub.")
    if repo.casefold() != REPOSITORIO_OFICIAL.casefold():
        raise ValueError("A revisão deve pertencer ao repositório oficial do Snowball.")
    sha_alvo = artefato_sha256.strip().lower()
    if not re.fullmatch(r"[0-9a-f]{64}", sha_alvo):
        raise ValueError("SHA-256 do artefato inválido para confirmação externa.")

    headers = {"User-Agent": "Kanex-Snowball-Diretor/2.1", "Accept": "application/vnd.github+json"}
    def consultar(rota):
        req = urllib.request.Request(f"{base}/repos/{repo}/pulls/{pr_num}{rota}", headers=headers)
        with urllib.request.urlopen(req, timeout=20) as resp:
            data = resp.read(2_000_001)
        if len(data) > 2_000_000:
            raise ValueError("Resposta do GitHub excedeu o limite seguro.")
        return json.loads(data.decode("utf-8"))

    head = consultar("")["head"]["sha"]
    if not re.fullmatch(r"[0-9a-f]{40}", head):
        raise ValueError("Revisão do PR inválida.")
    decisoes = {}
    for pagina in range(1, 101):
        reviews = consultar(f"/reviews?per_page=100&page={pagina}")
        if not isinstance(reviews, list):
            raise ValueError("Resposta inesperada da API de revisões do GitHub.")
        for rev in reviews:
            if rev.get("state") in {"APPROVED", "CHANGES_REQUESTED", "DISMISSED"}:
                login = (rev.get("user") or {}).get("login", "").casefold()
                decisoes[login] = rev
        if len(reviews) < 100:
            break
    else:
        raise ValueError("Quantidade de revisões excedeu o limite da verificação.")
    papeis_confiaveis = {"OWNER"}
    for rev in decisoes.values():
        if rev.get("state") != "APPROVED" or rev.get("commit_id") != head:
            continue
        user = rev.get("user") or {}
        login = str(user.get("login", "")).strip()
        user_type = str(user.get("type", "")).strip()
        assoc = str(rev.get("author_association", "")).upper()
        body = str(rev.get("body", "")).lower()
        if user_type != "User" or assoc not in papeis_confiaveis:
            continue
        if aprovador_esperado and login.lower() != aprovador_esperado.strip().lower():
            continue
        if not re.search(rf"(?<![0-9a-f]){sha_alvo}(?![0-9a-f])", body):
            continue
        return {
            "verificada": True,
            "plataforma": "github-pr-review",
            "repositorio": repo,
            "pr": int(pr_num),
            "commit_id": head,
            "review_id": rev.get("id"),
            "aprovador_github": login,
            "papel_repositorio": assoc,
            "submitted_at": rev.get("submitted_at"),
            "separacao_permissoes": True,
        }

    raise ValueError(
        f"Nenhuma revisão APPROVED de mantenedor humano contendo o SHA-256 {sha_alvo[:12]}... encontrada em {referencia_pr}."
    )
