"""Prévia sem gastar voz: cada painel com TODAS as falas escritas (estado final). Uso: previa_sem_audio.py <pasta> <saida.jpg>"""
import sys, json
from pathlib import Path
sys.argv = [sys.argv[0], sys.argv[1], 'x', 'nada', sys.argv[2]]
sys.path.insert(0, str(Path(__file__).parent))
import montar_meme_v2 as M
from PIL import Image
M.MED = json.loads((M.R / 'baloes_medidos.json').read_text(encoding='utf-8'))
ims = []
for pid in M.ROT['paineis']:
    vis = [(f['n'], len(f['texto'])) for f in M.ROT['falas'] if f['painel'] == pid and not f.get('sem_texto')]
    im = M.card_img(pid, vis); im.thumbnail((900, 1200)); ims.append(im)
cols = 4; rows = (len(ims) + cols - 1) // cols; w = max(i.width for i in ims); h = max(i.height for i in ims)
fol = Image.new('RGB', (cols * w + 20 * cols, rows * h + 20 * rows), 'gray')
for k, im in enumerate(ims): fol.paste(im, ((k % cols) * (w + 20), (k // cols) * (h + 20)))
fol.save(sys.argv[4], quality=85); print('ok', len(ims))
