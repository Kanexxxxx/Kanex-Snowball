"""Sinais físicos de emoção numa fala: tom médio, variação de tom, tremor (jitter quadro a quadro),
pulsos de volume 3-7 Hz (soluço/choro), faixa de volume e duração."""
import sys, subprocess, numpy as np
SR = 16000
def analisa(p):
    a = np.frombuffer(subprocess.check_output(['ffmpeg', '-v', 'error', '-i', p, '-f', 'f32le', '-ac', '1', '-ar', str(SR), '-']), dtype=np.float32)
    n = int(.03 * SR); hop = int(.01 * SR); f0 = []; env = []
    for i in range(0, len(a) - n, hop):
        s = a[i:i + n] - a[i:i + n].mean(); e = np.sqrt((s ** 2).mean()); env.append(e)
        if e < .01: f0.append(np.nan); continue
        c = np.correlate(s, s, 'full')[n - 1:]; lo, hi = int(SR / 600), int(SR / 70); k = lo + np.argmax(c[lo:hi])
        f0.append(SR / k if c[k] > .35 * c[0] else np.nan)
    f0 = np.array(f0); env = np.array(env); v = f0[~np.isnan(f0)]
    st = 12 * np.log2(v / np.median(v))
    d = np.diff(12 * np.log2(f0 / np.nanmedian(f0))); jit = np.nanmedian(np.abs(d))
    e = env - env.mean(); spec = np.abs(np.fft.rfft(e * np.hanning(len(e)))); fr = np.fft.rfftfreq(len(e), .01)
    puls = spec[(fr >= 3) & (fr <= 7)].sum() / spec[(fr > .5) & (fr < 20)].sum()
    db = 20 * np.log10(env[env > .01] + 1e-9)
    return np.median(v), st.std(), jit, puls, np.percentile(db, 95) - np.percentile(db, 20), len(a) / SR
print(f"{'arquivo':38} {'tomHz':>6} {'var_st':>6} {'tremor':>6} {'pulsos':>6} {'vol_dB':>6} {'dur':>5}")
for p in sys.argv[1:]:
    r = analisa(p); print(f"{p.split('/')[-1][:38]:38} {r[0]:6.0f} {r[1]:6.2f} {r[2]:6.3f} {r[3]:6.3f} {r[4]:6.1f} {r[5]:5.1f}")
