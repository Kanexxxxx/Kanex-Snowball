"""Mede expressividade por trecho de fala (a partir da transcrição com tempos):
variação de tom (desvio do F0 em semitons), faixa de volume (p90-p10 em dB) e velocidade (letras/s).
Uso: medir_expressividade.py <audio> <stt.json> [<audio> <stt.json> ...]"""
import sys, json, subprocess
import numpy as np
SR = 16000
def f0_track(x):
    n = int(.04 * SR); out = []
    for i in range(0, len(x) - n, n // 2):
        s = x[i:i + n] - x[i:i + n].mean()
        if np.sqrt((s ** 2).mean()) < 0.01: continue
        c = np.correlate(s, s, 'full')[n - 1:]; lo, hi = int(SR / 500), int(SR / 70)
        k = lo + np.argmax(c[lo:hi])
        if c[k] > .35 * c[0]: out.append(SR / k)
    return np.array(out)
args = sys.argv[1:]
for audio, stt in zip(args[::2], args[1::2]):
    a = np.frombuffer(subprocess.check_output(['ffmpeg', '-v', 'error', '-i', audio, '-vn', '-f', 'f32le', '-ac', '1', '-ar', str(SR), '-']), dtype=np.float32)
    j = json.load(open(stt, encoding='utf-8')); ws = [w for w in j['words'] if w['type'] == 'word']
    if not ws: continue
    t0, t1 = ws[0]['start'], ws[-1]['end']; x = a[int(t0 * SR):int(t1 * SR)]
    f = f0_track(x); st = 12 * np.log2(f / np.median(f)) if len(f) else np.array([0])
    win = int(.05 * SR); db = np.array([20 * np.log10(np.sqrt((x[i:i + win] ** 2).mean()) + 1e-9) for i in range(0, len(x) - win, win)])
    db = db[db > db.max() - 45]
    letras = sum(len(w['text']) for w in ws)
    ev = [w['text'] for w in j['words'] if w['type'] == 'audio_event']
    print(f"{audio.split('/')[-1][:44]:44} tom_dp={st.std():4.1f}st  volume_faixa={np.percentile(db,90)-np.percentile(db,10):4.1f}dB  vel={letras/(t1-t0):4.1f}let/s  eventos={ev}")
