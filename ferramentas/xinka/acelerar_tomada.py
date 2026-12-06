"""Cria uma tomada acelerada (mesmo tom, atempo) com todos os tempos escalados. Uso: acelerar_tomada.py <pasta> <tomada> <fator> <nova>"""
import sys, json, subprocess, shutil
from pathlib import Path
R = Path(sys.argv[1]).resolve(); src = R / 'audio' / sys.argv[2]; k = float(sys.argv[3]); dst = R / 'audio' / sys.argv[4]
dst.mkdir(parents=True, exist_ok=True)
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(src / 'dialogo.mp3'), '-af', f'atempo={k}', '-c:a', 'libmp3lame', '-b:a', '192k', str(dst / 'dialogo.mp3')], check=True)
TEMPO = ('start', 'end', 'start_time_seconds', 'end_time_seconds', 'audio_duration_secs')
def esc(o, chave=''):
    if isinstance(o, dict): return {a: esc(b, a) for a, b in o.items()}
    if isinstance(o, list): return [esc(v, chave) for v in o]
    if isinstance(o, (int, float)) and not isinstance(o, bool) and (chave in TEMPO or chave.endswith('_times_seconds')): return o / k
    return o
for f in src.glob('*.json'):
    (dst / f.name).write_text(json.dumps(esc(json.loads(f.read_text(encoding='utf-8'))), ensure_ascii=False, indent=1), encoding='utf-8')
print('ok', dst)
