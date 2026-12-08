"""Constrói o fallback de arquivo único para ambientes que só têm Python."""
import argparse
from io import BytesIO
from pathlib import Path
from zipfile import ZipFile, ZipInfo

RAIZ = Path(__file__).resolve().parents[1]
DESTINO = RAIZ / "setup" / "snowball.pyz"


def empacotar():
    resultado = BytesIO()
    with ZipFile(resultado, "w") as pacote:
        entradas = {
            "__main__.py": "from snowball_cli.cli import main\nraise SystemExit(main())\n",
            "LICENSE": (RAIZ / "LICENSE").read_text(encoding="utf-8"),
        }
        for nome in ("__init__.py", "cli.py", "motor.py"):
            relativo = f"snowball_cli/{nome}"
            entradas[relativo] = (RAIZ / relativo).read_text(encoding="utf-8")
        for relativo, conteudo in entradas.items():
            info = ZipInfo(relativo)
            info.create_system = 3
            info.external_attr = 0o100644 << 16
            pacote.writestr(info, conteudo.encode("utf-8"))
    return resultado.getvalue()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--conferir", action="store_true")
    args = parser.parse_args()
    dados = empacotar()
    if args.conferir:
        if DESTINO.read_bytes() != dados:
            raise SystemExit("Atualize setup/snowball.pyz com este empacotador.")
    else:
        DESTINO.write_bytes(dados)
