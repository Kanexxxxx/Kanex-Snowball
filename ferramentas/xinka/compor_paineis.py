"""Detecta os quadros de tirinhas e monta a página de trabalho de um vídeo (um quadro por linha, largura fixa).
Uso:
  compor_paineis.py detectar <img> [<img> ...]          imprime as caixas dos quadros (calhas da cor do fundo)
  compor_paineis.py montar <pasta> <spec.json>          gera <pasta>/material/tirinha_orig.png e paineis.json
spec.json: {"largura": 1000, "paineis": [{"id": "Q0", "img": "caminho", "caixa": [x0,y0,x1,y1], "xbr": 2}, ...]}
Cada quadro é recortado, ampliado com xBR (se pedido), redimensionado para a largura e empilhado com 20 px de calha branca."""
import json
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np
from PIL import Image


def faixas(cheio, minimo):
    """intervalos [i, j) onde cheio é False (conteúdo), separados por calhas True"""
    seg, i, n = [], 0, len(cheio)
    while i < n:
        if not cheio[i]:
            j = i
            while j < n and not cheio[j]: j += 1
            if j - i >= minimo: seg.append((i, j))
            i = j
        else: i += 1
    return seg


def detectar(caminho, tol=28, frac=.985, minimo=80):
    a = np.asarray(Image.open(caminho).convert('RGB')).astype(int)
    fundo = np.median(np.concatenate([a[0], a[-1], a[:, 0], a[:, -1]]), axis=0)
    bg = np.abs(a - fundo).max(axis=2) < tol
    caixas = []
    for y0, y1 in faixas(bg.mean(axis=1) > frac, minimo):
        for x0, x1 in faixas(bg[y0:y1].mean(axis=0) > frac, minimo):
            sub = bg[y0:y1, x0:x1]                       # refina a altura dentro da coluna
            ys = faixas(sub.mean(axis=1) > frac, minimo)
            for yy0, yy1 in ys: caixas.append([x0, y0 + yy0, x1, y0 + yy1])
    return a.shape[1], a.shape[0], caixas


def montar(pasta, spec):
    pasta = Path(pasta); (pasta / 'material').mkdir(parents=True, exist_ok=True)
    L = spec.get('largura', 1000); CAL = 20; ims = []
    for p in spec['paineis']:
        im = Image.open(p['img']).convert('RGB').crop(tuple(p['caixa']))
        if p.get('xbr', 1) > 1:
            with tempfile.TemporaryDirectory() as td:
                a, b = Path(td) / 'a.png', Path(td) / 'b.png'; im.save(a)
                subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(a), '-vf', f"xbr={p['xbr']}", str(b)], check=True)
                im = Image.open(b).convert('RGB'); im.load()
        im = im.resize((L, round(im.height * L / im.width)), Image.LANCZOS); ims.append((p, im))
    H = sum(im.height for _, im in ims) + CAL * (len(ims) + 1)
    pag = Image.new('RGB', (L + 2 * CAL, H), 'white'); y = CAL; out = {}
    for p, im in ims:
        pag.paste(im, (CAL, y)); out[p['id']] = {'caixa': [CAL, y, CAL + L, y + im.height], 'fonte': Path(p['img']).stem}; y += im.height + CAL
    pag.save(pasta / 'material' / 'tirinha_orig.png')
    (pasta / 'material' / 'paineis.json').write_text(json.dumps(out, indent=1), encoding='utf-8')
    print('montado', pag.size, len(out), 'quadros')
    for k, v in out.items(): print(k, v['caixa'], v['fonte'])


if __name__ == '__main__':
    if sys.argv[1] == 'detectar':
        for c in sys.argv[2:]:
            w, h, cx = detectar(c); print(Path(c).name, (w, h), cx)
    else:
        montar(sys.argv[2], json.loads(Path(sys.argv[3]).read_text(encoding='utf-8')))
