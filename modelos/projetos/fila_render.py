"""Renderiza planos de imagens em lote, preservando versões e progresso por item.
Uso na biblioteca: python modelos/projetos/fila_render.py pasta_dos_planos saida
Cada subpasta contém plano.json no formato de templates/plano.json.
"""
import argparse
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile

p = argparse.ArgumentParser(description=__doc__)
p.add_argument("origem",type=Path)
p.add_argument("saida",type=Path)
a=p.parse_args()
midia=Path(__file__).resolve().parents[2]/"ferramentas/midia.py"
planos=sorted(a.origem.glob("*/plano.json"))
if not planos or not midia.is_file(): p.error("Planos ou ferramenta de montagem ausentes.")
a.saida.mkdir(parents=True,exist_ok=True)
erros=0
for plano in planos:
    saida=a.saida/(plano.parent.name+".mp4")
    if saida.exists():
        feito = subprocess.run([sys.executable, str(midia), "verificar", str(saida)])
        codigo = feito.returncode
        print("Versão válida preservada:" if codigo == 0 else "Arquivo inválido preservado:", saida)
        estado = "preservado" if codigo == 0 else "saida_invalida"
    else:
        with tempfile.TemporaryDirectory(dir=a.saida) as tmp:
            master = Path(tmp) / "master.mp4"
            feito = subprocess.run([sys.executable, str(midia), "montar", str(plano), str(master)])
            if feito.returncode == 0:
                feito = subprocess.run([sys.executable, str(midia), "verificar", str(master)])
            codigo = feito.returncode
            estado = "falha"
            if codigo == 0:
                try:
                    if os.name == "nt":
                        master.rename(saida)
                    else:
                        os.link(master, saida)
                    estado = "entregue"
                except OSError as erro:
                    print(f"Falha ao promover {saida.name}: {erro}", file=sys.stderr)
                    codigo = 1
    erros += int(codigo != 0)
    with (a.saida / "progresso.jsonl").open("a", encoding="utf-8") as f:
        f.write(json.dumps({"episodio": plano.parent.name, "codigo": codigo, "estado": estado}) + "\n")
raise SystemExit(bool(erros))
