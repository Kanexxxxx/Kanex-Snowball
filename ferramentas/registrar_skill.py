#!/usr/bin/env python3
"""Registra (ou atualiza) uma skill própria nos catálogos depois de criar ou editar skills/<nome>/SKILL.md.

Uso:
    python -I ferramentas/registrar_skill.py <nome> "<para que serve, uma frase>"
    python -I ferramentas/registrar_skill.py --atualizar-sha        # recalcula o SHA de todas

O que faz:
  - cria skills/<nome>/LICENSE (MIT, Kanex Snowball) se faltar;
  - grava/atualiza a entrada em recursos/atribuicoes-skills.json e recursos/indice.json com o SHA-256 do SKILL.md;
  - com --atualizar-sha, recalcula também o SHA das skills de terceiros em recursos/acervo.json;
  - depois rode ferramentas/gerar_catalogo.py, gerar_vitrine.py e gerar_creditos_terceiros.py.
"""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
ATRIB = RAIZ / "recursos" / "atribuicoes-skills.json"
INDICE = RAIZ / "recursos" / "indice.json"
ACERVO = RAIZ / "recursos" / "acervo.json"
LICENCA_MIT = """MIT License

Copyright (c) 2026 Kanex

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
"""


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes().replace(b"\r\n", b"\n")).hexdigest()


def salvar(path: Path, dados: list) -> None:
    path.write_text(json.dumps(dados, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def registrar(nome: str, uso: str) -> None:
    pasta = RAIZ / "skills" / nome
    manifesto = pasta / "SKILL.md"
    if not manifesto.is_file():
        raise SystemExit(f"Crie primeiro {manifesto.relative_to(RAIZ)}")
    licenca = pasta / "LICENSE"
    if not licenca.exists():
        licenca.write_text(LICENCA_MIT, encoding="utf-8")
    base = {
        "nome": nome, "categoria": "skill instalável", "uso": uso, "versao": "edição no repositório",
        "licenca": "MIT", "validacao": "Conteúdo original da biblioteca", "sha256_manifesto": sha(manifesto),
        "aviso": f"skills/{nome}/LICENSE", "caminho": f"skills/{nome}/SKILL.md",
        "compatibilidade": "Assistentes que leem SKILL.md. Confira dependências e sistema aceito no manifesto.",
    }
    for arquivo, extra in ((ATRIB, {"fonte": "Agente / Kanex"}),
                           (INDICE, {"fonte": f"skills/{nome}/SKILL.md", "origem": "Agente / Kanex"})):
        dados = json.loads(arquivo.read_text(encoding="utf-8"))
        entrada = {**base, **extra}
        for i, item in enumerate(dados):
            if item.get("nome") == nome and item.get("categoria", "skill instalável") == "skill instalável":
                dados[i] = {**item, **entrada}
                break
        else:
            dados.append(entrada)
        salvar(arquivo, dados)
    print(f"skills/{nome} registrada (sha256 {base['sha256_manifesto'][:12]}…)")


def atualizar_sha() -> None:
    for arquivo in (ATRIB, INDICE, ACERVO):
        if not arquivo.is_file():
            continue
        dados = json.loads(arquivo.read_text(encoding="utf-8"))
        for item in dados:
            if item.get("categoria", "skill instalável") == "skill instalável" and item.get("caminho"):
                caminho = RAIZ / item["caminho"]
                if caminho.is_file():
                    item["sha256_manifesto"] = sha(caminho)
        salvar(arquivo, dados)
    print("SHA-256 recalculados.")


if __name__ == "__main__":
    if sys.argv[1:] == ["--atualizar-sha"]:
        atualizar_sha()
    elif len(sys.argv) == 3:
        registrar(sys.argv[1], sys.argv[2])
    else:
        raise SystemExit(__doc__)
