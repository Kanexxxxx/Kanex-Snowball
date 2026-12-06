"""Prévia em tamanho cheio de cada quadro com todas as falas dele, mais os quadros sem fala (closes).
Uso (de 03 - Producao): python ferramentas/ver_quadros.py <projeto> <tomada> <pasta de saída>"""
import sys, json, types
from pathlib import Path
from PIL import Image
PROJ, TOM, S = sys.argv[1:4]
sys.argv = ['x', PROJ, TOM, 'nada']
F = Path(__file__).resolve().with_name('montar_meme_v3.py')
sys.path.insert(0, str(F.parent))
m = types.ModuleType('mm'); m.__file__ = str(F)
exec(compile(F.read_text(encoding='utf-8'), str(F), 'exec'), m.__dict__)
m.MED = json.loads((m.R / 'baloes_medidos.json').read_text(encoding='utf-8'))
m.CONTORNOS = json.loads((m.R / 'baloes_contornos.json').read_text(encoding='utf-8'))
g = {p: [] for p in m.ROT['paineis']}
for f in json.load(open(f'{PROJ}/timeline.json', encoding='utf-8'))['falas']:
    g[f['painel']].append(f)
ims = []
for pid, fs in g.items():
    im = m.card_img(pid, tuple((f['n'], len(f['words']), 1.0, 1.0) for f in fs), fs[-1]['n'] if fs else 0).convert('RGB')
    ims.append(im.resize((640, round(im.height * 640 / im.width))))
for k in range(0, len(ims), 6):
    l = ims[k:k + 6]; h = [max(a.height for a in l[i:i + 3]) for i in range(0, len(l), 3)]
    w = Image.new('RGB', (1920, sum(h)), 'gray')
    for j, a in enumerate(l):
        w.paste(a, (j % 3 * 640, sum(h[:j // 3])))
    w.save(f'{S}/v{k // 6 + 1}.png')
