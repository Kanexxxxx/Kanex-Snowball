"""Desenha a marca do Kanex Snowball: uma bola de neve descendo a encosta à noite.

A bola deixa um sulco que começa fino e engrossa até ela (a ideia que começou pequena),
espirra neve para trás e passa sob um céu estrelado.

Uso: python3 assets/brand/gerar_marca.py
Gera os três arquivos da marca em assets/brand/ e a cópia do portal em site/assets/rastro.svg.
Os nomes "rastro" foram mantidos para não quebrar links: o desenho é o sulco que a bola deixa.
"""
import math
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]
INCLINACAO = 0.33  # a encosta desce da esquerda para a direita
TOPO_ENCOSTA = 29.0


def chao(x: float) -> float:
    return TOPO_ENCOSTA + x * INCLINACAO


def contorno(cx, cy, r, semente=4, amp=0.018, n=14):
    """Círculo com calombos leves de neve apertada (Catmull-Rom convertido em Bézier)."""
    pts = []
    for i in range(n):
        a = 2 * math.pi * i / n + semente * 0.37
        k = 1 + amp * math.sin(i * 2.3 + semente * 1.7) * (0.6 + 0.4 * math.cos(i * 1.1 + semente))
        pts.append((cx + r * k * math.cos(a), cy + r * k * math.sin(a)))
    d = f"M{pts[0][0]:.2f} {pts[0][1]:.2f}"
    for i in range(n):
        p0, p1, p2, p3 = pts[i - 1], pts[i], pts[(i + 1) % n], pts[(i + 2) % n]
        c1 = (p1[0] + (p2[0] - p0[0]) / 6, p1[1] + (p2[1] - p0[1]) / 6)
        c2 = (p2[0] - (p3[0] - p1[0]) / 6, p2[1] - (p3[1] - p1[1]) / 6)
        d += f"C{c1[0]:.2f} {c1[1]:.2f} {c2[0]:.2f} {c2[1]:.2f} {p2[0]:.2f} {p2[1]:.2f}"
    return d + "Z"


def estrela(x, y, s):
    """Brilho de quatro pontas."""
    return (f'<path d="M{x} {y - s}Q{x} {y} {x + s} {y}Q{x} {y} {x} {y + s}'
            f'Q{x} {y} {x - s} {y}Q{x} {y} {x} {y - s}Z"/>')


