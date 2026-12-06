"""Valida os insumos de um projeto por caminho relativo e hash SHA-256 esperado."""
import argparse
import hashlib
import json
from pathlib import Path

def verificar(manifesto):
    raiz = manifesto.resolve().parent
    itens = json.loads(manifesto.read_text(encoding="utf-8-sig"))["itens"]
    if not itens:
        raise ValueError("Inclua ao menos um insumo.")
    erros = []
    for item in itens:
        caminho = (raiz / item["arquivo"]).resolve()
        if not caminho.is_relative_to(raiz) or not caminho.is_file():
            erros.append(f"Ausente ou fora do projeto: {item['arquivo']}")
            continue
        h = hashlib.sha256()
        with caminho.open("rb") as f:
            for bloco in iter(lambda: f.read(1048576), b""):
                h.update(bloco)
        if h.hexdigest() != item["sha256"]:
            erros.append(f"Conteúdo alterado: {item['arquivo']}")
    return erros

if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("manifesto",type=Path)
    erros = verificar(p.parse_args().manifesto)
    print("\n".join(erros) if erros else "Insumos conferidos.")
    raise SystemExit(bool(erros))
