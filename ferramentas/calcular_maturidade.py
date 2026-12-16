#!/usr/bin/env python3
"""Grava `nivel_maturidade` (0 a 4) em recursos/indice.json e recursos/acervo.json.

A escala é a mesma de knowledge/generation-1/padroes-fundacao.md, com regras que qualquer um confere:

    0  referência: só um link, nada no kit
    1  analisado: ferramenta, modelo ou serviço de fora, descrito no catálogo com custo e requisito
    2  integrado: está no kit e pode ser instalado (skill sem LICENSE própria cai para 1)
    3  aprofundado: integrado e com instruções de verdade (SKILL.md ou agente com 900 caracteres ou mais;
       scripts do próprio projeto que existem no repositório)
    4  validado: aprofundado e citado por um teste automático em tests/

Pode rodar quantas vezes quiser: o resultado é o mesmo.

Uso:
    python -I ferramentas/calcular_maturidade.py [--checar]

Com --checar, não grava nada e sai com erro se algum nível estiver desatualizado (útil na CI).
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
ARQUIVOS = [RAIZ / "recursos" / "indice.json", RAIZ / "recursos" / "acervo.json"]
MINIMO_APROFUNDADO = 900


def _textos_dos_testes() -> str:
    # o teste desta própria regra cita nomes de exemplo e não conta como teste deles
    arquivos = [p for p in sorted((RAIZ / "tests").glob("*.py")) if p.name != "test_maturidade.py"]
    return "\n".join(p.read_text(encoding="utf-8", errors="replace") for p in arquivos)


def _citado(nome: str, testes: str) -> bool:
    """O nome aparece num teste como caminho (skills/<nome>, agentes/<nome>) ou, se tiver hífen, entre aspas.

    Nomes de uma palavra só (setup, access) precisam do caminho: entre aspas eles também são palavras comuns.
    """
    n = re.escape(nome)
    if re.search(r"(skills|agentes)/" + n + r"(?![\w-])", testes):
        return True
    return "-" in nome and re.search(r"[\"'`]" + n + r"[\"'`]", testes) is not None


def nivel(item: dict, testes: str) -> int:
    if item.get("referencia"):
        return 0
    categoria = item.get("categoria", "")
    nome = item.get("nome", "")
    fonte = str(item.get("fonte", ""))
    if categoria == "skill instalável":
        pasta = RAIZ / "skills" / nome
        md = pasta / "SKILL.md"
        if not md.is_file():
            return 0
        if not (pasta / "LICENSE").is_file():
            return 1
        if len(md.read_text(encoding="utf-8-sig")) < MINIMO_APROFUNDADO:
            return 2
        return 4 if _citado(nome, testes) else 3
    if categoria == "agente por pacote":
        md = RAIZ / "recursos" / "agentes" / f"{nome}.md"
        if not md.is_file():
            return 0
        if len(md.read_text(encoding="utf-8-sig")) < MINIMO_APROFUNDADO:
            return 2
        return 4 if _citado(nome, testes) else 3
    if fonte and not fonte.startswith(("http://", "https://")):
        caminho = RAIZ / fonte
        if not caminho.exists():
            return 0
        return 4 if caminho.name in testes else 3  # nome de arquivo com extensão já é específico
    return 1


def main() -> int:
    testes = _textos_dos_testes()
    mudou_total = 0
    for arquivo in [a for a in ARQUIVOS if a.is_file()]:
        dados = json.loads(arquivo.read_text(encoding="utf-8"))
        mudou = 0
        for item in dados:
            n = nivel(item, testes)
            if item.get("nivel_maturidade") != n:
                item["nivel_maturidade"] = n
                mudou += 1
        mudou_total += mudou
        if mudou and "--checar" not in sys.argv[1:]:
            arquivo.write_text(json.dumps(dados, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    if "--checar" in sys.argv[1:]:
        if mudou_total:
            print(f"{mudou_total} nível(is) de maturidade desatualizado(s). Rode ferramentas/calcular_maturidade.py.",
                  file=sys.stderr)
            return 1
        print("Níveis de maturidade em dia.")
        return 0
    print(f"{mudou_total} nível(is) de maturidade atualizado(s).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
