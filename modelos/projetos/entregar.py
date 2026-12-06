"""Copia uma entrega local e registra hashes em manifesto.json. Uso: entregar.py origem destino"""
import argparse
import hashlib
import json
import shutil
import tempfile
from pathlib import Path

p = argparse.ArgumentParser(description=__doc__)
p.add_argument("origem", type=Path)
p.add_argument("destino", type=Path)
a = p.parse_args()
origem, destino = a.origem.resolve(), a.destino.resolve()
if not origem.is_dir() or destino.exists() or destino.is_relative_to(origem):
    p.error("Use uma pasta de origem e uma pasta nova fora dela.")
destino.parent.mkdir(parents=True, exist_ok=True)
with tempfile.TemporaryDirectory(dir=destino.parent) as t:
    entrega = Path(t)/"entrega"
    entrega.mkdir()
    itens = []
    for arq in sorted(origem.rglob("*")):
        rel = arq.relative_to(origem)
        if arq.is_symlink() or not arq.resolve().is_relative_to(origem):
            p.error("A origem contém um link externo ou simbólico.")
        if any(s.startswith(".") for s in rel.parts) or arq.suffix.lower() in {".db",".sqlite",".pem",".key"}:
            p.error("Origem contém conteúdo privado ou de configuração. Selecione apenas a pasta de entregáveis.")
        if not arq.is_file():
            continue
        if rel.as_posix() == "manifesto.json":
            p.error("manifesto.json é reservado à conferência.")
        alvo = entrega/rel
        alvo.parent.mkdir(parents=True,exist_ok=True)
        digest = hashlib.sha256()
        with arq.open("rb") as entrada, alvo.open("xb") as saida:
            for pedaco in iter(lambda:entrada.read(1048576),b""):
                saida.write(pedaco)
                digest.update(pedaco)
        itens.append({"arquivo":rel.as_posix(),"sha256":digest.hexdigest()})
    if not itens:
        p.error("A pasta de origem está vazia.")
    (entrega/"manifesto.json").write_text(json.dumps({"itens":itens},indent=2,ensure_ascii=False), encoding="utf-8")
    entrega.rename(destino)
print("Entrega local:", destino)
