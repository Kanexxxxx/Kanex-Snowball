"""Prepara um cofre vazio no canal, preservando preferências existentes."""
from pathlib import Path
pasta = Path.cwd()
if not (pasta / ".canal-diretor").is_file():
    raise SystemExit("Execute na pasta de um canal.")
(pasta / ".obsidian").mkdir(exist_ok=True)
print("No Obsidian escolha Abrir pasta como cofre e selecione", pasta)
