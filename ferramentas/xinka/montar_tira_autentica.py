"""Vídeo no formato do canal de referência: tirinha traduzida mostrada QUADRO A QUADRO (cada quadro é um card),
texto em português digitado letra a letra no lugar do texto original, no ritmo da voz, sobre parkour 4K.
Uso: python montar_tirinha.py <pasta_do_video> <tomada> [audio|cards|video|tudo]"""
import json, math, re, subprocess, sys, wave, shutil, unicodedata, difflib
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import sys as _sys; from pathlib import Path as _Path
_sys.path.insert(0, str(_Path(__file__).resolve().parent))
from _fontes import fonte_ttf  # carrega a fonte com alternativa fora do Windows

R = Path(sys.argv[1]).resolve(); TOMADA = R / 'audio' / sys.argv[2]; ETAPA = sys.argv[3] if len(sys.argv) > 3 else 'tudo'
ROT = json.loads((R / 'roteiro.json').read_text(encoding='utf-8'))
TMP = R / 'cache_render'
FPS, W, H, SR = 60, 2160, 3840, 48000
OUT = R / 'saida' / ROT['saida']
LEAD = 0.25
GAP = 0.10                      # respiro padrão entre falas (a referência é bate-boca colado)
CARD_W, CARD_HMAX, CENTRO_Y = ROT.get('card_largura_4k',1800), ROT.get('card_altura_max_4k',2100), ROT.get('centro_y_4k',1760)
assert all(not p.get('extra_topo') for p in ROT['paineis'].values()), 'A montagem deve usar os quadros e areas de fala existentes.'
BLUR = ROT.get('desfoque_4k', 7)

def norm(t): return ''.join(c for c in unicodedata.normalize('NFD', t.lower()) if c.isalnum())

# ------------------------------------------------------------------ áudio
def ler(p): return np.frombuffer(subprocess.check_output(['ffmpeg', '-v', 'error', '-i', str(p), '-f', 'f32le', '-ac', '1', '-ar', str(SR), '-']), dtype=np.float32).copy()
def grava(p, a, canais=1):
    a = np.clip(a, -1, 1)
    if canais == 2: a = np.repeat(a[:, None], 2, axis=1)
    with wave.open(str(p), 'wb') as w: w.setnchannels(canais); w.setsampwidth(2); w.setframerate(SR); w.writeframes((a * 32767).astype(np.int16).tobytes())

def tempos_das_palavras():
    """liga cada palavra do roteiro a uma palavra ouvida pela transcrição (tempos reais)"""
    stt = json.loads((TOMADA / 'stt.json').read_text(encoding='utf-8'))
    ouv = [w for w in stt['words'] if w['type'] == 'word']
    rot = []
    for f in ROT['falas']:
        for k, tok in enumerate(f['texto'].split()): rot.append((f['n'], k, tok))
    a_ = [norm(t) for _, _, t in rot]; b_ = [norm(w['text']) for w in ouv]
    sm = difflib.SequenceMatcher(None, a_, b_, autojunk=False); mapa = {}
    for blk in sm.get_matching_blocks():
        for i in range(blk.size): mapa[blk.a + i] = ouv[blk.b + i]
    res = []
    for i, (n, k, tok) in enumerate(rot):
        if i in mapa: res.append([n, k, tok, mapa[i]['start'], mapa[i]['end']])
        else: res.append([n, k, tok, None, None])
    for i, r in enumerate(res):                                  # interpola o que a transcrição não pegou
        if r[3] is None:
            prev = next((res[j][4] for j in range(i - 1, -1, -1) if res[j][4] is not None), 0.0)
            nxt = next((res[j][3] for j in range(i + 1, len(res)) if res[j][3] is not None), prev + .3)
            r[3], r[4] = prev, max(prev + .05, min(nxt, prev + .3))
    falt = sum(1 for i in range(len(rot)) if i not in mapa)
    return res, falt