def desenho(titulo: str) -> str:
    ang = math.atan(INCLINACAO)
    r = 13.2
    cx_contato = 39.0
    cx = cx_contato + r * math.sin(ang)
    cy = chao(cx_contato) - r * math.cos(ang) + 2.0  # afunda um pouco na neve, dentro do sulco

    # Sulco: começa fino lá em cima e engrossa até a bola.
    topo, fundo = [], []
    x0, x1 = 3.0, cx_contato + 3.5  # termina escondido sob a bola
    for i in range(13):
        x = x0 + (x1 - x0) * i / 12
        t = min(1.0, (x - x0) / (cx_contato - x0))
        fecha = 1.0 if x <= cx_contato else max(0.0, 1 - (x - cx_contato) / (x1 - cx_contato))
        w = (0.5 + 3.4 * t ** 1.25) * fecha  # sob a bola o sulco se fecha
        topo.append((x, chao(x) + 0.45))
        fundo.append((x, chao(x) + 0.45 + w))
    sulco = "M" + " L".join(f"{x:.2f} {y:.2f}" for x, y in topo + fundo[::-1]) + "Z"
    sombra_sulco = "M" + " L".join(f"{x:.2f} {y + 0.35:.2f}" for x, y in topo)
    beirada = "M" + " L".join(f"{x:.2f} {y + 0.55:.2f}" for x, y in fundo if x <= cx_contato - 1)

    d = contorno(cx, cy, r)
    estrelas = "".join(estrela(*e) for e in [(11, 10, 2.6), (29, 6.5, 1.8), (52, 8.5, 2.3), (6, 20.5, 1.4), (60.5, 21, 1.3)])
    pontos = "".join(f'<circle cx="{x}" cy="{y}" r="{s}"/>' for x, y, s in
                     [(19, 15, .6), (36, 11.5, .55), (45.5, 4.5, .6), (23.5, 22, .5), (58, 3.8, .5), (14, 27, .45), (3.5, 8, .5)])
    neve_espirrada = "".join(f'<circle cx="{x}" cy="{y}" r="{s}"/>' for x, y, s in
                             [(33.4, 39.6, .9), (31, 37.4, .6), (35.4, 36.8, .5), (28.8, 39.6, .45), (27, 36.8, .35), (30.2, 34.9, .3)])
    ang_g = math.degrees(ang)

    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64" role="img" aria-label="Bola de neve descendo uma encosta à noite, sob estrelas, deixando um sulco que engrossa até ela">
  <title>{titulo}</title>
  <defs>
    <linearGradient id="ceu" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="#0b1622"/>
      <stop offset=".7" stop-color="#16304a"/>
    </linearGradient>
    <linearGradient id="encosta" x1="0" y1="0" x2=".3" y2="1">
      <stop offset="0" stop-color="#f1f6fb"/>
      <stop offset="1" stop-color="#d3e0ed"/>
    </linearGradient>
    <clipPath id="ladrilho"><rect width="64" height="64" rx="12"/></clipPath>
    <clipPath id="bola"><path d="{d}"/></clipPath>
  </defs>
  <g clip-path="url(#ladrilho)">
    <rect width="64" height="64" fill="url(#ceu)"/>
    <g fill="#fdf6e3">{estrelas}</g>
    <g fill="#ffffff" opacity=".75">{pontos}</g>
    <path d="M0 {chao(0):.2f}L64 {chao(64):.2f}V64H0Z" fill="url(#encosta)"/>
    <path d="{sulco}" fill="#9cb3cc"/>
    <path d="{sombra_sulco}" fill="none" stroke="#7690ae" stroke-width=".9" stroke-linecap="round"/>
    <path d="{beirada}" fill="none" stroke="#ffffff" stroke-width="1.3" stroke-linecap="round"/>
    <ellipse cx="{cx_contato + 1:.2f}" cy="{chao(cx_contato + 1) + 2.6:.2f}" rx="7" ry="1.6" fill="#8fa8c3" opacity=".8" transform="rotate({ang_g:.1f} {cx_contato + 1:.2f} {chao(cx_contato + 1) + 2.6:.2f})"/>
    <g fill="#ffffff">{neve_espirrada}</g>
    <path d="{d}" fill="#c3d2e3"/>
    <g clip-path="url(#bola)">
      <circle cx="{cx - r * .16:.2f}" cy="{cy - r * .18:.2f}" r="{r * .95:.2f}" fill="#f8fafd"/>
      <ellipse cx="{cx + r * .3:.2f}" cy="{cy + r * 1.0:.2f}" rx="{r * .85:.2f}" ry="{r * .3:.2f}" fill="#8fa6bf" opacity=".5"/>
      <circle cx="{cx + r * .45:.2f}" cy="{cy + r * .05:.2f}" r="{r * .09:.2f}" fill="#c3d2e3" opacity=".7"/>
      <circle cx="{cx + r * .18:.2f}" cy="{cy + r * .5:.2f}" r="{r * .07:.2f}" fill="#c3d2e3" opacity=".7"/>
      <circle cx="{cx - r * .5:.2f}" cy="{cy + r * .28:.2f}" r="{r * .06:.2f}" fill="#c3d2e3" opacity=".7"/>
      <circle cx="{cx - r * .28:.2f}" cy="{cy - r * .45:.2f}" r="{r * .14:.2f}" fill="#ffffff"/>
      <path d="M{cx + r * .55:.2f} {cy - r * .62:.2f}A{r:.2f} {r:.2f} 0 0 1 {cx + r * .98:.2f} {cy - r * .05:.2f}" fill="none" stroke="#ffffff" stroke-width=".8" stroke-linecap="round" opacity=".7"/>
    </g>
  </g>
</svg>
'''


def main():
    saidas = {
        RAIZ / "assets/brand/rastro.svg": "Kanex Snowball",
        RAIZ / "assets/brand/rastro-claro.svg": "Kanex Snowball (para fundo claro)",
        RAIZ / "assets/brand/rastro-transparente.svg": "Kanex Snowball (para fundo escuro)",
        RAIZ / "site/assets/rastro.svg": "Kanex Snowball",
    }
    for caminho, titulo in saidas.items():
        caminho.write_text(desenho(titulo), encoding="utf-8")
        print(caminho.relative_to(RAIZ))


if __name__ == "__main__":
    main()
