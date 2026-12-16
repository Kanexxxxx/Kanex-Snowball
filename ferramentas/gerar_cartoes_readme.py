"""Gera os cartões em SVG do README (assets/brand/readme/).

O GitHub não deixa o README ter estilo próprio, então os cartões são imagens. O texto vira desenho (as letras
da Unbounded e da Atkinson Hyperlegible são convertidas em caminhos), para a marca aparecer igual em qualquer
aparelho sem baixar fonte. Os emojis ficam como texto e saem na fonte de emoji do próprio aparelho.

Uso:
    python3 ferramentas/gerar_cartoes_readme.py            # gera
    python3 ferramentas/gerar_cartoes_readme.py --conferir # falha se algum cartão estiver desatualizado
"""
from __future__ import annotations

import json
import random
import sys
from functools import lru_cache
import re
from pathlib import Path

from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont

RAIZ = Path(__file__).resolve().parent.parent
SAIDA = RAIZ / "assets" / "brand" / "readme"
UNBOUNDED = RAIZ / "assets" / "fonts" / "Unbounded-variavel.ttf"
ATKINSON = RAIZ / "site" / "fonts" / "atkinson-hyperlegible-latin-400-normal.woff2"
ATKINSON_NEGRITO = RAIZ / "site" / "fonts" / "atkinson-hyperlegible-latin-700-normal.woff2"

NOITE, NOITE_ALTA, NEVE, SULCO, SULCO_FUNDO = "#091320", "#1b3a58", "#eef3f8", "#9cb3cc", "#7690ae"
ESTRELA, TEXTO, APOIO, PERIGO = "#f4dfb0", "#f7fafd", "#c9d5e3", "#f0b868"
EMOJI = "'Apple Color Emoji','Segoe UI Emoji','Noto Color Emoji',sans-serif"


@lru_cache(maxsize=None)
def fonte(qual: str) -> TTFont:
    if qual == "titulo":
        f = TTFont(UNBOUNDED)
        return instantiateVariableFont(f, {"wght": 640}, inplace=False)
    return TTFont(ATKINSON_NEGRITO if qual == "negrito" else ATKINSON)


def largura(qual: str, texto: str, tam: float, espaco: float = 0) -> float:
    f = fonte(qual)
    cmap, hmtx, upm = f.getBestCmap(), f["hmtx"], f["head"].unitsPerEm
    return sum(hmtx[cmap.get(ord(c)) or cmap[ord("?")]][0] for c in texto) * tam / upm + espaco * max(0, len(texto) - 1)


GLIFOS: dict[str, str] = {}   # desenho de cada letra, uma vez por arquivo; o texto só aponta para ele


def _glifo(qual: str, g: str) -> str:
    chave = {"titulo": "u", "texto": "a", "negrito": "n"}[qual] + re.sub(r"[^A-Za-z0-9]", "_", g)
    if chave not in GLIFOS:
        f = fonte(qual)
        pen = SVGPathPen(f.getGlyphSet())
        f.getGlyphSet()[g].draw(pen)
        GLIFOS[chave] = pen.getCommands()
    return chave


def escrita(qual: str, texto: str, tam: float, x: float, y: float, cor: str, ancora: str = "start", espaco: float = 0) -> str:
    f = fonte(qual)
    cmap, hmtx, upm = f.getBestCmap(), f["hmtx"], f["head"].unitsPerEm
    if ancora != "start":
        w = largura(qual, texto, tam, espaco)
        x -= w if ancora == "end" else w / 2
    s = tam / upm
    usos = []
    for c in texto:
        g = cmap.get(ord(c)) or cmap[ord("?")]
        if c != " ":
            usos.append(f'<use href="#{_glifo(qual, g)}" x="{x / s:.0f}" y="{-y / s:.0f}"/>')
        x += hmtx[g][0] * s + espaco
    return f'<g fill="{cor}" transform="scale({s:.5f} {-s:.5f})">{"".join(usos)}</g>'


def caber(qual: str, texto: str, tam: float, max_w: float, espaco: float = 0) -> float:
    """Diminui o corpo da letra até o texto caber na largura."""
    while tam > 12 and largura(qual, texto, tam, espaco) > max_w:
        tam -= 0.5
    return tam


