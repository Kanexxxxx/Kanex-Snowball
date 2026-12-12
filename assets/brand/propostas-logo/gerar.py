import math, pathlib
OUT = pathlib.Path(__file__).resolve().parent
for f in OUT.glob("*.svg"): f.unlink()

def bola(cx, cy, r, seed=1, amp=0.03, n=14):
    """Contorno de neve compactada: círculo com calombos suaves (Catmull-Rom -> Bézier)."""
    pts = []
    for i in range(n):
        a = 2*math.pi*i/n + seed*0.37
        k = 1 + amp*math.sin(i*2.3 + seed*1.7) * (0.6 + 0.4*math.cos(i*1.1+seed))
        pts.append((cx + r*k*math.cos(a), cy + r*k*math.sin(a)))
    d = f"M{pts[0][0]:.2f} {pts[0][1]:.2f}"
    for i in range(n):
        p0, p1, p2, p3 = pts[i-1], pts[i], pts[(i+1)%n], pts[(i+2)%n]
        c1 = (p1[0]+(p2[0]-p0[0])/6, p1[1]+(p2[1]-p0[1])/6)
        c2 = (p2[0]-(p3[0]-p1[0])/6, p2[1]-(p3[1]-p1[1])/6)
        d += f"C{c1[0]:.2f} {c1[1]:.2f} {c2[0]:.2f} {c2[1]:.2f} {p2[0]:.2f} {p2[1]:.2f}"
    return d + "Z"

def neve(id_, cx, cy, r, seed=1, amp=0.03, claro="#f7f9fc", sombra="#c3d2e3", funda="#8fa6bf", grumos=True):
    """Bola de neve com sombra em meia-lua, contato escuro embaixo e grumos de neve."""
    d = bola(cx, cy, r, seed, amp)
    g = [f'<clipPath id="{id_}"><path d="{d}"/></clipPath>',
         f'<path d="{d}" fill="{sombra}"/>',
         f'<g clip-path="url(#{id_})">',
         f'<circle cx="{cx-r*.16:.2f}" cy="{cy-r*.18:.2f}" r="{r*.95:.2f}" fill="{claro}"/>',
         f'<ellipse cx="{cx+r*.25:.2f}" cy="{cy+r*1.02:.2f}" rx="{r*.9:.2f}" ry="{r*.32:.2f}" fill="{funda}" opacity=".55"/>']
    if grumos:
        for (dx, dy, rr, cor) in [(.45,.05,.09,sombra),(.2,.48,.07,sombra),(-.48,.28,.06,sombra),(-.25,-.45,.13,"#ffffff"),(.05,-.6,.07,"#ffffff")]:
            g.append(f'<circle cx="{cx+dx*r:.2f}" cy="{cy+dy*r:.2f}" r="{rr*r:.2f}" fill="{cor}" opacity=".6"/>')
    g.append("</g>")
    return "\n  ".join(g)

def svg(nome, titulo, rotulo, corpo):
    (OUT/nome).write_text(f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64" role="img" aria-label="{rotulo}">
  <title>Kanex Snowball · {titulo}</title>
  {corpo}
</svg>
''', encoding="utf-8")

# 1. Rolando na encosta: a bola desce e deixa um sulco que engrossa
svg("1-rolando.svg", "Proposta 1 · Rolando", "Bola de neve descendo uma encosta nevada e deixando um sulco que engrossa", f'''<rect width="64" height="64" rx="12" fill="#10202f"/>
  <g fill="#ffffff"><circle cx="12" cy="11" r="1.1"/><circle cx="22" cy="6.5" r=".8"/><circle cx="7" cy="22" r=".8"/><circle cx="17" cy="18" r=".6"/></g>
  <path d="M0 30L64 50V64H0Z" fill="#e9f0f7"/>
  <path d="M2 31Q18 36.5 38 42.5L38 45Q18 39 2 32Z" fill="#b6c8dc"/>
  {neve("b1", 42, 30.5, 13.5, seed=2)}''')

# 2. Neve compactada: a bola sozinha, com calombos de neve apertada na mão
svg("2-neve-compactada.svg", "Proposta 2 · Neve compactada", "Bola de neve feita à mão, com calombos e grumos de neve", f'''<rect width="64" height="64" rx="12" fill="#e4572e"/>
  <ellipse cx="33" cy="54" rx="17" ry="3.2" fill="#a83a1c" opacity=".55"/>
  {neve("b2", 32, 31, 20, seed=5, amp=.04)}''')

# 3. Espiral: as camadas que a bola junta enquanto rola, vistas de lado
svg("3-espiral.svg", "Proposta 3 · Espiral", "Bola de neve vista de lado, mostrando a espiral das camadas que ela juntou rolando", f'''<rect width="64" height="64" rx="12" fill="#14382c"/>
  <path d="M4 54H60" stroke="#e9f0f7" stroke-width="5" stroke-linecap="round"/>
  {neve("b3", 32, 31, 20, seed=3, amp=.025, grumos=False)}
  <path d="M32 31m-2.5 0a2.5 2.5 0 1 1 5 0a5.5 5.5 0 0 1-11 0a9 9 0 0 1 18 0a12.5 12.5 0 0 1-25 0a16 16 0 0 1 31.5-3" fill="none" stroke="#9fb4cb" stroke-width="2" stroke-linecap="round"/>''')

# 4. Crescendo: três bolas de neve, cada uma maior, descendo ao pôr do sol
svg("4-crescendo.svg", "Proposta 4 · Crescendo", "Três bolas de neve descendo uma encosta, cada uma maior que a anterior", f'''<rect width="64" height="64" rx="12" fill="#f0a531"/>
  <path d="M0 34L64 52V64H0Z" fill="#f6f8fb"/>
  <path d="M0 36L64 54" stroke="#cbd8e6" stroke-width="1.5"/>
  {neve("b4a", 9, 33.2, 3.6, seed=1, grumos=False)}
  {neve("b4b", 21, 34, 6.2, seed=4, grumos=False)}
  {neve("b4c", 43, 32.5, 14, seed=6)}''')

# 5. Floco no centro: a bola de neve com um floco marcado, herdeira da Rastro
floco = "".join(f'<path d="M0 0V-7M0 -4.2l-2 -1.6M0 -4.2l2 -1.6" transform="rotate({a})"/>' for a in range(0,360,60))
svg("5-floco.svg", "Proposta 5 · Floco", "Bola de neve com um floco de neve marcado, sobre um rastro dourado", f'''<rect width="64" height="64" rx="12" fill="#0b111b"/>
  <path d="M5 54Q20 53.2 38 51.2V55Q20 54.8 5 54.6Z" fill="#edd3a2"/>
  {neve("b5", 39, 34, 17.5, seed=7, amp=.025, grumos=False)}
  <g transform="translate(35 29)" fill="none" stroke="#a9bdd3" stroke-width="1.6" stroke-linecap="round">{floco}</g>''')
print(sorted(p.name for p in OUT.glob("*.svg")))
