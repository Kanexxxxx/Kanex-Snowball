"""Monta um vídeo de meme: parkour 4K levemente desfocado + meme fixo no centro + balões com texto
aparecendo letra a letra no ritmo da voz (tempos por caractere do ElevenLabs).
Uso: python montar.py <pasta_do_video> <tomada> [audio|overlays|video|tudo]
Tudo vem do roteiro.json da pasta (vozes, falas, pontas dos balões, gameplay, créditos)."""
import json, math, re, subprocess, sys, wave, shutil
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import sys as _sys; from pathlib import Path as _Path
_sys.path.insert(0, str(_Path(__file__).resolve().parent))
from _fontes import fonte_ttf  # carrega a fonte com alternativa fora do Windows

R = Path(sys.argv[1]).resolve()
TOMADA = R / 'audio' / sys.argv[2]
ETAPA = sys.argv[3] if len(sys.argv) > 3 else 'tudo'
ROT = json.loads((R / 'roteiro.json').read_text(encoding='utf-8'))
TMP = R / 'cache_render'
FPS, W, H, SR = 60, 2160, 3840, 48000
LEAD = 0.45
BLUR = ROT.get('desfoque_4k', 11)          # sigma do desfoque em 4K (o teste 1 usou o equivalente a 16)
OUT = R / 'saida' / ROT['saida']

# ------------------------------------------------------------------ áudio
def ler_audio(p):
    return np.frombuffer(subprocess.check_output(['ffmpeg', '-v', 'error', '-i', str(p), '-f', 'f32le', '-ac', '1', '-ar', str(SR), '-']), dtype=np.float32).copy()

def grava_wav(p, a, canais=1):
    a = np.clip(a, -1, 1)
    if canais == 2: a = np.repeat(a[:, None], 2, axis=1)
    with wave.open(str(p), 'wb') as w:
        w.setnchannels(canais); w.setsampwidth(2); w.setframerate(SR); w.writeframes((a * 32767).astype(np.int16).tobytes())

def falas_da_tomada():
    t = json.loads((TOMADA / 'dialogo_tempos.json').read_text(encoding='utf-8'))
    al = t['alignment']; ch, st, en = al['characters'], al['character_start_times_seconds'], al['character_end_times_seconds']
    txt = ''.join(ch); out = []
    for seg, f in zip(t['voice_segments'], ROT['falas']):
        parte = txt[seg['character_start_index']:seg['character_end_index']]
        k = parte.index(']') + 1
        while parte[k] == ' ': k += 1
        i0 = seg['character_start_index'] + k; i1 = i0 + len(f['texto'])
        assert txt[i0:i1] == f['texto'], (txt[i0:i1], f['texto'])
        out.append(dict(f, fala_ini=st[i0], fala_fim=en[i1 - 1], chars=[(c, st[i], en[i]) for i, c in zip(range(i0, i1), f['texto'])]))
    return out

def corte_silencioso(a, t0, t1):
    n = int(.01 * SR); i0, i1 = int(t0 * SR), max(int(t0 * SR) + n, int(t1 * SR))
    melhor, pos = 9, (i0 + i1) // 2
    for i in range(i0, i1 - n + 1, n // 2):
        e = float(np.sqrt((a[i:i + n] ** 2).mean()))
        if e < melhor: melhor, pos = e, i + n // 2
    return pos / SR, melhor

def sfx_pop():
    t = np.arange(int(.075 * SR)) / SR; f = 1300 * np.exp(-t * 18) + 380
    return .10 * np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 45)

def sfx_whoosh():
    rng = np.random.default_rng(7); n = int(.30 * SR); x = rng.standard_normal(n)
    for k in (9, 5): x = np.convolve(x, np.ones(k) / k, 'same')
    return .07 * x * np.sin(np.pi * np.arange(n) / n) ** 2 / (np.abs(x).max() + 1e-9) * 2.5

