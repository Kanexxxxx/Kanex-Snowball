"""Gera o banner 1280x640 (prévia social do GitHub) da marca Rastro.

Fundo: último quadro da animação da marca (`assets/brand/bola-de-neve.jpg`). Texto: a frase de coragem e o lema do projeto.

Uso: python -I ferramentas/gerar_banner_rastro.py [saida.jpg]
O fundo é o último quadro de `ferramentas/animacao-marca/gerar.mjs`; rode a animação antes.
Fontes: Georgia e Segoe UI (Windows). Sem elas, usa DejaVu Serif e DejaVu Sans, comuns no Linux.
Para outras fontes, aponte SNOWBALL_FONTES para uma pasta com georgia.ttf, segoeui.ttf e segoeuib.ttf.
"""
import os
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

RAIZ = Path(__file__).resolve().parents[1]
FUNDO = RAIZ / "assets/brand/bola-de-neve.jpg"
SAIDA = Path(sys.argv[1]) if len(sys.argv) > 1 else RAIZ / "assets/brand/banner-rastro.jpg"
FONTES = Path(os.environ.get("SNOWBALL_FONTES") or (Path(os.environ.get("WINDIR", "C:/Windows")) / "Fonts"))

L, A = 1280, 640
TINTA = (6, 9, 15)
TEXTO = (238, 243, 248)
OURO = (237, 211, 162)
APAGADO = (176, 188, 204)

FRASE = "Coragem é colocar uma ideia à prova e aprender antes que o medo decida por você."
LEMA = "Criado por um. Aprimorado por muitos. Construído para todos."


def fonte(nome: str, tamanho: int) -> ImageFont.FreeTypeFont:
    caminho = FONTES / nome
    if not caminho.is_file():
        reserva = {"georgia.ttf": "DejaVuSerif.ttf", "segoeui.ttf": "DejaVuSans.ttf", "segoeuib.ttf": "DejaVuSans-Bold.ttf"}
        caminho = Path("/usr/share/fonts/truetype/dejavu") / reserva.get(nome, nome)
    if not caminho.is_file():
        sys.exit(f"Fonte ausente: {nome}. Defina SNOWBALL_FONTES.")
    return ImageFont.truetype(str(caminho), tamanho)


def quebrar(texto: str, f: ImageFont.FreeTypeFont, largura: int) -> list[str]:
    linhas, atual = [], ""
    for palavra in texto.split():
        teste = f"{atual} {palavra}".strip()
        if f.getlength(teste) <= largura or not atual:
            atual = teste
        else:
            linhas.append(atual)
            atual = palavra
    return linhas + [atual]


def main() -> None:
    fundo = Image.open(FUNDO).convert("RGB")
    escala = L / fundo.width
    fundo = fundo.resize((L, round(fundo.height * escala)), Image.LANCZOS)
    topo = max(0, (fundo.height - A) // 2)
    img = fundo.crop((0, topo, L, topo + A))

    # Escurece a esquerda para o texto; a bola e o rastro ficam à direita.
    veu = Image.new("L", (L, A))
    px = veu.load()
    for x in range(L):
        t = min(1.0, x / (L * 0.8))
        alfa = int(240 * (1 - t) ** 1.2)
        for y in range(A):
            px[x, y] = alfa
    img = Image.composite(Image.new("RGB", (L, A), TINTA), img, veu)

    d = ImageDraw.Draw(img)
    x0 = 88
    rotulo = fonte("segoeuib.ttf", 22)
    d.text((x0, 112), "KANEX SNOWBALL", font=rotulo, fill=OURO, spacing=0)

    titulo = fonte("georgia.ttf", 50)
    y = 168
    for linha in quebrar(FRASE, titulo, 600):
        d.text((x0, y), linha, font=titulo, fill=TEXTO)
        y += 64

    d.line((x0, y + 26, x0 + 72, y + 26), fill=OURO, width=3)
    d.text((x0, y + 48), LEMA, font=fonte("segoeui.ttf", 24), fill=APAGADO)

    SAIDA.parent.mkdir(parents=True, exist_ok=True)
    img.save(SAIDA, "JPEG", quality=88, optimize=True, progressive=True)
    print(f"{SAIDA} {img.width}x{img.height}")


if __name__ == "__main__":
    main()
