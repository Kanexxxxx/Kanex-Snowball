"""Planeja e instala dependências Python numa venv para a tarefa escolhida."""
import argparse
import os
import subprocess
import sys
import venv
from pathlib import Path

PERFIS = {"basico": (), "clipes": ("numpy", "Pillow"), "quadrinhos": ("numpy", "Pillow", "opencv-python"),
           "api-de-voz": ("requests",)}

if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("projeto", type=Path)
    p.add_argument("perfil", choices=PERFIS)
    p.add_argument("--instalar", action="store_true")
    a = p.parse_args()
    projeto = a.projeto.resolve()
    if not (projeto / ".projeto-diretor").is_file():
        p.error("Escolha um projeto criado pelo Diretor.")
    deps = PERFIS[a.perfil]
    if not deps:
        print("O perfil básico usa Python e FFmpeg no PATH.")
        raise SystemExit()
    print("Dependências do perfil:", ", ".join(deps), flush=True)
    if a.instalar:
        ambiente = projeto / ".venv"
        if not ambiente.resolve().is_relative_to(projeto):
            p.error("Aponte a venv para dentro do projeto.")
        python = ambiente / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
        if not python.is_file():
            if ambiente.exists():
                p.error("A pasta .venv já existe e não contém o Python esperado.")
            venv.EnvBuilder(with_pip=True).create(ambiente)
        subprocess.run([python, "-m", "pip", "install", *deps], check=True)
        print("Python do projeto:", python)
