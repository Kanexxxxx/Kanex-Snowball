"""Prévia: estado dos cards no fim de cada fala (e no silêncio), sobre um quadro do gameplay. Uso: previa_tirinha.py <pasta> <saida.jpg>"""
import sys, json, re, subprocess
from pathlib import Path
from PIL import Image
R = Path(sys.argv[1]).resolve()
T = R / 'cache_render'
rot = json.loads((R / 'roteiro.json').read_text(encoding='utf-8')); tl = json.loads((R / 'timeline.json').read_text(encoding='utf-8'))
txt = (T / 'cards.ffconcat').read_text(); itens = re.findall(r"file '([^']+)'\nduration ([\d.]+)", txt)
def png_em(t):
    acc = 0
    for f, d in itens:
        acc += float(d)
        if t < acc: return f
    return itens[-1][0]
bgp = T / 'bg.png'
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', str(rot['gameplay']['inicio'] + 2), '-i', str(R / rot['gameplay']['arquivo']), '-frames:v', '1', '-vf',
                'crop=1215:2160:(iw-1215)/2:0,scale=2160:3840:flags=lanczos,gblur=sigma=7', str(bgp)], check=True)
bg = Image.open(bgp).convert('RGBA')
tempos = [0.12]
for f in tl['falas']:
    if rot['falas'][f['n'] - 1].get('silencio_painel'): tempos.append((f['gap'][0] + f['ini']) / 2)
    tempos.append(f['fim'] + .05)
ims = []
for t in tempos:
    im = bg.copy(); im.alpha_composite(Image.open(png_em(t))); ims.append(im.convert('RGB').resize((540, 960), Image.Resampling.LANCZOS))
fol = Image.new('RGB', (540 * len(ims), 960)); [fol.paste(im, (i * 540, 0)) for i, im in enumerate(ims)]
fol.save(sys.argv[2], quality=88)
im = bg.copy(); im.alpha_composite(Image.open(png_em(tempos[-1]))); im.convert('RGB').crop((300, 700, 1860, 2900)).save(Path(sys.argv[2]).with_name(R.name + '_zoom.jpg'), quality=90)
print('ok', [round(t, 2) for t in tempos])
