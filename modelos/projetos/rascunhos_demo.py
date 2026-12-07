"""Gera rascunhos locais para revisar uma automação. Usa identificadores fictícios."""
import argparse
import csv
import json
from pathlib import Path
from string import Template

if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("dados", type=Path, help="CSV com id,estado")
    p.add_argument("modelo", type=Path, help="Texto UTF-8 com ${id} e ${estado}")
    p.add_argument("saida", type=Path)
    a = p.parse_args()
    texto = Template(a.modelo.read_text(encoding="utf-8-sig"))
    vistos = set()
    linhas = []
    with a.dados.open(encoding="utf-8-sig",newline="") as f:
        tabela = csv.DictReader(f)
        if not {"id","estado"}.issubset(tabela.fieldnames or []):
            p.error("Forneça as colunas id e estado.")
        for r in tabela:
            ident = (r["id"] or "").strip()
            estado = (r["estado"] or "").strip()
            if not ident or not estado:
                p.error("Linha com id ou estado vazio.")
            if "@" in ident:
                p.error("Use um identificador fictício sem endereço de e-mail.")
            if ident in vistos or estado.casefold() == "opt-out":
                continue
            vistos.add(ident)
            linhas.append({"id":ident,"mensagem":texto.substitute(id=ident, estado=estado)})
    with a.saida.open("x",encoding="utf-8") as f:
        json.dump(linhas,f,ensure_ascii=False,indent=2)
    print(len(linhas),"rascunhos para revisão local.")
