"""Empilha páginas (mesma largura 2000) numa tirinha vertical e gera folhas com grade para marcar balões.
Uso: empilhar_paginas.py <pasta_video> pag1 pag2 ...   (caminhos das páginas)"""
import sys, json, subprocess, tempfile
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import sys as _sys; from pathlib import Path as _Path
_sys.path.insert(0, str(_Path(__file__).resolve().parent))
from _fontes import fonte_ttf  # carrega a fonte com alternativa fora do Windows
P = Path(sys.argv[1]); (P / 'material').mkdir(parents=True, exist_ok=True)
L = 2000; pags = []
for f in sys.argv[2:]:
    im = Image.open(f).convert('RGB')
    if im.width < L * .8:                                   # página pequena: xBR 2x antes de redimensionar
        t = Path(tempfile.gettempdir()) / 'xbr_tmp.png'
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f, '-vf', 'xbr=2', str(t)], check=True); im = Image.open(t).convert('RGB')
    im = im.resize((L, round(im.height * L / im.width)), Image.LANCZOS); pags.append(im)
H = sum(p.height for p in pags); tir = Image.new('RGB', (L, H), 'white'); y = 0; caixas = []
for p in pags: tir.paste(p, (0, y)); caixas.append([0, y, L, y + p.height]); y += p.height
tir.save(P / 'material' / 'tirinha.png')
(P / 'paginas.json').write_text(json.dumps(caixas), encoding='utf-8')
F = fonte_ttf('C:/Windows/Fonts/arialbd.ttf', 34)
for k, (x0, y0, x1, y1) in enumerate(caixas):
    g = tir.crop((x0, y0, x1, y1)).copy(); d = ImageDraw.Draw(g)
    for x in range(0, L, 100):
        d.line([(x, 0), (x, g.height)], fill=(255, 0, 0) if x % 500 == 0 else (255, 140, 140), width=3 if x % 500 == 0 else 1)
        if x % 200 == 0: d.text((x + 3, 3), str(x), font=F, fill='red')
    for yy in range(0, g.height, 100):
        d.line([(0, yy), (L, yy)], fill=(0, 0, 255) if yy % 500 == 0 else (140, 140, 255), width=3 if yy % 500 == 0 else 1)
        if yy % 200 == 0: d.text((3, yy + 3), str(y0 + yy), font=F, fill='blue')
    g.resize((1000, round(g.height / 2))).save(P / 'material' / f'grade_{k}.jpg', quality=85)
print(caixas)