def quebrar(qual: str, texto: str, tam: float, max_w: float) -> list[str]:
    linhas, atual = [], ""
    for palavra in texto.split():
        teste = (atual + " " + palavra).strip()
        if atual and largura(qual, teste, tam) > max_w:
            linhas.append(atual)
            atual = palavra
        else:
            atual = teste
    if atual:
        linhas.append(atual)
    return linhas


def estrela4(x: float, y: float, r: float, cor: str = ESTRELA, op: float = 1) -> str:
    q = r * 0.22
    return (f'<path fill="{cor}" opacity="{op}" d="M{x} {y - r}Q{x + q} {y - q} {x + r} {y}Q{x + q} {y + q} {x} {y + r}'
            f'Q{x - q} {y + q} {x - r} {y}Q{x - q} {y - q} {x} {y - r}Z"/>')


def ceu(rnd: random.Random, x0: float, y0: float, w: float, h: float, n: int = 26) -> str:
    pontos = "".join(
        f'<circle cx="{x0 + rnd.random() * w:.1f}" cy="{y0 + rnd.random() * h:.1f}" r="{rnd.choice((0.7, 0.9, 1.1, 1.4))}" '
        f'fill="{ESTRELA}" opacity="{rnd.uniform(.35, .9):.2f}"/>' for _ in range(n))
    return pontos + estrela4(x0 + w * rnd.uniform(.48, .66), y0 + h * rnd.uniform(.1, .26), rnd.uniform(6, 9))


def encosta(x0: float, w: float, y_esq: float, y_dir: float, base: float, bola_t: float, bola_r: float, id_: str) -> str:
    """Neve em declive com o sulco por cima e uma bola parada nele (bola_t de 0 a 1 ao longo da encosta)."""
    y = lambda x: y_esq + (y_dir - y_esq) * (x - x0) / w
    bx = x0 + w * bola_t
    by = y(bx)
    return (
        f'<polygon fill="{SULCO}" points="{x0},{y_esq} {x0 + w},{y_dir} {x0 + w},{base} {x0},{base}"/>'
        f'<polygon fill="{NEVE}" points="{x0},{y_esq + 4} {x0 + w},{y_dir + 5} {x0 + w},{base} {x0},{base}"/>'
        f'<line x1="{x0}" y1="{y_esq + 1.5}" x2="{bx:.1f}" y2="{by + 1.5:.1f}" stroke="{ESTRELA}" stroke-width="2.5" stroke-linecap="round" opacity=".85"/>'
        f'<radialGradient id="b{id_}" cx=".36" cy=".3" r=".75"><stop offset="0" stop-color="#fff"/><stop offset=".6" stop-color="#e6edf4"/>'
        f'<stop offset="1" stop-color="{SULCO}"/></radialGradient>'
        f'<circle cx="{bx:.1f}" cy="{by - bola_r + 2:.1f}" r="{bola_r}" fill="url(#b{id_})"/>'
        f'<circle cx="{bx - bola_r * .3:.1f}" cy="{by - bola_r * 1.38 + 2:.1f}" r="{max(1.2, bola_r * .16):.1f}" fill="#fff" opacity=".9"/>'
    )


def svg(w: int, h: int, titulo: str, corpo: str, desc: str = "") -> str:
    import re
    d = f"<desc>{desc}</desc>" if desc else ""
    defs = "".join(f'<path id="{k}" d="{re.sub(r"(\d)\.\d+", r"\1", v)}"/>' for k, v in sorted(GLIFOS.items()))
    GLIFOS.clear()
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" '
            f'aria-label="{titulo}"><title>{titulo}</title>{d}<defs>{defs}</defs>{corpo}</svg>\n')


def fundo(id_: str, x: float, y: float, w: float, h: float, borda: str = "rgba(156,179,204,.28)") -> str:
    return (f'<linearGradient id="f{id_}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{NOITE}"/>'
            f'<stop offset=".7" stop-color="#11263c"/><stop offset="1" stop-color="{NOITE_ALTA}"/></linearGradient>'
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="22" fill="url(#f{id_})"/>'
            f'<rect x="{x + .75}" y="{y + .75}" width="{w - 1.5}" height="{h - 1.5}" rx="21.5" fill="none" stroke="{borda}" stroke-width="1.5"/>')


