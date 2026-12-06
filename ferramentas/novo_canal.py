"""Compatibilidade com o comando de criação de canais."""
from pathlib import Path
import runpy
runpy.run_path(str(Path(__file__).with_name("novo_projeto.py")),run_name="__main__")
