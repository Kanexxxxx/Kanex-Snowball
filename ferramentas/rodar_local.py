"""Executa uma ferramenta do projeto e grava logs para retomar com pouco contexto."""
import argparse
import json
import os
import subprocess
import sys
import time
from pathlib import Path


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--perfil", choices=["compartilhado","dedicado"], default="compartilhado")
    p.add_argument("id")
    p.add_argument("script")
    p.add_argument("argumentos", nargs=argparse.REMAINDER)
    a = p.parse_args()
    raiz = Path.cwd().resolve()
    if not (raiz / ".projeto-diretor").is_file() or not a.id.isascii() or not a.id.replace("-", "").replace("_", "").isalnum():
        p.error("Execute dentro do projeto e use um ID com letras, números, hífen ou sublinhado.")
    script = (raiz / a.script).resolve()
    if not script.is_relative_to(raiz) or not script.is_file() or script.suffix != ".py":
        p.error("Informe um script Python do projeto.")
    log = raiz / "fila" / ("execucao-" + a.id)
    if not log.resolve().is_relative_to(raiz):
        p.error("A pasta de log precisa ficar no projeto.")
    log.mkdir(parents=True, exist_ok=False)
    inicio = time.monotonic()
    flags = 0
    prefixo = []
    if a.perfil == "compartilhado":
        if os.name == "nt":
            flags = subprocess.BELOW_NORMAL_PRIORITY_CLASS
        elif hasattr(os, "nice"):
            import shutil
            if shutil.which("nice"):
                prefixo = ["nice", "-n", "10"]
    with (log / "saida.log").open("wb") as arquivo:
        resultado = subprocess.run([*prefixo, sys.executable, str(script), *a.argumentos],
                                   stdout=arquivo, stderr=subprocess.STDOUT, creationflags=flags)
    (log / "resultado.json").write_text(json.dumps({"codigo":resultado.returncode,
        "segundos":round(time.monotonic()-inicio,2),"perfil":a.perfil},indent=2),encoding="utf-8")
    print("Registro:", log)
    raise SystemExit(resultado.returncode)