def cartao_entrada(i: int, emoji: str, titulo: str, chamada: str) -> str:
    W, H = 440, 250
    rnd = random.Random(10 + i)
    corpo = [fundo("e", 0, 0, W, H), f'<clipPath id="c"><rect width="{W}" height="{H}" rx="22"/></clipPath><g clip-path="url(#c)">',
             ceu(rnd, 0, 0, W, 150, 22)]
    corpo.append(encosta(0, W, 176 + i * 4, 214 - i * 2, H, 0.62 + i * 0.07, (9, 14, 20, 27)[i], f"e{i}"))
    corpo.append("</g>")
    corpo.append(f'<text x="30" y="68" font-size="40" font-family="{EMOJI}">{emoji}</text>')
    corpo.append(escrita("titulo", titulo, caber("titulo", titulo, 25, W - 60, -.3), 30, 116, TEXTO, espaco=-.3))
    corpo.append(escrita("texto", chamada + " ›", 20, 30, 150, ESTRELA))
    return svg(W, H, f"{titulo}: {chamada}", "".join(corpo))


ETAPAS = [
    ("✨", "Faísca", "A ideia cabe numa frase: bolo de pote para quem trabalha no centro, entregue até as 15h."),
    ("🧪", "Primeira prova", "Existe um cardápio com foto, preço e o botão do WhatsApp funcionando."),
    ("👀", "Mostrar para alguém", "Três colegas de trabalho receberam o link e um deles pediu."),
    ("🔧", "Ajustar", "O que eles estranharam, a taxa de entrega escondida, foi corrigido."),
    ("🌍", "Publicar", "O link está na bio do Instagram e os pedidos chegam por ali."),
    ("❄️", "Bola de neve", "Você sabe sozinho qual sabor testar na semana que vem."),
]


def cartao_etapas() -> str:
    W, CW, CH, G = 760, 365, 318, 30
    H = 3 * CH + 2 * G
    rnd = random.Random(7)
    corpo = []
    for k, (emoji, nome, exemplo) in enumerate(ETAPAS):
        col, lin = k % 2, k // 2
        x, y = col * (CW + G), lin * (CH + G)
        perigo = k in (2, 3)
        corpo.append(fundo(f"t{k}", x, y, CW, CH, PERIGO if perigo else "rgba(156,179,204,.28)"))
        corpo.append(f'<clipPath id="ct{k}"><rect x="{x}" y="{y}" width="{CW}" height="{CH}" rx="22"/></clipPath><g clip-path="url(#ct{k})">')
        corpo.append(ceu(rnd, x, y, CW, 120, 14))
        corpo.append(encosta(x, CW, y + CH - 70 + k * 2, y + CH - 40 - k * 3, y + CH, 0.7, 8 + k * 5, f"t{k}"))
        corpo.append("</g>")
        corpo.append(f'<circle cx="{x + 44}" cy="{y + 46}" r="20" fill="rgba(244,223,176,.14)" stroke="{ESTRELA}" stroke-width="1.5"/>')
        corpo.append(escrita("titulo", str(k + 1), 20, x + 44, y + 54, ESTRELA, ancora="middle"))
        corpo.append(f'<text x="{x + CW - 26}" y="{y + 60}" text-anchor="end" font-size="34" font-family="{EMOJI}">{emoji}</text>')
        if perigo:
            rot = "ZONA DE PERIGO"
            lw = largura("negrito", rot, 15, 1.2) + 22
            corpo.append(f'<rect x="{x + 76}" y="{y + 31}" width="{lw:.1f}" height="30" rx="15" fill="rgba(240,184,104,.16)" stroke="{PERIGO}" stroke-width="1.2"/>')
            corpo.append(escrita("negrito", rot, 15, x + 87, y + 51, PERIGO, espaco=1.2))
        corpo.append(escrita("titulo", nome, caber("titulo", nome, 26, CW - 52, -.3), x + 26, y + 112, PERIGO if perigo else TEXTO, espaco=-.3))
        for j, linha in enumerate(quebrar("texto", exemplo, 23, CW - 52)):
            corpo.append(escrita("texto", linha, 23, x + 26, y + 150 + j * 31, APOIO))
    return svg(W, H, "As seis etapas, no exemplo do bolo de pote", "".join(corpo))


