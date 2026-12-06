"""Busca famílias de modelos, lista arquivos e copia a família para uma pasta nova."""
import argparse
import json
import shutil
import tempfile
import unicodedata
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
def normalizar(s):
    return unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().lower()

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--buscar", default="")
    p.add_argument("--modelo")
    p.add_argument("--destino", type=Path)
    a = p.parse_args()
    catalogo = json.loads((RAIZ/"modelos/indice.json").read_text(encoding="utf-8"))
    if a.destino and not a.modelo:
        p.error("Informe --modelo para copiar.")
    for nome, item in catalogo.items():
        if a.modelo and a.modelo != nome:
            continue
        if not a.modelo and normalizar(a.buscar) not in normalizar(nome + " " + item["uso"]):
            continue
        print(nome, "—", item["uso"])
        if a.modelo:
            print("Ajuste:", item["adaptar"])
            print("Teste:", item["teste"])
            for arquivo in item["arquivos"]:
                print(" ", arquivo)
            if a.destino:
                destino = a.destino.resolve()
                if destino.exists():
                    p.error("Escolha uma pasta nova.")
                destino.parent.mkdir(parents=True, exist_ok=True)
                with tempfile.TemporaryDirectory(dir=destino.parent) as temp:
                    pasta = Path(temp)/"modelo"
                    for arquivo in item["arquivos"]:
                        src = (RAIZ/arquivo).resolve()
                        if not src.is_relative_to(RAIZ) or not src.is_file():
                            p.error("Arquivo inválido no índice.")
                        dst = pasta/src.relative_to(RAIZ)
                        dst.parent.mkdir(parents=True,exist_ok=True)
                        shutil.copy2(src,dst)
                    pasta.rename(destino)
            return
    if a.modelo:
        p.error("Modelo desconhecido. Liste sem --modelo.")

if __name__ == "__main__":
    main()
