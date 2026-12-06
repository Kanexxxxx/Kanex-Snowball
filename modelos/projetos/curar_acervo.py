"""Seleciona fontes já catalogadas por assunto e situação de direitos em CSV UTF-8.
Colunas: titulo,origem,direitos,tags. Uso: curar_acervo.py acervo.csv tema saida.csv
"""
import argparse
import csv
from pathlib import Path
p = argparse.ArgumentParser(description=__doc__)
p.add_argument("acervo",type=Path)
p.add_argument("tema")
p.add_argument("saida",type=Path)
a=p.parse_args()
campos=["titulo","origem","direitos","tags"]
with a.acervo.open(encoding="utf-8-sig",newline="") as f:
    tabela=csv.DictReader(f)
    if not set(campos).issubset(tabela.fieldnames or []):
        p.error("Colunas esperadas: "+", ".join(campos))
    itens = [r for r in tabela if r["origem"].strip() and r["direitos"].strip().casefold() in
             {"próprio","autorizado","licença verificada"} and a.tema.casefold() in
             (r["titulo"]+" "+r["tags"]).casefold()]
with a.saida.open("x",encoding="utf-8",newline="") as saida:
    w=csv.DictWriter(saida,fieldnames=campos,extrasaction="ignore")
    w.writeheader()
    w.writerows(itens)
print(len(itens),"itens selecionados. Confira a prova de direitos antes de produzir.")