def montar_audio():
    a = ler(TOMADA / 'dialogo.mp3'); seg = json.loads((TOMADA / 'dialogo_tempos.json').read_text(encoding='utf-8'))['voice_segments']
    win = int(.01 * SR); env = np.array([np.sqrt((a[i:i + win] ** 2).mean()) for i in range(0, len(a) - win, win)])
    lim = max(env.max() * 10 ** (-38 / 20), 1e-4)                 # silêncio = 38 dB abaixo do pico
    palavras, faltando = tempos_das_palavras()
    blocos = []                                                   # (ini_orig, fim_orig, ini_saida)
    pos = LEAD; partes = [np.zeros(int(LEAD * SR), np.float32)]; gaps = {}; segs_out = {}
    for f, s in zip(ROT['falas'], seg):
        s0, s1 = s['start_time_seconds'], min(s['end_time_seconds'], len(a) / SR)
        # Segmentos do sintetizador podem terminar no meio da palavra.
        # Use a transcrição ouvida para recortar cada fala, com margens de áudio.
        spoken = [w for w in palavras if w[0] == f['n']]
        following = [w for w in palavras if w[0] == f['n'] + 1]
        if spoken and not f.get('sem_texto'):
            s0 = max(0.0, spoken[0][3] - .06)
            s1 = min(len(a)/SR, spoken[-1][4] + .10)
            if following:
                s1 = min(s1, (spoken[-1][4] + following[0][3]) / 2)
            assert s1 >= spoken[-1][4] - .001, 'Palavras de falas adjacentes se sobrepõem.'
        i0, i1 = int(s0 * 100), int(s1 * 100)
        voz = np.where(env[i0:i1] > lim)[0]
        v0 = s0 + voz[0] / 100 - .04 if len(voz) else s0; v1 = s0 + voz[-1] / 100 + .09 if len(voz) else s1
        v0, v1 = max(s0, v0), min(s1, v1)
        if spoken and not f.get('sem_texto'):
            v0 = min(v0, max(s0, spoken[0][3] - .04))
            v1 = max(v1, min(s1, spoken[-1][4] + .06))
        gap = f.get('pausa_antes', GAP if f['n'] > 1 else 0)
        gaps[f['n']] = (pos, pos + gap); partes.append(np.zeros(int(gap * SR), np.float32)); pos += gap
        # encolhe silêncios internos longos (> 0,30 s) para 0,20 s, mantendo gemidos e suspiros
        k0 = int(v0 * 100); k1 = int(v1 * 100); mudo = env[k0:k1] <= lim
        cortes = []; i = 0
        while i < len(mudo):
            if mudo[i]:
                j = i
                while j < len(mudo) and mudo[j]: j += 1
                if (j - i) / 100 > .30: cortes.append(((k0 + i) / 100 + .10, (k0 + j) / 100 - .10))
                i = j
            else: i += 1
        t = v0; seg_ini = pos
        for c0, c1 in cortes + [(v1, v1)]:
            pedaco = a[int(t * SR):int(c0 * SR)].copy()
            if len(pedaco) > 64:
                fd = min(len(pedaco) // 4, int(.008 * SR)); pedaco[:fd] *= np.linspace(0, 1, fd); pedaco[-fd:] *= np.linspace(1, 0, fd)
            blocos.append((t, c0, pos)); partes.append(pedaco); pos += len(pedaco) / SR; t = c1
        segs_out[f['n']] = (seg_ini, pos)
    partes.append(np.zeros(int(ROT.get('cauda_final', .7) * SR), np.float32)); pos += ROT.get('cauda_final', .7)
    voz = np.concatenate(partes); total = math.ceil(len(voz) / SR * FPS) / FPS; voz = np.pad(voz, (0, int(total * SR) - len(voz)))
    def mapeia(t):
        for b0, b1, o in blocos:
            if b0 - 1e-6 <= t <= b1 + 1e-6: return o + (t - b0)
        cand = [o + (b1 - b0) for b0, b1, o in blocos if b1 < t]
        return cand[-1] if cand else LEAD
    tl = []
    for f in ROT['falas']:
        ws = [(k, tok, mapeia(s0), mapeia(s1)) for n, k, tok, s0, s1 in palavras if n == f['n']]
        chars = []                                                # tempo em que cada letra aparece
        for k, tok, w0, w1 in ws:
            for c_i in range(len(tok)): chars.append(w0 + (w1 - w0) * c_i / max(1, len(tok)))
            chars.append(w1)                                      # o espaço depois da palavra
        s_ini, s_fim = segs_out[f['n']]
        ini, fim = (s_ini, s_fim) if f.get('sem_texto') else (max(ws[0][2], s_ini), min(ws[-1][3], s_fim))
        chars = [min(max(c, s_ini), s_fim) for c in chars]
        tl.append(dict(n=f['n'], quem=f['quem'], painel=f['painel'], texto=f['texto'], ini=ini, fim=fim, seg_ini=s_ini, seg_fim=s_fim,
                       chars=chars[:len(f['texto'])], gap=gaps[f['n']]))
    fx = np.zeros_like(voz)
    def poe(nome, t, ganho=1.0):
        s = ler(R / 'audio' / f'sfx_{nome}.mp3') * ganho; i = int(t * SR); j = min(len(fx), i + len(s)); fx[i:j] += s[:j - i]
    for f, t in zip(ROT['falas'], tl):
        if f.get('sfx_antes'): poe(f['sfx_antes'], t['gap'][0], .55)
        if f.get('sfx_silencio'): poe(f['sfx_silencio'], t['gap'][0] + .15, .45)
    grava(R / 'audio/voz_montada.wav', voz); grava(R / 'audio/mix_bruto.wav', voz + fx)
    med = subprocess.run(['ffmpeg', '-hide_banner', '-i', str(R / 'audio/mix_bruto.wav'), '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json', '-f', 'null', '-'], capture_output=True, text=True).stderr
    m = json.loads(med[med.rindex('{'):med.rindex('}') + 1])
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(R / 'audio/mix_bruto.wav'), '-af',
                    f"loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={m['input_i']}:measured_TP={m['input_tp']}:measured_LRA={m['input_lra']}:measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true",
                    '-ar', str(SR), '-ac', '2', str(R / 'audio/mix_ln.wav')], check=True)
    e = subprocess.run(['ffmpeg', '-hide_banner', '-i', str(R / 'audio/mix_ln.wav'), '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True).stderr
    I = float(re.findall(r'I:\s+(-?[\d.]+) LUFS', e)[-1]); P = float(re.findall(r'Peak:\s+(-?[\d.]+) dBFS', e)[-1]); g = min(-14 - I, -1.5 - P)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(R / 'audio/mix_ln.wav'), '-af', f'volume={g:.2f}dB', '-ar', str(SR), '-ac', '2', str(R / 'audio/mix_final.wav')], check=True)
    fala_letras = sum(len(f['texto']) for f in ROT['falas']); fala_tempo = sum(t['fim'] - t['ini'] for t in tl)
    json.dump({'tomada': TOMADA.name, 'duracao': total, 'falas': tl}, open(R / 'timeline.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print(f'audio ok: {total:.2f}s | palavras sem tempo na transcricao: {faltando} | ritmo {fala_letras/fala_tempo:.1f} letras/s nas falas | ganho {g:+.1f} dB')

# ------------------------------------------------------------------ cards (quadros da tirinha)
B = ROT.get('borda_px', 4)
def tirinha_limpa():
    im = Image.open(R / ROT['tirinha']).convert('RGB'); d = ImageDraw.Draw(im)
    for x0, y0, x1, y1 in ROT.get('apagar', []): d.rectangle((x0, y0, x1, y1), fill='white')
    for pontos in ROT.get('apagar_poligonos', []): d.polygon([tuple(p) for p in pontos], fill='white')
    for contorno in ROT.get('contornos', []): d.line([tuple(p) for p in contorno['pontos']], fill='black', width=contorno.get('largura', 3), joint='curve')
    return im

def painel_base(pid, tir):
    p = ROT['paineis'][pid]; x0, y0, x1, y1 = p['caixa']; E = p.get('extra_topo', 0)
    crop = tir.crop((x0, y0, x1, y1)); w, h = crop.size
    can = Image.new('RGB', (w, h + E), 'white'); can.paste(crop, (0, E)); d = ImageDraw.Draw(can)
    if E and p.get('tem_borda'): d.rectangle((B, E, w - B - 1, E + B + 1), fill='white')
    if E:
        d.rounded_rectangle((10, 10, w - 10, E - 20), radius=22, outline='black', width=3)
        tail=[(w//2-28,E-20),(w//2+8,E+16),(w//2+35,E-20)]
        d.polygon(tail, fill='white')
        d.line(tail[:2],fill='black',width=3)
        d.line(tail[1:],fill='black',width=3)
        d.rectangle((0,0,w-1,h+E-1),outline='black',width=B)
    elif not p.get('tem_borda'): d.rectangle((0, 0, w - 1, h + E - 1), outline='black', width=B)
    return can, (x0, y0, E)

def escala():
    larg = max(p['caixa'][2] - p['caixa'][0] for p in ROT['paineis'].values() if p.get('tem_borda'))
    alt = max(p['caixa'][3] - p['caixa'][1] for p in ROT['paineis'].values())
    return min(CARD_W / larg, CARD_HMAX / alt)
S = escala()
F_PX = ROT.get('fonte_px', 30)
FONTE = fonte_ttf(ROT.get('fonte_arquivo', r'C:\Windows\Fonts\Inkfree.ttf'), round(F_PX * 1.18 * S))
TRACO = max(1, round(FONTE.size * .055))

_FONTES = {}
def fonte_que_cabe(f, bx):
    """maior fonte (até o tamanho base) em que a linha mais larga cabe na caixa e o bloco não estoura a altura"""
    if f['n'] in _FONTES: return _FONTES[f['n']]
    tam = FONTE.size
    while tam > 20:
        fo = fonte_ttf(ROT.get('fonte_arquivo', r'C:\Windows\Fonts\Inkfree.ttf'), tam); tr = 0 if ROT.get('fonte_arquivo') else max(1, round(tam * .055))
        if len(bx) == 1:                                    # todas as linhas numa caixa
            b = bx[0]; ok = (max(fo.getlength(l) + 2 * tr for l in f['linhas']) <= (b[2] - b[0]) * .96
                            and tam * 1.08 * len(f['linhas']) <= (b[3] - b[1]) * 1.12)
        else:                                               # uma linha por caixa
            ok = all(fo.getlength(l) + 2 * tr <= (b[2] - b[0]) * .96 and tam <= (b[3] - b[1]) * 1.05 for l, b in zip(f['linhas'], bx))
        if ok: break
        tam -= 2
    _FONTES[f['n']] = (fo, tr); return fo, tr

def local(f, base):
    x0, y0, E = base
    if 'caixa_local' in f: cx = f['caixa_local']
    else: c = f['caixa']; cx = [c[0] - x0, c[1] - y0 + E, c[2] - x0, c[3] - y0 + E]
    cauda = f.get('cauda_local') or ([[a - x0, b - y0 + E] for a, b in f['cauda']] if 'cauda' in f else None)
    return cx, cauda

def card_img(pid, estados, cache_base={}):
    """estados: {n_fala: letras_visíveis} para as falas deste quadro"""
    if pid not in cache_base:
        tir = tirinha_limpa(); can, base = painel_base(pid, tir)
        big = can.resize((round(can.width * S), round(can.height * S)), Image.Resampling.LANCZOS).filter(ImageFilter.UnsharpMask(2, 70, 2))
        cache_base[pid] = (big, base)
    big, base = cache_base[pid]; im = big.copy(); d = ImageDraw.Draw(im)
    for f in ROT['falas']:
        if f['painel'] != pid or f['n'] not in estados or f.get('sem_texto'): continue
        n = estados[f['n']]
        if 'caixas' in f:                                   # uma linha em cada balão de uma cadeia
            x0, y0, E = base
            caixas = [[(c[0] - x0) * S, (c[1] - y0 + E) * S, (c[2] - x0) * S, (c[3] - y0 + E) * S] for c in f['caixas']]
            fo, tr = fonte_que_cabe(f, caixas)
            resta = n
            for l, bx in zip(f['linhas'], caixas):
                if resta > 0:
                    x = (bx[0] + bx[2]) / 2 - fo.getlength(l) / 2; y = (bx[1] + bx[3]) / 2 - fo.size * .54
                    d.text((x, y), l[:resta], font=fo, fill='black', stroke_width=tr, stroke_fill='black')
                resta -= len(l) + 1
            continue
        cx, cauda = local(f, base)
        bx = [v * S for v in cx]; fo, tr = fonte_que_cabe(f, [bx]); lh = fo.size * 1.08; tot = lh * len(f['linhas'])
        y = (bx[1] + bx[3]) / 2 - tot / 2
        if cauda and n > 0:
            (a0, b0), (a1, b1) = cauda; d.line([(a0 * S, b0 * S), (a1 * S, b1 * S)], fill='black', width=max(2, round(1.6 * S)))
        resta = n
        for l in f['linhas']:
            wl = fo.getlength(l); x = (bx[0] + bx[2]) / 2 - wl / 2
            if resta > 0: d.text((x, y), l[:resta], font=fo, fill='black', stroke_width=tr, stroke_fill='black')
            resta -= len(l) + 1; y += lh
    return im

def com_sombra(card, s=1.0, alfa=1.0):
    if abs(s - 1) > 1e-3: card = card.resize((max(1, round(card.width * s)), max(1, round(card.height * s))), Image.Resampling.BICUBIC)
    reg = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    sh = Image.new('RGBA', (card.width + 120, card.height + 120), (0, 0, 0, 0)); ImageDraw.Draw(sh).rectangle((60, 78, 60 + card.width, 78 + card.height), fill=(0, 0, 0, 120))
    sh = sh.filter(ImageFilter.GaussianBlur(26))
    x = (W - card.width) // 2; y = CENTRO_Y - card.height // 2
    reg.alpha_composite(sh, (x - 60, y - 60)); reg.alpha_composite(card.convert('RGBA'), (x, y))
    if alfa < 1: reg.putalpha(reg.split()[3].point(lambda v: int(v * alfa)))
    return reg

def creditos(reg):
    d = ImageDraw.Draw(reg); fo = fonte_ttf(r'C:\Windows\Fonts\segoeuib.ttf', 46)
    for i, t in enumerate(ROT['creditos_tela']):
        f = fo
        while d.textlength(t, font=f) > W - 140: f = fonte_ttf(r'C:\Windows\Fonts\segoeuib.ttf', f.size - 2)
        d.text(((W - d.textlength(t, font=f)) / 2, CENTRO_Y + CARD_HMAX // 2 + 60 + i * 62), t, font=f, fill=(255, 255, 255, 240), stroke_width=4, stroke_fill=(0, 0, 0, 210))
    return reg

def montar_cards():
    tl = json.loads((R / 'timeline.json').read_text(encoding='utf-8')); N = round(tl['duracao'] * FPS); falas = tl['falas']
    card_dir = (TMP / 'cards').resolve()
    assert card_dir.parent == (R / 'cache_render').resolve() and card_dir.name == 'cards'
    shutil.rmtree(card_dir, ignore_errors=True); card_dir.mkdir(parents=True, exist_ok=True)
    roteiro = {f['n']: f for f in ROT['falas']}
    def troca(f): return f.get('seg_ini', f['ini']) - .04      # o quadro troca quando a voz começa
    def estado(t):
        atual = falas[0]
        for f in falas:
            if t >= troca(f): atual = f
        prox = next((f for f in falas if t < troca(f)), None)
        if prox and roteiro[prox['n']].get('silencio_painel') and t >= prox['gap'][0] + .12:   # quadro mudo antes da próxima fala
            return (roteiro[prox['n']]['silencio_painel'], ())
        if t < troca(atual):                                             # antes da 1ª fala: quadro dela, sem texto
            return (atual['painel'], ())
        pid = atual['painel']; vis = []
        for f in falas:
            if ROT.get('legenda_unica') and f['n'] != atual['n']:
                continue
            if f['painel'] == pid and f['n'] <= atual['n'] and t >= troca(f) and not roteiro[f['n']].get('sem_texto'):
                vis.append((f['n'], sum(1 for c in f['chars'] if t >= c)))
        return (pid, tuple(vis))
    cache, seq = {}, []
    ent = round(.30 * FPS)
    for fr in range(N):
        t = fr / FPS; k = estado(t)
        pop = False  # quadros estaticos; apenas texto e cortes acompanham a fala
        chave = (k, fr) if pop else k
        if chave not in cache:
            img = card_img(k[0], dict(k[1]))
            if pop:
                u = (fr + 1) / ent; c1 = 1.5; s = .6 + .4 * (1 + (c1 + 1) * (u - 1) ** 3 + c1 * (u - 1) ** 2)
                reg = com_sombra(img, s, min(1, (fr + 1) / 7))
            else: reg = com_sombra(img)
            creditos(reg)
            p = TMP / 'cards' / f'e{len(cache):04d}.png'; reg.save(p, compress_level=2); cache[chave] = p
        if seq and seq[-1][0] == cache[chave]: seq[-1] = (cache[chave], seq[-1][1] + 1)
        else: seq.append((cache[chave], 1))
    linhas = ['ffconcat version 1.0']
    for img, n in seq: linhas += [f"file '{img.as_posix()}'", f'duration {n / FPS:.6f}']
    linhas.append(f"file '{seq[-1][0].as_posix()}'"); (TMP / 'cards.ffconcat').write_text('\n'.join(linhas) + '\n', encoding='utf-8')
    paineis = [s for s in dict.fromkeys(k[0] for k in cache if isinstance(k[0], str))]
    print(f'cards ok: {N} quadros de video, {len(cache)} imagens; escala da tirinha {S:.2f}x; fonte {FONTE.size}px')

def montar_video():
    tl = json.loads((R / 'timeline.json').read_text(encoding='utf-8')); D = tl['duracao']; N = round(D * FPS); g = ROT['gameplay']
    fc = (f"[0:v]crop=1215:2160:(iw-1215)/2:0,scale={W}:{H}:flags=lanczos,gblur=sigma={BLUR},eq=brightness=-0.03:saturation=1.08,fps={FPS},setpts=PTS-STARTPTS[bg];"
          f"[1:v]fps={FPS},format=rgba,setpts=PTS-STARTPTS[cd];[bg][cd]overlay=0:0:eof_action=repeat,trim=end_frame={N},format=yuv420p[v]")
    cmd = ['ffmpeg', '-hide_banner', '-y', '-ss', str(g['inicio']), '-t', f'{D + 1:.3f}', '-i', str(R / g['arquivo']),
           '-f', 'concat', '-safe', '0', '-i', str(TMP / 'cards.ffconcat'), '-i', str(R / 'audio/mix_final.wav'),
           '-filter_complex_threads', '2', '-filter_complex', fc, '-map', '[v]', '-map', '2:a', '-c:v', 'h264_nvenc', '-preset', 'p5', '-rc', 'vbr', '-cq', '20', '-b:v', '10M', '-maxrate', '14M', '-bufsize', '28M', '-profile:v', 'high', '-level', '5.2',
           '-pix_fmt', 'yuv420p', '-g', '120', '-r', str(FPS), '-c:a', 'aac', '-b:a', '320k', '-ar', '48000', '-t', f'{D:.4f}', '-movflags', '+faststart', str(OUT)]
    with open(R / 'evidence' / 'render.log', 'w', encoding='utf-8') as log:
        if subprocess.run(cmd, stdout=log, stderr=subprocess.STDOUT).returncode: raise SystemExit('render falhou, ver evidence/render.log')
    print('video ok:', OUT)

if __name__ == '__main__':
    TMP.mkdir(parents=True, exist_ok=True)
    if ETAPA in ('audio', 'tudo'): montar_audio()
    if ETAPA in ('cards', 'tudo'): montar_cards()
    if ETAPA in ('video', 'tudo'): montar_video()