def sfx_tum():
    t = np.arange(int(1.3 * SR)) / SR; f = 72 * np.exp(-t * 1.2) + 38
    corpo = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 3.2)
    return .34 * (corpo + np.random.default_rng(3).standard_normal(len(t)) * np.exp(-t * 60) * .25)

def montar_audio():
    a = ler_audio(TOMADA / 'dialogo.mp3'); falas = falas_da_tomada()
    cortes = [0.0]; rel = []
    for i in range(len(falas) - 1):
        c, e = corte_silencioso(a, falas[i]['fala_fim'] - .06, falas[i + 1]['fala_ini'] + .03)
        cortes.append(c); rel.append({'entre': f'{i+1}-{i+2}', 'corte_s': round(c, 3), 'rms_no_corte': round(e, 4)})
    cortes.append(len(a) / SR)
    partes = [np.zeros(int(LEAD * SR), np.float32)]; pos = LEAD; tl = []
    for i, f in enumerate(falas):
        c0, c1 = cortes[i], cortes[i + 1]
        seg = a[int(c0 * SR):int(c1 * SR)].copy()
        fi, fo = int(.012 * SR), int(.035 * SR)
        seg[:fi] *= np.linspace(0, 1, fi) ** 2; seg[-fo:] *= np.linspace(1, 0, fo) ** 2
        d = pos - c0
        tl.append(dict(n=f['n'], quem=f['quem'], tipo=f.get('tipo', 'fala'), texto=f['texto'], ini=pos, fim=pos + len(seg) / SR,
                       fala_ini=f['fala_ini'] + d, fala_fim=f['fala_fim'] + d, chars=[(c, s0 + d, s1 + d) for c, s0, s1 in f['chars']]))
        partes.append(seg); pos += len(seg) / SR
        pausa = f.get('pausa', .3); partes.append(np.zeros(int(pausa * SR), np.float32)); pos += pausa
    voz = np.concatenate(partes)
    total = math.ceil(len(voz) / SR * FPS) / FPS
    voz = np.pad(voz, (0, int(total * SR) - len(voz)))
    fx = np.zeros_like(voz)
    def poe(sinal, t):
        i = int(t * SR); j = min(len(fx), i + len(sinal)); fx[i:j] += sinal[:j - i]
    poe(sfx_whoosh(), 0.0)
    for f in tl: poe(sfx_pop(), max(0, f['fala_ini'] - .12))
    if ROT.get('sfx_final', 'tum') == 'tum': poe(sfx_tum(), tl[-1]['fala_fim'] + .18)
    for nome, sinal in (('voz_montada', voz), ('efeitos', fx), ('mix_bruto', voz + fx)): grava_wav(R / 'audio' / f'{nome}.wav', sinal)
    med = subprocess.run(['ffmpeg', '-hide_banner', '-i', str(R / 'audio/mix_bruto.wav'), '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json', '-f', 'null', '-'], capture_output=True, text=True).stderr
    m = json.loads(med[med.rindex('{'):med.rindex('}') + 1])
    filt = (f"loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={m['input_i']}:measured_TP={m['input_tp']}:measured_LRA={m['input_lra']}:"
            f"measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true")
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(R / 'audio/mix_bruto.wav'), '-af', filt, '-ar', str(SR), '-ac', '2', str(R / 'audio/mix_ln.wav')], check=True)
    e = subprocess.run(['ffmpeg', '-hide_banner', '-i', str(R / 'audio/mix_ln.wav'), '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True).stderr
    I = float(re.findall(r'I:\s+(-?[\d.]+) LUFS', e)[-1]); P = float(re.findall(r'Peak:\s+(-?[\d.]+) dBFS', e)[-1])
    g = min(-14 - I, -1.5 - P)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(R / 'audio/mix_ln.wav'), '-af', f'volume={g:.2f}dB', '-ar', str(SR), '-ac', '2', str(R / 'audio/mix_final.wav')], check=True)
    json.dump({'tomada': TOMADA.name, 'duracao': total, 'falas': tl, 'cortes': rel}, open(R / 'timeline.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print(f'audio ok: {total:.2f}s | ganho final {g:+.2f} dB | cortes {[(c["entre"], c["rms_no_corte"]) for c in rel]}')

# ------------------------------------------------------------------ imagens
CW, BORDA = 1920, 20
MEME = Image.open(R / ROT['meme']['arquivo']).convert('RGB')
MW, MH = MEME.size
IW = CW - 2 * BORDA; IH = round(MH * IW / MW); ESC = IW / MW
F_FALA = fonte_ttf(r'C:\Windows\Fonts\comicbd.ttf', 84)
F_PENS = fonte_ttf(r'C:\Windows\Fonts\comicz.ttf', 84)   # Comic Sans negrito itálico para pensamentos
F_CRED = fonte_ttf(r'C:\Windows\Fonts\segoeuib.ttf', 46)
LH = 102; PAD_X, PAD_Y = 62, 42

def fonte(tipo): return F_PENS if tipo == 'pensamento' else F_FALA

def medidas_balao(f):
    fo = fonte(f.get('tipo', 'fala'))
    tw = max(fo.getlength(l) for l in f['linhas']); th = LH * len(f['linhas'])
    extra = 1.12 if f.get('tipo') == 'pensamento' else 1.0      # nuvem precisa de mais folga
    return int((tw + 2 * PAD_X) * extra), int(th + 2 * PAD_Y)

TOPO_BALAO = BORDA + 34
HB = max(medidas_balao(f)[1] for f in ROT['falas']) + 2 * 34 + 20   # faixa branca acima do meme
CH = BORDA + HB + IH + BORDA
MARG = 70
RW, RH = W, MARG + CH + 40 + 2 * 62 + MARG
CX0, CY0 = (W - CW) // 2, MARG
REG_Y = 1820 - (CY0 + CH // 2)

def meme_ampliado():
    p = TMP / 'meme_ampliado.png'
    if not p.exists():
        fator = IW / MW
        filtro = (f'nlmeans=s=1.6:p=5:r=11,scale={IW}:{IH}:flags=lanczos,unsharp=5:5:0.45:5:5:0.0' if fator > 1.2
                  else f'scale={IW}:{IH}:flags=lanczos,unsharp=3:3:0.25:3:3:0.0')
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(R / ROT['meme']['arquivo']), '-vf', filtro, str(p)], check=True)
    return Image.open(p).convert('RGBA')

def mascara_arredondada(w, h, r):
    m = Image.new('L', (w * 2, h * 2), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, w * 2 - 1, h * 2 - 1), r * 2, fill=255)
    return m.resize((w, h), Image.Resampling.LANCZOS)

