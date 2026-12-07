"""Verificação criptográfica real (OpenSSH ssh-keygen -Y verify) e confirmação externa via GitHub API.

Separação de responsabilidades:
- Nunca confia em campos textuais arbitrários em JSON local como autenticação criptográfica.
- Verifica assinaturas SSH reais (Ed25519/RSA/ECDSA) usando OpenSSH nativo (`ssh-keygen -Y verify`).
- Verifica revisões/aprovações externas no GitHub (usuário humano com papel OWNER/MEMBER/COLLABORATOR).
"""
from __future__ import annotations

import hashlib
import json
import os
import re
import shutil
import subprocess
import urllib.request
from pathlib import Path

NAMESPACE_PADRAO = "kanex-snowball-aprovacao"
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

    separacao_permissoes = True
    if projeto_raiz is not None:
        try:
            allowed_signers_path.resolve().relative_to(projeto_raiz.resolve())
            separacao_permissoes = False
        except ValueError:
            separacao_permissoes = True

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
    base = (api_base or os.environ.get("SNOWBALL_GITHUB_API", "https://api.github.com")).rstrip("/")
    sha_alvo = artefato_sha256.strip().lower()
    if not re.fullmatch(r"[0-9a-f]{64}", sha_alvo):
        raise ValueError("SHA-256 do artefato inválido para confirmação externa.")

    headers = {"User-Agent": "Kanex-Snowball-Diretor/2.1", "Accept": "application/vnd.github+json"}
    token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
    if token:
        headers["Authorization"] = f"Bearer {token}"

    url = f"{base}/repos/{repo}/pulls/{pr_num}/reviews"
    req = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(req, timeout=20) as resp:
        data = resp.read(2_000_001)
    if len(data) > 2_000_000:
        raise ValueError("Resposta de revisões do GitHub excedeu o limite seguro.")
    reviews = json.loads(data.decode("utf-8"))
    if not isinstance(reviews, list):
        raise ValueError("Resposta inesperada da API de revisões do GitHub.")

    papeis_confiaveis = {"OWNER", "MEMBER", "COLLABORATOR"}
    for rev in reversed(reviews):
        if str(rev.get("state", "")).upper() != "APPROVED":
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
        if sha_alvo not in body:
            continue
        return {
            "verificada": True,
            "plataforma": "github-pr-review",
            "repositorio": repo,
            "pr": int(pr_num),
            "review_id": rev.get("id"),
            "aprovador_github": login,
            "papel_repositorio": assoc,
            "submitted_at": rev.get("submitted_at"),
            "separacao_permissoes": True,
        }

    raise ValueError(
        f"Nenhuma revisão APPROVED de mantenedor humano contendo o SHA-256 {sha_alvo[:12]}... encontrada em {referencia_pr}."
    )
