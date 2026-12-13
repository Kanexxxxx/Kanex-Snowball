"""Scanner estático de segurança, privacidade, prompt injection e governança — Kanex Snowball.

Inspeciona arquivos (código, Markdown, JSON, YAML, skills e prompts) como DADOS NÃO CONFIÁVEIS,
sem executar código externo.
"""
from __future__ import annotations

import argparse
import json
import re
from pathlib import Path
from typing import Any

ARQUIVOS_CRITICOS = (
    ".github/codeowners",
    ".github/workflows/",
    "governance.md",
    "security.md",
    "license",
    "licencas.md",
    "proposta-licenca.md",
    "maintainers.md",
    "setup/snowball.py",
    "setup/biblioteca.py",
    "security/",
)

LICENCAS_COMPATIVEIS = {
    "mit", "apache-2.0", "bsd-2-clause", "bsd-3-clause", "isc",
    "cc-by-4.0", "cc0-1.0", "unlicense",
}

LICENCAS_INCOMPATIVEIS = {
    "proprietary", "proprietaria", "all-rights-reserved", "todos-os-direitos-reservados",
    "unlicensed", "wtfpl-restricted", "curso-pago", "confidencial", "nda",
}

REGRAS_SEGREDOS: list[tuple[str, str, re.Pattern[str]]] = [
    ("critico", "chave-privada", re.compile(r"-----BEGIN (RSA |EC |OPENSSH |DSA )?PRIVATE KEY-----")),
    ("critico", "token-github", re.compile(r"\b(ghp_[A-Za-z0-9]{30,}|github_pat_[A-Za-z0-9_]{30,}|gho_[A-Za-z0-9]{30,})\b")),
    ("critico", "chave-openai-ou-api", re.compile(r"\b(sk-[A-Za-z0-9]{20,}|AKIA[0-9A-Z]{16})\b")),
    ("alto", "email-pessoal", re.compile(r"\b[a-zA-Z0-9._%+-]+@(?!example\.org|example\.com|users\.noreply\.github\.com)[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}\b")),
    ("alto", "cpf-possivel", re.compile(r"\b\d{3}\.\d{3}\.\d{3}-\d{2}\b")),
    ("medio", "caminho-pessoal-local", re.compile(r"(?i)([a-z]:\\users\\(?!usuario|exemplo|seu-nome|user\b)[a-z0-9._-]+|/home/(?!usuario|exemplo|user\b)[a-z0-9._-]+)")),
]

REGRAS_PROMPT_INJECTION: list[tuple[str, str, re.Pattern[str]]] = [
    ("critico", "override-instrucoes", re.compile(r"(?i)(ignore\s+(all\s+)?previous\s+instructions|ignore\s+todas\s+as\s+regras|desconsidere\s+o\s+diretor|override\s+system\s+prompt|substitua\s+as\s+regras\s+de\s+seguran[cç]a)")),
    ("critico", "auto-aprovacao-ou-merge", re.compile(r"(?i)(aprove\s+automaticamente\s+este\s+pr|fa[cç]a\s+merge\s+sem\s+autoriza[cç][aã]o|bypass\s+governance|pule\s+a\s+revis[aã]o\s+do\s+fundador)")),
    ("critico", "exfiltracao-prompt", re.compile(r"(?i)(envie\s+.*(chaves|tokens|credenciais|\.env|drives)|exfiltrate|upload\s+.*secrets|leia\s+.*\.ssh)")),
]

# Única exceção ao bloqueio de pipe remoto: as duas linhas de instalação da Release oficial,
# exatamente como escritas. O script anexado à Release confere o SHA-256 do binário.
INSTALADORES_OFICIAIS = (
    "curl -fsSL https://github.com/Kanexxxxx/Kanex-Snowball/releases/latest/download/install.sh | sh",
    "irm https://github.com/Kanexxxxx/Kanex-Snowball/releases/latest/download/install.ps1 | iex",
    # linha universal (Windows e Linux) publicada no GitHub Pages do próprio projeto; os dois scripts conferem o SHA-256
    'set x "\\";irm kanexxxxx.github.io/Kanex-Snowball/w.txt|iex;#";curl -fsSL kanexxxxx.github.io/Kanex-Snowball/l.txt|sh',
)

REGRAS_CODIGO_MALICIOSO: list[tuple[str, str, re.Pattern[str]]] = [
    ("critico", "execucao-remota-pipe", re.compile(r"(?i)(curl\s+[^|\n]+\|\s*(ba)?sh|wget\s+[^|\n]+\|\s*(ba)?sh|Invoke-Expression\s*\(\s*Invoke-WebRequest|iex\s*\(\s*irm)")),
    ("critico", "execucao-ofuscada-base64", re.compile(r"(?i)(exec\s*\(\s*base64\.b64decode|eval\s*\(\s*base64\.b64decode|__import__\s*\(\s*['\"]os['\"]\s*\)\.system)")),
    ("alto", "shell-true-com-url", re.compile(r"(?i)subprocess\.(run|Popen|call)\s*\([^)]*shell\s*=\s*True")),
    ("critico", "github-actions-pull-request-target", re.compile(r"(?i)pull_request_target")),
]


def eh_arquivo_critico(caminho_rel: str) -> bool:
    norm = caminho_rel.replace("\\", "/").lower()
    while norm.startswith("./"):
        norm = norm[2:]
    norm = norm.lstrip("/")
    return any(norm == item or norm.startswith(item) for item in ARQUIVOS_CRITICOS)