def card_base():
    card = Image.new('RGBA', (CW, CH), (0, 0, 0, 0))
    card.paste(Image.new('RGBA', (CW, CH), (255, 255, 255, 255)), (0, 0), mascara_arredondada(CW, CH, 36))
    card.paste(meme_ampliado(), (BORDA, BORDA + HB), mascara_arredondada(IW, IH, 20))
    return card

def sombra(card):
    s = Image.new('RGBA', (CW + 2 * MARG, CH + 2 * MARG), (0, 0, 0, 0))
    s.paste(Image.new('RGBA', card.size, (0, 0, 0, 255)), (MARG, MARG + 18), card.split()[3].point(lambda v: int(v * .55)))
    return s.filter(ImageFilter.GaussianBlur(28))

def creditos():
    c = Image.new('RGBA', (RW, 2 * 62 + 10), (0, 0, 0, 0)); d = ImageDraw.Draw(c)
    for i, t in enumerate(ROT['creditos_tela']):
        fo = F_CRED
        while d.textlength(t, font=fo) > RW - 140: fo = fonte_ttf(r'C:\Windows\Fonts\segoeuib.ttf', fo.size - 2)
        w = d.textlength(t, font=fo)
        d.text(((RW - w) / 2, i * 62), t, font=fo, fill=(255, 255, 255, 240), stroke_width=4, stroke_fill=(0, 0, 0, 210))
    return c

