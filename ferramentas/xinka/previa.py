"""Folha de prévia: fundo + card + balão completo de cada fala. Uso: previa.py <pasta> <fundo.png> <saida.jpg>"""
import sys, re, json
from pathlib import Path
from PIL import Image
R = Path(sys.argv[1]).resolve()
T = R / 'cache_render'
txt = (T / 'card.ffconcat').read_text()
sys.argv = [sys.argv[0], str(R), 'tomadaB', 'nada'] + sys.argv[2:]
import importlib.util
spec = importlib.util.spec_from_file_location('m', str(Path(__file__).with_name('montar.py'))); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
bg = Image.open(sys.argv[4]).convert('RGBA').resize((2160, 3840)); card = Image.open(T / 'card' / 'c_fixo.png')
ims = []
for f in m.ROT['falas']:
    cands = sorted(T.glob(f"balao/b{f['n']}_6_*.png"), key=lambda p: int(re.search(r'_(\d+)\.png', p.name).group(1)))
    im = bg.copy(); im.alpha_composite(card, (0, m.REG_Y)); im.alpha_composite(Image.open(cands[-1]), (0, m.REG_Y)); ims.append(im.convert('RGB'))
fol = Image.new('RGB', (len(ims) * 720, 1280))
for i, im in enumerate(ims): fol.paste(im.resize((720, 1280), Image.Resampling.LANCZOS), (i * 720, 0))
fol.save(sys.argv[5], quality=88)
ims[int(sys.argv[6]) if len(sys.argv) > 6 else 0].crop((100, m.REG_Y, 2060, m.REG_Y + m.RH)).save(Path(sys.argv[5]).with_name(R.name + '_zoom.jpg'), quality=90)
print('ok')