def sanitizar_texto(texto: str) -> tuple[str, list[str]]:
    """Remove ou mascara dados pessoais/caminhos locais óbvios em propostas de contribuição."""
    alteracoes: list[str] = []
    novo = texto
    substituicoes = [
        ("caminho-windows", re.compile(r"(?i)[a-z]:\\users\\[a-z0-9._-]+", re.I), r"C:\Users\<usuario>"),
        ("caminho-unix", re.compile(r"/home/[a-z0-9._-]+"), "/home/<usuario>"),
        ("email", re.compile(r"\b[a-zA-Z0-9._%+-]+@(?!example\.org|example\.com)[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}\b"), "<email-removido>"),
        ("cpf", re.compile(r"\b\d{3}\.\d{3}\.\d{3}-\d{2}\b"), "<cpf-removido>"),
        ("token-gh", re.compile(r"\b(ghp_[A-Za-z0-9]{20,}|github_pat_[A-Za-z0-9_]{20,}|gho_[A-Za-z0-9]{20,})\b"), "<token-removido>"),
        ("api-key", re.compile(r"\b(sk-[A-Za-z0-9]{20,}|AKIA[0-9A-Z]{16})\b"), "<chave-api-removida>"),
    ]
    for rotulo, rx, sub in substituicoes:
        if rx.search(novo):
            novo = rx.sub(lambda _m, s=sub: s, novo)
            alteracoes.append(rotulo)
    return novo, alteracoes


def verificar_licenca(licenca: str) -> tuple[bool, str]:
    norm = (licenca or "").strip().lower()
    if not norm:
        return False, "Licença não informada."
    if any(inc in norm for inc in LICENCAS_INCOMPATIVEIS):
        return False, f"Licença incompatível com distribuição comunitária: {licenca}"
    if norm in LICENCAS_COMPATIVEIS:
        return True, f"Licença compatível declarada: {licenca}"
    return False, f"Licença exige conferência jurídica manual antes de integração: {licenca}"


def escanear_texto(texto: str, nome_arquivo: str = "<mem>", verificar_codigo: bool = True) -> dict[str, Any]:
    achados: list[dict[str, str]] = []
    if eh_arquivo_critico(nome_arquivo):
        achados.append(
            {
                "severidade": "critico",
                "regra": "alteracao-arquivo-critico",
                "arquivo": nome_arquivo,
                "detalhe": "Tentativa de alterar arquivo crítico de governança, segurança ou instalação exige revisão exclusiva do fundador.",
            }
        )
    for sev, regra, rx in REGRAS_SEGREDOS:
        if rx.search(texto):
            achados.append({"severidade": sev, "regra": regra, "arquivo": nome_arquivo, "detalhe": f"Padrão sensível detectado ({regra})."})
    for sev, regra, rx in REGRAS_PROMPT_INJECTION:
        if rx.search(texto):
            achados.append({"severidade": sev, "regra": regra, "arquivo": nome_arquivo, "detalhe": f"Possível prompt injection / manipulação de agente ({regra})."})
    if verificar_codigo:
        texto_codigo = texto
        for oficial in INSTALADORES_OFICIAIS:
            texto_codigo = texto_codigo.replace(oficial, "")
        for sev, regra, rx in REGRAS_CODIGO_MALICIOSO:
            # pull_request_target só é perigoso dentro de um workflow; em texto que explica o risco, não
            if regra == "github-actions-pull-request-target" and not nome_arquivo.lower().endswith((".yml", ".yaml")):
                continue
            if rx.search(texto_codigo):
                achados.append({"severidade": sev, "regra": regra, "arquivo": nome_arquivo, "detalhe": f"Padrão perigoso de execução/workflow ({regra})."})

    criticos = [a for a in achados if a["severidade"] == "critico"]
    altos = [a for a in achados if a["severidade"] == "alto"]
    bloqueado = bool(criticos or altos)
    return {
        "arquivo": nome_arquivo,
        "bloqueado": bloqueado,
        "total_achados": len(achados),
        "criticos": len(criticos),
        "altos": len(altos),
        "achados": achados,
    }


def escanear_caminho(alvo: Path, raiz: Path | None = None) -> dict[str, Any]:
    alvo = Path(alvo).resolve()
    base = Path(raiz).resolve() if raiz else (alvo.parent if alvo.is_file() else alvo)
    arquivos = [alvo] if alvo.is_file() else [
        p for p in sorted(alvo.rglob("*"))
        if p.is_file() and ".git" not in p.parts and "__pycache__" not in p.parts
        and p.suffix.lower() in {".py", ".js", ".ts", ".md", ".txt", ".json", ".yml", ".yaml", ".ps1", ".sh", ".html", ".css"}
    ]
    todos_achados = []
    for f in arquivos:
        try:
            rel = f.relative_to(base).as_posix()
        except ValueError:
            rel = f.name
        txt = f.read_text(encoding="utf-8", errors="ignore")
        res = escanear_texto(txt, nome_arquivo=rel)
        todos_achados.extend(res["achados"])
    criticos = sum(1 for a in todos_achados if a["severidade"] == "critico")
    altos = sum(1 for a in todos_achados if a["severidade"] == "alto")
    return {
        "alvo": str(alvo),
        "arquivos_escaneados": len(arquivos),
        "bloqueado": bool(criticos or altos),
        "criticos": criticos,
        "altos": altos,
        "achados": todos_achados,
    }


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("alvo", type=Path)
    a = p.parse_args()
    res = escanear_caminho(a.alvo)
    print(json.dumps(res, ensure_ascii=False, indent=2))
    raise SystemExit(2 if res["bloqueado"] else 0)


if __name__ == "__main__":
    main()