def ponta(quem):
    px, py = ROT['meme']['pontas'][quem]
    return BORDA + px * ESC, BORDA + HB + py * ESC

def forma_balao(f):
    tipo = f.get('tipo', 'fala'); bw, bh = medidas_balao(f)
    tip = ponta(f['quem'])
    r = int(bh * .30)
    folga = 50 + (int(r * .6) if tipo == 'pensamento' else 0)          # as bolhas da nuvem saem da caixa
    x0 = int(min(max(tip[0] - bw / 2, folga), CW - folga - bw))
    y0 = TOPO_BALAO + (int(r * .35) if tipo == 'pensamento' else 0)
    S = 2; ow = 7 * S; PRETO, BRANCO = (0, 0, 0, 255), (255, 255, 255, 255)
    L = Image.new('RGBA', (CW * S, CH * S), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    bx = (x0 * S, y0 * S, (x0 + bw) * S, (y0 + bh) * S)
    if tipo == 'pensamento':
        # nuvem: pílula + "bolhas" nas bordas; rastro de 3 bolinhas até a cabeça
        bolhas = []
        nx = max(3, int((bw - 2 * r) / (r * 1.25)))
        for k in range(nx + 1):
            cx = x0 + r + (bw - 2 * r) * k / nx
            bolhas += [(cx, y0 + r * .55, r), (cx + r * .55, y0 + bh - r * .55, r * .92)]
        bolhas += [(x0 + r * .5, y0 + bh / 2, r * .95), (x0 + bw - r * .5, y0 + bh / 2, r * .95)]
        for cx, cy, rr in bolhas: d.ellipse(((cx - rr) * S - ow, (cy - rr) * S - ow, (cx + rr) * S + ow, (cy + rr) * S + ow), fill=PRETO)
        d.rounded_rectangle((bx[0] - ow, bx[1] - ow, bx[2] + ow, bx[3] + ow), radius=bh * S // 2, fill=PRETO)
        for cx, cy, rr in bolhas: d.ellipse(((cx - rr) * S, (cy - rr) * S, (cx + rr) * S, (cy + rr) * S), fill=BRANCO)
        d.rounded_rectangle(bx, radius=bh * S // 2, fill=BRANCO)
        base = (min(max(tip[0], x0 + 120), x0 + bw - 120), y0 + bh + r * .25)
        vx, vy = tip[0] - base[0], tip[1] - base[1]; dist = max(1.0, math.hypot(vx, vy)); vx, vy = vx / dist, vy / dist
        esc = max(1.0, dist / 190)                                       # bolinhas separadas mesmo com a cabeça perto
        for rr, s_ in ((36, 44), (25, 112), (16, 160)):
            cx = base[0] + vx * s_ * esc; cy = base[1] + vy * s_ * esc
            d.ellipse(((cx - rr) * S - ow, (cy - rr) * S - ow, (cx + rr) * S + ow, (cy + rr) * S + ow), fill=PRETO)
            d.ellipse(((cx - rr) * S, (cy - rr) * S, (cx + rr) * S, (cy + rr) * S), fill=BRANCO)
    else:
        bc = min(max(tip[0], x0 + 120), x0 + bw - 120)
        tail = [((bc - 58) * S, (y0 + bh - 30) * S), ((bc + 58) * S, (y0 + bh - 30) * S), (tip[0] * S, tip[1] * S)]
        d.polygon(tail, fill=BRANCO, outline=PRETO, width=ow)
        d.rounded_rectangle(bx, radius=min(bh, 150) * S // 2, fill=BRANCO, outline=PRETO, width=ow)
        tin = [((bc - 48) * S, (y0 + bh - 40) * S), ((bc + 48) * S, (y0 + bh - 40) * S),
               (tip[0] * S + (bc - tip[0]) * S * .06, tip[1] * S - 22 * S)]
        d.polygon(tin, fill=BRANCO)
    L = L.resize((CW, CH), Image.Resampling.LANCZOS)
    fo = fonte(tipo); pos = []
    for i, l in enumerate(f['linhas']):
        pos.append((x0 + (bw - fo.getlength(l)) / 2, y0 + PAD_Y + i * LH - 6))
    return L, (x0, y0, bw, bh), pos

def texto_parcial(img, f, pos, n):
    d = ImageDraw.Draw(img); resta = n; fo = fonte(f.get('tipo', 'fala'))
    for l, (x, y) in zip(f['linhas'], pos):
        if resta <= 0: break
        d.text((x, y), l[:resta], font=fo, fill=(15, 15, 15, 255)); resta -= len(l) + 1

def ease_back(u):
    c1 = 1.5; c3 = c1 + 1
    return 1 + c3 * (u - 1) ** 3 + c1 * (u - 1) ** 2

def escalado(im, s, centro):
    if abs(s - 1) < 1e-3: return im.copy()
    w, h = im.size; nw, nh = max(1, round(w * s)), max(1, round(h * s))
    r = im.resize((nw, nh), Image.Resampling.BICUBIC)
    ox, oy = round(centro[0] - centro[0] * s), round(centro[1] - centro[1] * s)
    out = Image.new('RGBA', (w, h), (0, 0, 0, 0)); sx, sy = max(0, -ox), max(0, -oy)
    out.alpha_composite(r.crop((sx, sy, min(nw, sx + w - max(0, ox)), min(nh, sy + h - max(0, oy)))), (max(0, ox), max(0, oy)))
    return out

def escreve_concat(p, lista):
    linhas = ['ffconcat version 1.0']
    for img, n in lista: linhas += [f"file '{img.as_posix()}'", f'duration {n / FPS:.6f}']
    linhas.append(f"file '{lista[-1][0].as_posix()}'")
    p.write_text('\n'.join(linhas) + '\n', encoding='utf-8')

def montar_overlays():
    tl = json.loads((R / 'timeline.json').read_text(encoding='utf-8')); N = round(tl['duracao'] * FPS)
    for sub in ('card', 'balao'): shutil.rmtree(TMP / sub, ignore_errors=True); (TMP / sub).mkdir(parents=True, exist_ok=True)
    card = card_base(); full = Image.new('RGBA', (RW, RH), (0, 0, 0, 0))
    full.alpha_composite(sombra(card), (CX0 - MARG, CY0 - MARG)); full.alpha_composite(card, (CX0, CY0))
    full.alpha_composite(creditos(), (0, CY0 + CH + 40))
    ent = round(.32 * FPS); lista = []; centro = (CX0 + CW / 2, CY0 + CH / 2)
    for k in range(ent):
        u = (k + 1) / ent; fr = escalado(full, .62 + .38 * ease_back(u), centro); alfa = min(1, (k + 1) / (.12 * FPS))
        if alfa < 1: fr.putalpha(fr.split()[3].point(lambda v: int(v * alfa)))
        p = TMP / 'card' / f'c{k:03d}.png'; fr.save(p, compress_level=1); lista.append((p, 1))
    p = TMP / 'card' / 'c_fixo.png'; full.save(p, compress_level=3); lista.append((p, N - ent))
    escreve_concat(TMP / 'card.ffconcat', lista)
    falas = tl['falas']; roteiro = {f['n']: f for f in ROT['falas']}
    formas = {f['n']: forma_balao(roteiro[f['n']]) for f in falas}
    vazio = TMP / 'balao' / 'vazio.png'; Image.new('RGBA', (RW, RH), (0, 0, 0, 0)).save(vazio)
    cache, seq = {}, []
    for fr in range(N):
        t = fr / FPS; atual = None
        for f in falas:
            if t >= f['fala_ini'] - .12: atual = f
        if atual is None: k = ('vazio',)
        else:
            pop = min(int((t - (atual['fala_ini'] - .12)) * FPS), 6)
            k = (atual['n'], pop, sum(1 for c, s0, s1 in atual['chars'] if t >= s0))
        if k not in cache:
            if k == ('vazio',): cache[k] = vazio
            else:
                nf, pop, n = k; L, caixa, pos = formas[nf]
                im = L.copy(); texto_parcial(im, roteiro[nf], pos, n)
                if pop < 6:
                    x0, y0, bw, bh = caixa; im = escalado(im, .72 + .28 * ease_back((pop + 1) / 6), (x0 + bw / 2, y0 + bh))
                reg = Image.new('RGBA', (RW, RH), (0, 0, 0, 0)); reg.alpha_composite(im, (CX0, CY0))
                p = TMP / 'balao' / f'b{nf}_{pop}_{n:03d}.png'; reg.save(p, compress_level=1); cache[k] = p
        if seq and seq[-1][0] == cache[k]: seq[-1] = (cache[k], seq[-1][1] + 1)
        else: seq.append((cache[k], 1))
    escreve_concat(TMP / 'balao.ffconcat', seq)
    print(f'overlays ok: {N} quadros; {len(cache)} estados de balao; card {CW}x{CH} (faixa {HB}); meme {MW}x{MH} -> {IW}x{IH} ({IW/MW:.2f}x)')

def montar_video():
    tl = json.loads((R / 'timeline.json').read_text(encoding='utf-8')); D = tl['duracao']; N = round(D * FPS)
    g = ROT['gameplay']
    fc = (f"[0:v]crop=1215:2160:(iw-1215)/2:0,scale={W}:{H}:flags=lanczos,gblur=sigma={BLUR},"
          f"eq=brightness=-0.04:saturation=1.08,fps={FPS},setpts=PTS-STARTPTS[bg];"
          f"[1:v]fps={FPS},format=rgba,setpts=PTS-STARTPTS[card];[2:v]fps={FPS},format=rgba,setpts=PTS-STARTPTS[bal];"
          f"[bg][card]overlay=0:{REG_Y}:eof_action=repeat[v1];[v1][bal]overlay=0:{REG_Y}:eof_action=repeat,trim=end_frame={N},format=yuv420p[v]")
    cmd = ['ffmpeg', '-hide_banner', '-y', '-ss', str(g['inicio']), '-t', f'{D + 1:.3f}', '-i', str(R / g['arquivo']),
           '-f', 'concat', '-safe', '0', '-i', str(TMP / 'card.ffconcat'), '-f', 'concat', '-safe', '0', '-i', str(TMP / 'balao.ffconcat'),
           '-i', str(R / 'audio/mix_final.wav'), '-filter_complex', fc, '-map', '[v]', '-map', '3:a',
           '-c:v', 'libx264', '-preset', 'slow', '-crf', '16', '-profile:v', 'high', '-level', '5.2', '-pix_fmt', 'yuv420p', '-g', '120', '-r', str(FPS),
           '-c:a', 'aac', '-b:a', '320k', '-ar', '48000', '-t', f'{D:.4f}', '-movflags', '+faststart', str(OUT)]
    with open(R / 'evidence' / 'render.log', 'w', encoding='utf-8') as log:
        if subprocess.run(cmd, stdout=log, stderr=subprocess.STDOUT).returncode: raise SystemExit('render falhou, ver evidence/render.log')
    print('video ok:', OUT)

if __name__ == '__main__':
    TMP.mkdir(parents=True, exist_ok=True)
    if ETAPA in ('audio', 'tudo'): montar_audio()
    if ETAPA in ('overlays', 'tudo'): montar_overlays()
    if ETAPA in ('video', 'tudo'): montar_video()
