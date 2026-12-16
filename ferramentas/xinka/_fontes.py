"""Carrega fontes TrueType com alternativa quando o caminho original não existe.

Os montadores do Xinka nasceram no Windows e pedem fontes como
C:\\Windows\\Fonts\\Inkfree.ttf. Em Linux e Mac esse caminho não existe e o
script parava com OSError. Aqui a ordem é:

1. o caminho pedido, como está (no Windows nada muda);
2. o mesmo nome de arquivo nas pastas de fontes conhecidas do sistema;
3. uma fonte livre (OFL) que já vem no repositório, com peso parecido;
4. a fonte padrão do Pillow.

Quando cai do passo 1, avisa uma vez no terminal qual fonte foi usada.
"""
import os
import sys
from functools import lru_cache
from pathlib import Path

from PIL import ImageFont

RAIZ = Path(__file__).resolve().parents[2]
LIVRES = RAIZ / "skills" / "canvas-design" / "canvas-fonts"

PASTAS = [
    Path(os.environ.get("WINDIR", "C:/Windows")) / "Fonts",
    Path.home() / "AppData/Local/Microsoft/Windows/Fonts",
    Path("/usr/share/fonts"), Path("/usr/local/share/fonts"),
    Path.home() / ".fonts", Path.home() / ".local/share/fonts",
    Path("/Library/Fonts"), Path("/System/Library/Fonts"), Path.home() / "Library/Fonts",
]

_avisadas = set()


@lru_cache(maxsize=None)
def _procurar(nome):
    alvo = nome.lower()
    for pasta in PASTAS:
        if not pasta.is_dir():
            continue
        for arq in pasta.rglob("*"):
            if arq.name.lower() == alvo:
                return str(arq)
    return None


def _substituta(nome):
    base = nome.lower()
    negrito = any(m in base for m in ("bd", "bold", "b.ttf", "z.ttf", "black"))
    candidatas = ["WorkSans-Bold.ttf", "Outfit-Bold.ttf"] if negrito else ["WorkSans-Regular.ttf", "Outfit-Regular.ttf"]
    for c in candidatas:
        if (LIVRES / c).exists():
            return str(LIVRES / c)
    return _procurar("DejaVuSans-Bold.ttf" if negrito else "DejaVuSans.ttf")


def _avisar(pedida, usada):
    if pedida not in _avisadas:
        _avisadas.add(pedida)
        print(f"[fontes] {pedida} não encontrada; usando {usada}", file=sys.stderr)


def fonte_ttf(caminho, tamanho):
    """Mesmo uso de ImageFont.truetype(caminho, tamanho), com alternativa."""
    caminho = str(caminho)
    try:
        return ImageFont.truetype(caminho, tamanho)
    except OSError:
        pass
    nome = Path(caminho.replace("\\", "/")).name
    for alternativa in (_procurar(nome), _substituta(nome)):
        if alternativa:
            _avisar(caminho, alternativa)
            return ImageFont.truetype(alternativa, tamanho)
    _avisar(caminho, "fonte padrão do Pillow")
    try:
        return ImageFont.load_default(size=tamanho)
    except TypeError:  # Pillow antigo, sem tamanho
        return ImageFont.load_default()
