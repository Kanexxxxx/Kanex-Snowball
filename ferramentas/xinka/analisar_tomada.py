"""Mede cada fala de uma tomada: tempo, volume (dB), tom médio (Hz) e variação de tom.
Uso: python analisar_tomada.py <pasta_do_video> <tomada> [<tomada> ...]"""
import sys, json, subprocess
from pathlib import Path
import numpy as np

R = Path(sys.argv[1]).resolve(); sr = 22050
rot = json.loads((R / 'roteiro.json').read_text(encoding='utf-8'))

def f0(seg):
    out = []; n = int(.04 * sr)
    for i in range(0, len(seg) - n, n // 2):
        x = seg[i:i + n] - seg[i:i + n].mean()
        if np.sqrt((x ** 2).mean()) < 0.02: continue
        c = np.correlate(x, x, 'full')[n - 1:]
        lo, hi = int(sr / 500), int(sr / 70)
        k = lo + np.argmax(c[lo:hi])
        if c[k] > 0.35 * c[0]: out.append(sr / k)
    return np.array(out)

for tomada in sys.argv[2:]:
    p = R / 'audio' / tomada
    a = np.frombuffer(subprocess.check_output(['ffmpeg', '-v', 'error', '-i', str(p / 'dialogo.mp3'), '-f', 'f32le', '-ac', '1', '-ar', str(sr), '-']), dtype=np.float32)
    t = json.loads((p / 'dialogo_tempos.json').read_text(encoding='utf-8'))
    al = t['alignment']; txt = ''.join(al['characters']); st, en = al['character_start_times_seconds'], al['character_end_times_seconds']
    print(f"===== {tomada} (estabilidade {t.get('estabilidade')}) duracao {len(a)/sr:.2f}s")
    for s, f in zip(t['voice_segments'], rot['falas']):
        seg = a[int(s['start_time_seconds'] * sr):int(s['end_time_seconds'] * sr)]
        rms = 20 * np.log10(np.sqrt((seg ** 2).mean()) + 1e-9); fz = f0(seg)
        parte = txt[s['character_start_index']:s['character_end_index']]
        k = parte.index(']') + 1
        while parte[k] == ' ': k += 1
        i0 = s['character_start_index'] + k; i1 = i0 + len(f['texto'])
        ok = txt[i0:i1] == f['texto']
        print(f"{f['n']:>2} {f['quem']:>9} {st[i0]:6.2f}-{en[i1-1]:6.2f} ({en[i1-1]-st[i0]:4.2f}s) {rms:6.1f}dB tom {np.median(fz) if len(fz) else 0:4.0f}Hz var {fz.std() if len(fz) else 0:3.0f} {'ok' if ok else 'TEXTO DIFERENTE'}  {f['tag']}")
