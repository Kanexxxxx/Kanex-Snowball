"""Gera evidence/previa_texto.jpg em alta resolução usando montar_meme_v3 (com contornos e getbbox real)."""
import json
import sys
from pathlib import Path
from PIL import Image

sys.argv = [sys.argv[0], sys.argv[1], 'x', 'nada', sys.argv[2]]
sys.path.insert(0, str(Path(__file__).resolve().parent))
import montar_meme_v3 as M

M.MED = json.loads((M.R / 'baloes_medidos.json').read_text(encoding='utf-8'))
M.CONTORNOS = json.loads((M.R / 'baloes_contornos.json').read_text(encoding='utf-8'))
ims = []
for pid in M.ROT['paineis']:
    vis = [(f['n'], len(f['texto'].split()), 1.0, 1.0) for f in M.ROT['falas'] if f['painel'] == pid and not f.get('sem_texto')]
    ativo = vis[-1][0] if vis else None
    im = M.card_img(pid, vis, ativo).convert('RGB')
    im.thumbnail((900, 1200), Image.Resampling.LANCZOS)
    ims.append(im)
cols = 4
rows = (len(ims) + cols - 1) // cols
w = max(i.width for i in ims)
h = max(i.height for i in ims)
fol = Image.new('RGB', (cols * w + 20 * cols, rows * h + 20 * rows), (32, 32, 36))
for k, im in enumerate(ims):
    fol.paste(im, ((k % cols) * (w + 20), (k // cols) * (h + 20)))
fol.save(sys.argv[4], quality=88)
print('previa_texto v3 ok:', sys.argv[4], len(ims))