def contagens() -> dict[str, int]:
    skills = len(list((RAIZ / "skills").glob("*/SKILL.md")))
    agentes = len([p for p in (RAIZ / "recursos" / "agentes").glob("*.md") if p.stem.upper() != "README"])
    pacotes = len(list((RAIZ / "pacotes").glob("*.txt")))
    vitrine = json.loads((RAIZ / "site" / "data" / "vitrine.json").read_text(encoding="utf-8"))["totais"]
    return {"skills": skills, "especialistas": agentes, "pacotes": pacotes, "itens": vitrine["itens"], "setores": vitrine["setores"]}


def cartao_numeros(c: dict[str, int]) -> str:
    W, CW, CH, G = 760, 365, 170, 30
    H = 2 * CH + G
    mil = lambda n: f"{n:,}".replace(",", ".")
    blocos = [
        ("🧩", mil(c["skills"]), "skills", "tarefas que a IA aprende"),
        ("🧑‍🎨", mil(c["especialistas"]), "especialistas", "papéis com critério próprio"),
        ("🎒", mil(c["pacotes"]), "pacotes", "prontos por tipo de projeto"),
        ("🗺️", mil(c["itens"]), "itens no catálogo", f"em {c['setores']} setores de uma empresa"),
    ]
    rnd = random.Random(3)
    corpo = []
    for k, (emoji, num, rot, apoio) in enumerate(blocos):
        x, y = (k % 2) * (CW + G), (k // 2) * (CH + G)
        corpo.append(fundo(f"n{k}", x, y, CW, CH))
        corpo.append(f'<clipPath id="cn{k}"><rect x="{x}" y="{y}" width="{CW}" height="{CH}" rx="22"/></clipPath><g clip-path="url(#cn{k})">')
        corpo.append(ceu(rnd, x, y, CW, CH, 10))
        corpo.append("</g>")
        corpo.append(escrita("titulo", num, 52, x + 26, y + 82, TEXTO, espaco=-1))
        corpo.append(f'<text x="{x + CW - 26}" y="{y + 62}" text-anchor="end" font-size="36" font-family="{EMOJI}">{emoji}</text>')
        corpo.append(escrita("negrito", rot, 23, x + 28, y + 118, ESTRELA))
        corpo.append(escrita("texto", apoio, 20, x + 28, y + 147, APOIO))
    desc = " ".join(f"{k}={v}" for k, v in c.items())
    return svg(W, H, "O que tem dentro do Kanex Snowball", "".join(corpo), desc)


ENTRADAS = [
    ("entrar-celular", "📱", "Só tenho o celular", "cole duas linhas no chat"),
    ("entrar-computador", "💻", "Tenho computador", "instale com uma linha"),
    ("entrar-catalogo", "🗺️", "Quero ver tudo", "abra o catálogo no portal"),
    ("entrar-contar", "🏁", "Terminei um projeto", "conte como foi"),
]


def gerar() -> dict[str, str]:
    arquivos = {f"{nome}.svg": cartao_entrada(i, e, t, ch) for i, (nome, e, t, ch) in enumerate(ENTRADAS)}
    arquivos["etapas.svg"] = cartao_etapas()
    arquivos["numeros.svg"] = cartao_numeros(contagens())
    return arquivos


def main() -> int:
    arquivos = gerar()
    if "--conferir" in sys.argv:
        velhos = [n for n, s in arquivos.items() if not (SAIDA / n).is_file() or (SAIDA / n).read_text(encoding="utf-8") != s]
        if velhos:
            print("Cartões do README desatualizados: " + ", ".join(velhos) + ". Rode: python3 ferramentas/gerar_cartoes_readme.py")
            return 1
        print("Cartões do README em dia.")
        return 0
    SAIDA.mkdir(parents=True, exist_ok=True)
    for nome, s in arquivos.items():
        (SAIDA / nome).write_text(s, encoding="utf-8")
        print(f"{nome}: {len(s.encode()) // 1024} KB")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
