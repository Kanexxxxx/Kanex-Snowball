"""Compara amostras por categoria usando nomes de colunas escolhidos pelo criador."""
import argparse
import csv
import math
import statistics
from collections import defaultdict
from pathlib import Path

p = argparse.ArgumentParser(description=__doc__)
p.add_argument("arquivo", type=Path)
p.add_argument("--grupo", required=True)
p.add_argument("--valor", required=True)
p.add_argument("--separador", default=",")
a = p.parse_args()
grupos = defaultdict(list)
with a.arquivo.open(encoding="utf-8-sig",newline="") as entrada:
    tabela = csv.DictReader(entrada, delimiter=a.separador)
    if not {a.grupo,a.valor}.issubset(tabela.fieldnames or []):
        p.error("Coluna ausente. Disponíveis: "+", ".join(tabela.fieldnames or []))
    for i,linha in enumerate(tabela,2):
        texto = linha[a.valor].strip()
        if texto:
            try:
                valor = float(texto.replace(",","."))
                if not math.isfinite(valor): raise ValueError()
            except ValueError:
                p.error(f"Valor inválido na linha {i}.")
            grupos[linha[a.grupo]].append(valor)
for nome, valores in sorted(grupos.items()):
    print(f"{nome}: n={len(valores)}, mediana={statistics.median(valores):.2f}, média={statistics.mean(valores):.2f}")
