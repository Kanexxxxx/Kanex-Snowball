#!/usr/bin/env python3
"""Aplica recursos/traducoes-pt.json ao índice (recursos/indice.json) e ao acervo (recursos/acervo.json).

Skills trazidas de fora chegam com a descrição em inglês. Este passo grava a tradução em `uso`, que é o que a CLI
(Python, Node e Go), a busca e as IAs leem, e guarda o texto original em `uso_en`, que o portal mostra no botão
"Ver original em inglês". Pode rodar quantas vezes quiser: o resultado é o mesmo.

Uso:
    python -I ferramentas/aplicar_traducoes.py [--checar]

Com --checar, não grava nada e sai com erro se o índice estiver desatualizado (útil na CI).
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
INDICE = RAIZ / "recursos" / "indice.json"
ACERVO = RAIZ / "recursos" / "acervo.json"
TRADUCOES = RAIZ / "recursos" / "traducoes-pt.json"


def aplicar(indice: list[dict], traducoes: dict) -> int:
    mudou = 0
    for item in indice:
        pt = traducoes.get(item.get("nome", ""))
        if not pt or item.get("categoria") != "skill instalável":
            continue
        original = item.get("uso_en") or item.get("uso", "")
        if item.get("uso") != pt or item.get("uso_en") != original:
            item["uso_en"] = original
            item["uso"] = pt
            mudou += 1
    return mudou


def main() -> int:
    traducoes = {k: v for k, v in json.loads(TRADUCOES.read_text(encoding="utf-8")).items() if not k.startswith("_")}
    arquivos = [a for a in (INDICE, ACERVO) if a.is_file()]
    dados = {a: json.loads(a.read_text(encoding="utf-8")) for a in arquivos}
    nomes = {i.get("nome") for lista in dados.values() for i in lista}
    sem_par = sorted(set(traducoes) - nomes)
    if sem_par:
        print("Traduções sem skill no catálogo:", ", ".join(sem_par), file=sys.stderr)
    mudou = {a: aplicar(lista, traducoes) for a, lista in dados.items()}
    total = sum(mudou.values())
    if "--checar" in sys.argv[1:]:
        if total:
            print(f"{total} descrição(ões) sem tradução aplicada. Rode ferramentas/aplicar_traducoes.py.", file=sys.stderr)
            return 1
        print("Catálogo em dia com as traduções.")
        return 0
    for a, n in mudou.items():
        if n:
            a.write_text(json.dumps(dados[a], ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"{total} descrição(ões) atualizada(s); {len(traducoes)} traduções no total.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
