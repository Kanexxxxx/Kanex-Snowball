"""Detecta quadros (calhas brancas) e balões (manchas brancas com texto dentro) numa tirinha.
Gera <pasta>/deteccao.json e <pasta>/evidence/deteccao.jpg com números. Uso: detectar_baloes.py <pasta> [calha=branca|escura]"""
import sys, json
from pathlib import Path
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
import sys as _sys; from pathlib import Path as _Path
_sys.path.insert(0, str(_Path(__file__).resolve().parent))
from _fontes import fonte_ttf  # carrega a fonte com alternativa fora do Windows
P = Path(sys.argv[1]); modo = sys.argv[2] if len(sys.argv) > 2 else 'branca'
im = Image.open(P / 'material/tirinha.png').convert('RGB'); a = np.asarray(im); H, W = a.shape[:2]
lum = a.astype(int).min(axis=2) if modo == 'branca' else a.astype(int).max(axis=2)
def calhas(v, lim, minlen):
    ok = v; seg = []; i = 0
    while i < len(ok):
        if not ok[i]:
            j = i
            while j < len(ok) and not ok[j]: j += 1
            if j - i >= minlen: seg.append((i, j))
            i = j
        else: i += 1
    return seg
cond = (lum > 240) if modo == 'branca' else (lum < 40)
linhas = calhas(cond.mean(axis=1) > .985, 0, 60)
quadros = []
for y0, y1 in linhas:
    faixa = cond[y0:y1]
    for x0, x1 in calhas(faixa.mean(axis=0) > .985, 0, 60):
        quadros.append([x0, y0, x1, y1])
# aperta cada quadro até a borda preta
q2 = []
for x0, y0, x1, y1 in quadros:
    sub = cond[y0:y1, x0:x1]
    rows = np.where(sub.mean(axis=1) < .985)[0]; cols = np.where(sub.mean(axis=0) < .985)[0]
    if len(rows) and len(cols): q2.append([int(x0 + cols[0]), int(y0 + rows[0]), int(x0 + cols[-1] + 1), int(y0 + rows[-1] + 1)])
quadros = q2
branco = (a.astype(int).min(axis=2) > 225).astype('uint8')
baloes = []
for qi, (x0, y0, x1, y1) in enumerate(quadros):
    sub = branco[y0 + 6:y1 - 6, x0 + 6:x1 - 6]
    n, lab, st, _ = cv2.connectedComponentsWithStats(sub, connectivity=4)
    for k in range(1, n):
        bx, by, bw, bh, ar = st[k]
        if ar < 2500 or bw < 50 or bh < 35: continue
        comp = (lab[by:by + bh, bx:bx + bw] == k).astype('uint8')
        fora = np.pad(1 - comp, 1, constant_values=1)
        nn, ff = cv2.connectedComponents(fora, connectivity=4)
        buracos = (ff[1:-1, 1:-1] != ff[0, 0]) & (comp == 0)
        cheio = comp.sum() + buracos.sum()
        if buracos.sum() < .02 * cheio or cheio > .6 * (x1 - x0) * (y1 - y0): continue
        tot = ((comp + buracos) > 0)
        larg = tot.sum(axis=1); ok = np.where(larg >= .45 * larg.max())[0]
        r0, r1 = ok.min(), ok.max() + 1; colz = np.where(tot[r0:r1].sum(axis=0) >= .25 * (r1 - r0))[0]
        c0, c1 = colz.min(), colz.max() + 1
        baloes.append(dict(q=qi, area=[int(x0 + 6 + bx + c0), int(y0 + 6 + by + r0), int(x0 + 6 + bx + c1), int(y0 + 6 + by + r1)]))
(P / 'deteccao.json').write_text(json.dumps({'quadros': quadros, 'baloes': baloes}, indent=1), encoding='utf-8')
d = ImageDraw.Draw(im); F = fonte_ttf('C:/Windows/Fonts/arialbd.ttf', 46)
for i, q in enumerate(quadros):
    d.rectangle(q, outline=(0, 160, 255), width=6); d.text((q[0] + 10, q[1] + 8), f'Q{i}', font=F, fill=(0, 120, 255), stroke_width=4, stroke_fill='white')
for i, b in enumerate(baloes):
    d.rectangle(b['area'], outline=(255, 0, 0), width=5); d.text((b['area'][0] + 4, b['area'][1] + 2), f'b{i}', font=F, fill='red', stroke_width=4, stroke_fill='white')
s = 1000 / W; im.resize((1000, round(H * s))).save(P / 'evidence/deteccao.jpg', quality=82)
print(P.name, len(quadros), 'quadros', len(baloes), 'balões')
