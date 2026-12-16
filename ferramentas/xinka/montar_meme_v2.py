"""Vídeo de meme v2 (padrão do Short de 660 mil views + tirinha real):
- tirinha pronta mostrada QUADRO A QUADRO, card grande (~93% da largura), ampliada com xBR 4x;
- texto em português dentro do PRÓPRIO balão original (interior apagado por preenchimento, o rabicho
  original continua apontando para quem fala); um balão só recebe falas do personagem dono dele;
- balões novos quando preciso, no tipo certo: fala, sussurro (tracejado), grito (estourado), pensamento (nuvem);
- sem créditos ou legendas na tela; parkour 4K com desfoque leve ao fundo.
Uso: python montar_meme_v2.py <pasta> <tomada> [limpar|audio|cards|video|tudo]"""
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
LEAD, GAP = 0.20, 0.08
CARD_WMAX, CARD_HMAX, CENTRO_Y = 2010, 2350, 1860       # ~93% da largura, como no Short de 660 mil views
BLUR = ROT.get('desfoque_4k', 4)
FONTE_ARQ = str((Path(__file__).parent / ROT['fonte']) if ROT.get('fonte') else r'C:\Windows\Fonts\Inkfree.ttf')
UP = ROT.get('ampliar', 4)                               # fator do xBR (1 = página já em alta, sem ampliar)
TXT_COR, TXT_CONT, TXT_MULT = ROT.get('texto_cor', 'black'), ROT.get('texto_contorno', None), ROT.get('contorno_mult', .05)
TOL_BALAO, MAX_BALAO, MAX_LETRA = ROT.get('tol_balao', 26), ROT.get('max_balao_px', 250000), ROT.get('max_letra_px', 4000)

def norm(t): return ''.join(c for c in unicodedata.normalize('NFD', t.lower()) if c.isalnum())

# ================================================================== limpeza dos balões
def maior_retangulo(mask):
    h = [0] * mask.shape[1]; best = (0, 0, 0, 0); area = 0
    for y, row in enumerate(mask):
        h = [a + 1 if v else 0 for a, v in zip(h, row)]; st = []
        for x, hh in enumerate(h + [0]):
            ini = x
            while st and st[-1][1] > hh:
                l, ph = st.pop(); ar = (x - l) * ph
                if ar > area: area = ar; best = (l, y - ph + 1, x, y + 1)
                ini = l
            if not st or st[-1][1] < hh: st.append((ini, hh))
    return best

def apagar_letras_soltas(arr, area, cor, folga=4):
    """apaga manchas escuras que ficaram INTEIRAS dentro da área marcada (letras que encostavam em outro balão
    e não viraram 'buraco'). O contorno do balão e o rabicho saem da área, então não são tocados."""
    H_, W_ = arr.shape[:2]
    x0, y0, x1, y1 = max(0, area[0] - folga), max(0, area[1] - folga), min(W_, area[2] + folga), min(H_, area[3] + folga)
    # só tinta forte conta como letra: o halo cinza do antisserrilhado ligava letras ao contorno do balão
    crop = arr[y0:y1, x0:x1]; esc = np.abs(crop.astype(int) - cor).max(axis=2) >= 110
    h, w = esc.shape; vis = np.zeros_like(esc); apagar = np.zeros_like(esc)
    for sy, sx in zip(*np.nonzero(esc)):
        if vis[sy, sx]: continue
        pilha = [(sy, sx)]; vis[sy, sx] = True; pts = []; borda = False
        while pilha:
            yy, xx = pilha.pop(); pts.append((yy, xx))
            if yy in (0, h - 1) or xx in (0, w - 1): borda = True
            for dy in (-1, 0, 1):
                for dx in (-1, 0, 1):
                    ny, nx = yy + dy, xx + dx
                    if 0 <= ny < h and 0 <= nx < w and esc[ny, nx] and not vis[ny, nx]: vis[ny, nx] = True; pilha.append((ny, nx))
        if not borda and len(pts) < MAX_LETRA:
            for yy, xx in pts: apagar[yy, xx] = True
    if apagar.any():
        a2 = apagar.copy()
        for _ in range(2):                                    # engorda 2 px para levar o halo junto
            b_ = a2.copy(); b_[1:] |= a2[:-1]; b_[:-1] |= a2[1:]; b_[:, 1:] |= a2[:, :-1]; b_[:, :-1] |= a2[:, 1:]; a2 = b_
        claro = np.abs(crop.astype(int) - cor).max(axis=2) < 110   # não mexe em tinta forte de fora da letra (contorno)
        alvo = a2 & (apagar | claro)
        crop[alvo] = cor; arr[y0:y1, x0:x1] = crop

def limpar():
    """apaga o texto original de cada balão listado e mede a área útil (maior retângulo interno)"""
    orig = Image.open(R / ROT['tirinha']).convert('RGB'); arr = np.asarray(orig).copy()
    info = {}
    itens = list(ROT.get('baloes', {}).items()) + [(f'fixo{i}', {'area': t['area']}) for i, t in enumerate(ROT.get('textos_fixos', [])) if not t.get('sem_limpar')]
    import cv2
    def inpaint(r):
        x0, y0, x1, y1 = r[:4]; M_ = 24                                      # margem: o inpaint precisa de pixels conhecidos em volta
        X0, Y0, X1, Y1 = max(0, x0 - M_), max(0, y0 - M_), min(arr.shape[1], x1 + M_), min(arr.shape[0], y1 + M_)
        sub = arr[y0:y1, x0:x1]
        borda = np.concatenate([sub[0], sub[-1], sub[:, 0], sub[:, -1]]).astype(int); fundo = np.median(borda, axis=0)
        m = (np.abs(sub.astype(int) - fundo).max(axis=2) > ROT.get('tol_inpaint', 45)).astype('uint8') * 255
        if len(r) > 4 and r[4] == 'todo': m[:] = 255
        m = cv2.dilate(m, np.ones((9, 9), np.uint8))
        mg = np.zeros((Y1 - Y0, X1 - X0), 'uint8'); mg[y0 - Y0:y1 - Y0, x0 - X0:x1 - X0] = m
        arr[Y0:Y1, X0:X1] = cv2.inpaint(np.ascontiguousarray(arr[Y0:Y1, X0:X1]), mg, 9, cv2.INPAINT_TELEA)
    for r in ROT.get('inpaint', []): inpaint(r)
    for e in ROT.get('preencher', []):
        if e.get('semente'):                                          # região clara (tela/placa) a partir de uma semente + letras dentro
            sx, sy = e['semente']; claro = (arr.min(axis=2) > e.get('min_claro', 200)).astype('uint8')
            lx0, ly0, lx1, ly1 = e['limite']; lm = np.zeros_like(claro); lm[ly0:ly1, lx0:lx1] = 1; claro &= lm
            n_, lab = cv2.connectedComponents(claro, connectivity=4); comp = lab == lab[sy, sx]
            ys, xs = np.where(comp); l, t, r_, btm = xs.min(), ys.min(), xs.max() + 1, ys.max() + 1; reg = comp[t:btm, l:r_]
            n2, fora = cv2.connectedComponents(np.pad(~reg, 1, constant_values=True).astype('uint8'), connectivity=4)
            cheio = reg | (fora[1:-1, 1:-1] != fora[0, 0]); sub = arr[t:btm, l:r_]; sub[cheio] = e.get('cor', [245, 246, 248]); arr[t:btm, l:r_] = sub
            continue
        x0, y0, x1, y1 = e['elipse']; m = Image.new('L', (arr.shape[1], arr.shape[0]), 0)
        ImageDraw.Draw(m).ellipse((x0, y0, x1, y1), fill=255); m = np.asarray(m) > 0
        if e.get('x_max'): m[:, e['x_max']:] = False
        if e.get('x_so_texto'):
            q = arr.astype(int); sat = q.max(axis=2) - q.min(axis=2); txt = (sat > 70) | (q.min(axis=2) > 236)
            txt = cv2.dilate(txt.astype('uint8'), np.ones((5, 5), np.uint8)).astype(bool)
            m[:, e['x_so_texto']:] &= txt[:, e['x_so_texto']:]
        arr[m] = e.get('cor', [255, 255, 255])
    for bid, b in itens:
        if b.get('livre'):
            inpaint(b['area']); info[bid] = {'texto': list(b['area'])}; continue
        x0, y0, x1, y1 = b['area']; cx, cy = (x0 + x1) // 2, (y0 + y1) // 2
        if ROT.get('modo_balao') == 'contorno':
            # balão com contorno preto fechado (mangá colorido, fundo semitransparente): enche tudo que não é tinta preta,
            # limitado à página; as letras viram buracos e são preenchidas junto
            pg = next(pp['caixa'] for pp in ROT['paineis'].values() if pp['caixa'][1] <= cy < pp['caixa'][3])
            sub = arr[pg[1]:pg[3], pg[0]:pg[2]]; lumg = sub.astype(int).mean(axis=2)
            ref = np.median(arr[y0:y1, x0:x1].astype(int).mean(axis=2))
            livre = lumg > ref * ROT.get('fator_contorno', .5)
            if b.get('limite'):
                lx0, ly0, lx1, ly1 = b['limite']; mlim = np.zeros_like(livre); mlim[max(0, ly0 - pg[1]):ly1 - pg[1], max(0, lx0 - pg[0]):lx1 - pg[0]] = True; livre &= mlim
            lim = min(MAX_BALAO, ROT.get('fator_area_balao', 4) * (x1 - x0) * (y1 - y0)); ok = False; tam_vistos = []
            sementes = [(cx, cy)] + [(x0 + (x1 - x0) * a // 6, y0 + (y1 - y0) * b_ // 6) for a in range(1, 6) for b_ in range(1, 6)]
            for K in (0, 15, 25, 35):                                      # sem fechar; depois fechando frestas cada vez maiores
                if K: ker = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (K, K)); parede = cv2.dilate((~livre).astype('uint8'), ker)
                else: parede = (~livre).astype('uint8')
                lab_n, lab = cv2.connectedComponents((1 - parede).astype('uint8'), connectivity=4)
                for sx, sy in sementes:
                    k = lab[sy - pg[1], sx - pg[0]]
                    if not k: continue
                    comp = lab == k; n_ = int(comp.sum()); tam_vistos.append((K, n_))
                    if 800 < n_ < lim:
                        if b.get('uniao'):
                            ks = {lab[yy - pg[1], xx - pg[0]] for xx, yy in sementes} - {0}
                            comp = np.isin(lab, [kk for kk in ks if (lab == kk).sum() < lim])
                        if K: comp = cv2.dilate(comp.astype('uint8'), ker).astype(bool) & livre
                        ok = True
                    break
                if ok: break
            if ok and b.get('convexo', True):                              # balão convexo: enche o casco (leva letras que cruzavam a borda)
                pts = cv2.findNonZero(comp.astype('uint8')); hull = cv2.convexHull(pts); casco = np.zeros(comp.shape, 'uint8')
                cv2.fillPoly(casco, [hull], 1); casco = cv2.erode(casco, np.ones((5, 5), np.uint8)).astype(bool); comp = comp | casco
            if not ok: print('   tamanhos vistos', bid, tam_vistos[:6], 'limite', lim)
            if ok:
                ys, xs = np.where(comp); l, t, r_, btm = int(xs.min()), int(ys.min()), int(xs.max()) + 1, int(ys.max()) + 1
                reg = comp[t:btm, l:r_]
                fora_n, fora = cv2.connectedComponents(np.pad(~reg, 1, constant_values=True).astype('uint8'), connectivity=4)
                cheio = reg | (fora[1:-1, 1:-1] != fora[0, 0])
                px = sub[t:btm, l:r_][reg].astype(int); lum = px.mean(1)
                sel = (lum <= np.percentile(lum, 70)) & (lum >= np.percentile(lum, 10)); cor = np.median(px[sel] if sel.any() else px, axis=0).astype(int)
                bloco = sub[t:btm, l:r_]; bloco[cheio] = cor; sub[t:btm, l:r_] = bloco; arr[pg[1]:pg[3], pg[0]:pg[2]] = sub
                ex, ey = int((x1 - x0) * .12) + 6, int((y1 - y0) * .25) + 6
                perto = np.zeros_like(cheio); ox, oy = pg[0] + l, pg[1] + t
                py0, py1 = max(0, y0 - ey - oy), min(cheio.shape[0], y1 + ey - oy); px0, px1 = max(0, x0 - ex - ox), min(cheio.shape[1], x1 + ex - ox)
                perto[py0:py1, px0:px1] = cheio[py0:py1, px0:px1]
                a0, b0, a1, b1 = maior_retangulo(perto)
                mx = max(5, int((a1 - a0) * .07)); my = max(3, int((b1 - b0) * .06))
                caixa_t = [ox + a0 + mx, oy + b0 + my, ox + a1 - mx, oy + b1 - my]
                if ROT.get('caixa_texto') == 'area': ix, iy = (x1 - x0) * .03, (y1 - y0) * .03; caixa_t = [int(x0 + ix), int(y0 + iy), int(x1 - ix), int(y1 - iy)]
                elif (caixa_t[2] - caixa_t[0]) * (caixa_t[3] - caixa_t[1]) < .45 * (x1 - x0) * (y1 - y0):
                    ix, iy = (x1 - x0) * .04, (y1 - y0) * .04; caixa_t = [int(x0 + ix), int(y0 + iy), int(x1 - ix), int(y1 - iy)]
                info[bid] = {'interior': [ox, oy, ox + r_ - l, oy + btm - t], 'texto': caixa_t, 'cor': cor.tolist()}; continue
            print('  aviso: balão', bid, 'sem contorno fechado; usando o modo por cor')
        # cor do fundo do balão (branco na maioria; alguns autores usam balão colorido, ex. o do Sauron)
        px = arr[y0:y1, x0:x1].reshape(-1, 3).astype(int); lum = px.mean(1)
        cor = np.median(px[lum >= np.percentile(lum, 55)], axis=0).astype(int)
        branco = (np.abs(arr.astype(int) - cor).max(axis=2) < TOL_BALAO)
        cand = np.argwhere(branco[y0:y1, x0:x1]); ok = False
        if len(cand):
            d = (cand[:, 0] + y0 - cy) ** 2 + (cand[:, 1] + x0 - cx) ** 2
            for k in np.argsort(d)[::max(1, len(d) // 25)][:25]:
                sy, sx = cand[k][0] + y0, cand[k][1] + x0
                m = Image.fromarray((branco * 255).astype('uint8')).copy(); ImageDraw.floodfill(m, (int(sx), int(sy)), 128, thresh=0)
                comp = np.asarray(m) == 128; n = int(comp.sum())
                if 800 < n < MAX_BALAO: ok = True; break
        if not ok:
            print('  aviso: balão', bid, 'sem interior fechado; apagando só a área marcada')
            arr[y0:y1, x0:x1] = cor; info[bid] = {'texto': [x0 + 4, y0 + 2, x1 - 4, y1 - 2]}; continue
        ys, xs = np.where(comp); l, t, r_, btm = int(xs.min()), int(ys.min()), int(xs.max()) + 1, int(ys.max()) + 1
        reg = comp[t:btm, l:r_]
        inv = Image.fromarray(np.pad(np.where(reg, 0, 255).astype('uint8'), 1, constant_values=255)).copy(); ImageDraw.floodfill(inv, (0, 0), 128, thresh=0)
        cheio = reg | (np.asarray(inv)[1:-1, 1:-1] == 255)          # interior + letras (buracos)
        # engorda 1 px para levar a borda antialiasing das letras, sem passar do contorno
        sub = arr[t:btm, l:r_]; sub[cheio] = cor; arr[t:btm, l:r_] = sub
        apagar_letras_soltas(arr, b['area'], cor)
        # o retângulo do texto é procurado só perto da área marcada: balões que se encostam
        # formam uma única mancha branca, e o texto não pode pular para o balão vizinho
        ex, ey = int((x1 - x0) * .12) + 6, int((y1 - y0) * .25) + 6
        perto = np.zeros_like(cheio)
        py0, py1 = max(0, y0 - ey - t), min(cheio.shape[0], y1 + ey - t); px0, px1 = max(0, x0 - ex - l), min(cheio.shape[1], x1 + ex - l)
        perto[py0:py1, px0:px1] = cheio[py0:py1, px0:px1]
        a0, b0, a1, b1 = maior_retangulo(perto)
        mx = max(5, int((a1 - a0) * .06)); my = max(3, int((b1 - b0) * .08))
        caixa_t = [l + a0 + mx, t + b0 + my, l + a1 - mx, t + b1 - my]
        # balões redondos/altos: o maior retângulo vira uma faixa fina e a letra fica minúscula;
        # nesse caso usa a área marcada (que já é o miolo do balão), um pouco recolhida
        if (caixa_t[2] - caixa_t[0]) * (caixa_t[3] - caixa_t[1]) < .45 * (x1 - x0) * (y1 - y0):
            ix, iy = (x1 - x0) * .07, (y1 - y0) * .07
            caixa_t = [int(x0 + ix), int(y0 + iy), int(x1 - ix), int(y1 - iy)]
        info[bid] = {'interior': [l, t, r_, btm], 'texto': caixa_t}
    if ROT.get('caixa_texto') == 'area_marcada':                # balão retangular detectado: o texto vai no próprio retângulo do balão
        for bid, b in ROT.get('baloes', {}).items():
            if b.get('livre') or bid not in info: continue
            x0, y0, x1, y1 = b['area']; ix, iy = (x1 - x0) * ROT.get('margem_x', .07), (y1 - y0) * ROT.get('margem_y', .10)
            info[bid]['texto'] = [int(x0 + ix), int(y0 + iy), int(x1 - ix), int(y1 - iy)]
    for bid, b in ROT.get('baloes', {}).items():
        if b.get('caixa') and bid in info: info[bid]['texto'] = b['caixa']
    for r in ROT.get('apagar', []):                         # retângulos extras (restos de letras na borda de placas)
        x0, y0, x1, y1 = r[:4]; px = arr[y0:y1, x0:x1].reshape(-1, 3).astype(int); lum = px.mean(1)
        cor = np.median(px[lum >= np.percentile(lum, 60)], axis=0).astype(int) if len(r) < 5 else np.array(r[4])
        sub = arr[y0:y1, x0:x1]
        escuro = (np.abs(sub.astype(int) - cor).max(axis=2) >= 40) & (sub.max(axis=2) < 150)   # só tinta escura, nunca cor
        sub[escuro] = cor; arr[y0:y1, x0:x1] = sub
    if ROT.get('tracos'):                                             # repõe pedaços de contorno apagados junto com letras que vazavam
        im_ = Image.fromarray(arr); d_ = ImageDraw.Draw(im_)
        for x0, y0, x1, y1, lw, dx in ROT['tracos']:
            d_.line([(x0 + dx, y0), (x1 + dx, y1)], fill='white', width=lw + 4); d_.line([(x0, y0), (x1, y1)], fill='black', width=lw)
        arr = np.asarray(im_).copy()
    TMP.mkdir(parents=True, exist_ok=True)
    limpa = TMP / 'tirinha_limpa.png'; Image.fromarray(arr).save(limpa)
    up = TMP / 'tirinha_xbr.png'
    if UP == 1: shutil.copy(limpa, up)
    else: subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(limpa), '-vf', f'xbr={UP}', str(up)], check=True)
    (R / 'baloes_medidos.json').write_text(json.dumps(info, indent=1), encoding='utf-8')
    print(f'limpeza ok: {len(info)} balões; tirinha ampliada {UP}x com xBR')

# ================================================================== áudio (mesma lógica das tirinhas)
def ler(p): return np.frombuffer(subprocess.check_output(['ffmpeg', '-v', 'error', '-i', str(p), '-f', 'f32le', '-ac', '1', '-ar', str(SR), '-']), dtype=np.float32).copy()
def grava(p, a, canais=1):
    a = np.clip(a, -1, 1)
    if canais == 2: a = np.repeat(a[:, None], 2, axis=1)
    with wave.open(str(p), 'wb') as w: w.setnchannels(canais); w.setsampwidth(2); w.setframerate(SR); w.writeframes((a * 32767).astype(np.int16).tobytes())

def tempos_das_palavras():
    stt = json.loads((TOMADA / 'stt.json').read_text(encoding='utf-8'))
    ouv = [w for w in stt['words'] if w['type'] == 'word']; rot = []
    for f in ROT['falas']:
        for k, tok in enumerate(f['texto'].split()): rot.append((f['n'], k, tok))
    sm = difflib.SequenceMatcher(None, [norm(t) for _, _, t in rot], [norm(w['text']) for w in ouv], autojunk=False); mapa = {}
    for blk in sm.get_matching_blocks():
        for i in range(blk.size): mapa[blk.a + i] = ouv[blk.b + i]
    res = [[n, k, tok, mapa[i]['start'], mapa[i]['end']] if i in mapa else [n, k, tok, None, None] for i, (n, k, tok) in enumerate(rot)]
    for i, r in enumerate(res):
        if r[3] is None:
            prev = next((res[j][4] for j in range(i - 1, -1, -1) if res[j][4] is not None), 0.0)
            nxt = next((res[j][3] for j in range(i + 1, len(res)) if res[j][3] is not None), prev + .3)
            r[3], r[4] = prev, max(prev + .05, min(nxt, prev + .3))
    return res, sum(1 for i in range(len(rot)) if i not in mapa)

def limites_por_stt(seg, dur, env):
    """25/11: com o eleven_v4 os voice_segments da ElevenLabs vieram adiantados 0,3-0,9 s (o fim de uma fala caía
    no começo da seguinte). Com roteiro['limites'] == 'stt', corta no ponto mais silencioso entre a última palavra
    ouvida (Scribe) de uma fala e a primeira da seguinte. Fala sem palavra (chiado, grito) usa o evento de áudio."""
    stt = json.loads((TOMADA / 'stt.json').read_text(encoding='utf-8'))
    ouv = [w for w in stt['words'] if w['type'] == 'word']; evs = [w for w in stt['words'] if w['type'] == 'audio_event']
    rot = [(f['n'], tok) for f in ROT['falas'] for tok in f['texto'].split()]
    sm = difflib.SequenceMatcher(None, [norm(t) for _, t in rot], [norm(w['text']) for w in ouv], autojunk=False); prim, ult = {}, {}
    for blk in sm.get_matching_blocks():
        for i in range(blk.size):
            n = rot[blk.a + i][0]; w = ouv[blk.b + i]
            prim[n] = min(prim.get(n, 1e9), w['start']); ult[n] = max(ult.get(n, -1.0), w['end'])
    ns = [f['n'] for f in ROT['falas']]
    for i, n in enumerate(ns):
        if n in prim: continue
        antes = max([ult[m] for m in ns[:i] if m in ult], default=0.0)
        depois = min([prim[m] for m in ns[i + 1:] if m in prim], default=dur)
        ev = [e for e in evs if e['start'] >= antes - .05 and e['end'] <= depois + .05]
        if ev: prim[n], ult[n] = ev[0]['start'], ev[-1]['end']
    cortes = [0.0]
    for i in range(len(ns) - 1):
        a_, b_ = ns[i], ns[i + 1]; c = seg[i]['end_time_seconds']
        if a_ in ult and b_ in prim and prim[b_] >= ult[a_] - .02:
            x0 = int(ult[a_] * 100); x1 = max(x0 + 1, int(prim[b_] * 100)); jan = env[x0:x1]
            cand = (x0 + int(np.argmin(np.convolve(jan, np.ones(3) / 3, 'same')))) / 100 if len(jan) > 2 else (ult[a_] + prim[b_]) / 2
            if abs(cand - c) <= 2.0: c = cand
        man = ROT.get('cortes_manuais', {}).get(str(a_))   # 25/11: corte medido à mão (tempo na tomada), quando o STT erra
        if man is not None: c = float(man)
        cortes.append(max(c, cortes[-1] + .05))
    cortes.append(dur)
    print('limites (stt):', ' '.join(f'{x:.2f}' for x in cortes[1:-1]))
    return [(cortes[i], cortes[i + 1]) for i in range(len(ns))]

def montar_audio():
    a = ler(TOMADA / 'dialogo.mp3'); seg = json.loads((TOMADA / 'dialogo_tempos.json').read_text(encoding='utf-8'))['voice_segments']
    win = int(.01 * SR); env = np.array([np.sqrt((a[i:i + win] ** 2).mean()) for i in range(0, len(a) - win, win)])
    lim = max(env.max() * 10 ** (-38 / 20), 1e-4); palavras, faltando = tempos_das_palavras()
    blocos = []; pos = LEAD; partes = [np.zeros(int(LEAD * SR), np.float32)]; gaps = {}; segs = {}
    lims = limites_por_stt(seg, len(a) / SR, env) if ROT.get('limites') == 'stt' else None
    for idx, (f, s) in enumerate(zip(ROT['falas'], seg)):
        s0, s1 = s['start_time_seconds'], min(s['end_time_seconds'], len(a) / SR)
        if s is seg[-1]: s1 = len(a) / SR   # 20/11: o tempo da ElevenLabs fecha a última fala cedo e cortava as palavras finais
        if lims: s0, s1 = lims[idx]
        voz = np.where(env[int(s0 * 100):int(s1 * 100)] > lim)[0]
        v0 = max(s0, s0 + voz[0] / 100 - .04) if len(voz) else s0; v1 = min(s1, s0 + voz[-1] / 100 + .09) if len(voz) else s1
        gap = f.get('pausa_antes', GAP if f['n'] > 1 else 0)
        gaps[f['n']] = (pos, pos + gap); partes.append(np.zeros(int(gap * SR), np.float32)); pos += gap
        k0 = int(v0 * 100); mudo = env[k0:int(v1 * 100)] <= lim; cortes = []; i = 0
        while i < len(mudo):
            if mudo[i]:
                j = i
                while j < len(mudo) and mudo[j]: j += 1
                if (j - i) / 100 > ROT.get('corte_silencio', .28): cortes.append(((k0 + i) / 100 + ROT.get('folga_corte', .09), (k0 + j) / 100 - ROT.get('folga_corte', .09)))
                i = j
            else: i += 1
        t = v0; ini = pos; ganho = 10 ** (f.get('ganho_db', 0) / 20)
        for c0, c1 in cortes + [(v1, v1)]:
            p = a[int(t * SR):int(c0 * SR)].copy() * ganho
            if len(p) > 64:
                fd = min(len(p) // 4, int(.008 * SR)); p[:fd] *= np.linspace(0, 1, fd); p[-fd:] *= np.linspace(1, 0, fd)
            blocos.append((t, c0, pos)); partes.append(p); pos += len(p) / SR; t = c1
        segs[f['n']] = (ini, pos)
    cauda = ROT.get('cauda_final', .6); partes.append(np.zeros(int(cauda * SR), np.float32))
    voz = np.concatenate(partes); total = math.ceil(len(voz) / SR * FPS) / FPS; voz = np.pad(voz, (0, max(0, round(total * SR) - len(voz))))
    def mapeia(t):
        for b0, b1, o in blocos:
            if b0 - 1e-6 <= t <= b1 + 1e-6: return o + (t - b0)
        c = [o + (b1 - b0) for b0, b1, o in blocos if b1 < t]; return c[-1] if c else LEAD
    tl = []
    for f in ROT['falas']:
        ws = [(tok, mapeia(s0), mapeia(s1)) for n, k, tok, s0, s1 in palavras if n == f['n']]; chars = []
        for tok, w0, w1 in ws:
            chars += [w0 + (w1 - w0) * i / max(1, len(tok)) for i in range(len(tok))] + [w1]
        si, sf = segs[f['n']]; chars = [min(max(c, si), sf) for c in chars][:len(f['texto'])]
        tl.append(dict(n=f['n'], painel=f['painel'], balao=f.get('balao'), texto=f['texto'], seg_ini=si, seg_fim=sf,
                       ini=max(ws[0][1], si), fim=min(ws[-1][2], sf), chars=chars, gap=gaps[f['n']]))
    fx = np.zeros_like(voz)
    def poe(nome, t, ganho):
        s = ler(R / 'audio' / f'sfx_{nome}.mp3') * ganho; i = max(0, int(t * SR)); j = min(len(fx), i + len(s)); fx[i:j] += s[:j - i]
    for f, t in zip(ROT['falas'], tl):
        for e in f.get('sfx', []):                     # {"nome":..., "quando":"gap"|"inicio", "atraso":s, "ganho":g}
            base = t['gap'][0] if e.get('quando', 'gap') == 'gap' else t['seg_ini']
            poe(e['nome'], base + e.get('atraso', 0), e.get('ganho', .5))
    grava(R / 'audio/mix_bruto.wav', voz + fx)
    med = subprocess.run(['ffmpeg', '-hide_banner', '-i', str(R / 'audio/mix_bruto.wav'), '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json', '-f', 'null', '-'], capture_output=True, text=True).stderr
    m = json.loads(med[med.rindex('{'):med.rindex('}') + 1])
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(R / 'audio/mix_bruto.wav'), '-af',
                    f"loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={m['input_i']}:measured_TP={m['input_tp']}:measured_LRA={m['input_lra']}:measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true",
                    '-ar', str(SR), '-ac', '2', str(R / 'audio/mix_ln.wav')], check=True)
    e = subprocess.run(['ffmpeg', '-hide_banner', '-i', str(R / 'audio/mix_ln.wav'), '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True).stderr
    I = float(re.findall(r'I:\s+(-?[\d.]+) LUFS', e)[-1]); P = float(re.findall(r'Peak:\s+(-?[\d.]+) dBFS', e)[-1]); g = min(-14 - I, -1.5 - P)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(R / 'audio/mix_ln.wav'), '-af', f'volume={g:.2f}dB', '-ar', str(SR), '-ac', '2', str(R / 'audio/mix_final.wav')], check=True)
    letras = sum(len(f['texto']) for f in ROT['falas']); tempo = sum(t['fim'] - t['ini'] for t in tl)
    json.dump({'tomada': TOMADA.name, 'duracao': total, 'falas': tl}, open(R / 'timeline.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print(f'audio ok: {total:.2f}s | sem tempo na transcricao: {faltando} | ritmo {letras/tempo:.1f} letras/s | ganho {g:+.1f} dB')

# ================================================================== cards
def escala_painel(p):
    x0, y0, x1, y1 = p['caixa']; return min(CARD_WMAX / (x1 - x0), CARD_HMAX / (y1 - y0 + p.get('extra_topo', 0)))

_BASE = {}
def base_painel(pid):
    if pid in _BASE: return _BASE[pid]
    p = ROT['paineis'][pid]; x0, y0, x1, y1 = p['caixa']; s = escala_painel(p)
    big = Image.open(TMP / 'tirinha_xbr.png').convert('RGB').crop((x0 * UP, y0 * UP, x1 * UP, y1 * UP))
    big = big.resize((round((x1 - x0) * s), round((y1 - y0) * s)), Image.Resampling.LANCZOS)
    if p.get('borda_extra'):
        d = ImageDraw.Draw(big); d.rectangle((0, 0, big.width - 1, big.height - 1), outline='black', width=max(3, round(p['borda_extra'] * s)))
    # textos desenhados na arte (placas, cartões): o original já foi apagado na limpeza; escreve a tradução fixa
    for tf in ROT.get('textos_fixos', []):
        a = tf['area']
        if a[2] <= x0 or a[0] >= x1 or a[3] <= y0 or a[1] >= y1: continue
        caixa = ((a[0] - x0) * s, (a[1] - y0) * s, (a[2] - x0) * s, (a[3] - y0) * s)
        fo, tr, linhas = quebra_e_fonte({'texto': tf['texto'], 'escala_fonte': tf.get('escala_fonte', 1.2)}, caixa, s, ('fixo', tf['texto'], pid))
        lh = fo.size * 1.06
        if tf.get('angulo'):                                   # texto inclinado (placa/cartaz torto): desenha numa camada e gira
            cw, ch = int(caixa[2] - caixa[0]), int(caixa[3] - caixa[1])
            cam = Image.new('RGBA', (cw, ch), (0, 0, 0, 0)); dc = ImageDraw.Draw(cam); y = ch / 2 - lh * len(linhas) / 2
            for l in linhas:
                dc.text((cw / 2 - fo.getlength(l) / 2, y), l, font=fo, fill='black', stroke_width=tr, stroke_fill='black'); y += lh
            cam = cam.rotate(tf['angulo'], resample=Image.Resampling.BICUBIC, expand=True)
            cxm, cym = (caixa[0] + caixa[2]) / 2, (caixa[1] + caixa[3]) / 2
            big.paste(cam, (int(cxm - cam.width / 2), int(cym - cam.height / 2)), cam)
            continue
        d = ImageDraw.Draw(big); y = (caixa[1] + caixa[3]) / 2 - lh * len(linhas) / 2
        for l in linhas:
            d.text(((caixa[0] + caixa[2]) / 2 - fo.getlength(l) / 2, y), l, font=fo, fill=tf.get('cor', TXT_COR), stroke_width=tr, stroke_fill=tf.get('contorno', TXT_CONT or tf.get('cor', TXT_COR))); y += lh
    _BASE[pid] = (big, s, (x0, y0)); return _BASE[pid]

def pontos_elipse(cx, cy, a, b, n=180): return [(cx + a * math.cos(2 * math.pi * k / n), cy + b * math.sin(2 * math.pi * k / n)) for k in range(n)]

def desenha_balao_novo(img, nb, s, orig):
    """balão novo em coordenadas da tirinha: tipo fala | sussurro | grito | pensamento; 'ponta' = boca de quem fala"""
    ox, oy = orig; d = ImageDraw.Draw(img)
    x0, y0, x1, y1 = [(v - (ox if i % 2 == 0 else oy)) * s for i, v in enumerate(nb['caixa'])]
    px, py = (nb['ponta'][0] - ox) * s, (nb['ponta'][1] - oy) * s
    cx, cy, a, b = (x0 + x1) / 2, (y0 + y1) / 2, (x1 - x0) / 2, (y1 - y0) / 2
    lw = max(4, round(2.2 * s)); tipo = nb.get('tipo', 'fala')
    ang = math.atan2(py - cy, px - cx); bw = .22                         # base do rabicho na borda, virada para a ponta
    base1 = (cx + a * .92 * math.cos(ang - bw), cy + b * .92 * math.sin(ang - bw)); base2 = (cx + a * .92 * math.cos(ang + bw), cy + b * .92 * math.sin(ang + bw))
    if tipo == 'pensamento':
        for k in range(14):
            t = 2 * math.pi * k / 14; r = min(a, b) * .32
            bx_, by_ = cx + a * .9 * math.cos(t), cy + b * .9 * math.sin(t)
            d.ellipse((bx_ - r - lw, by_ - r - lw, bx_ + r + lw, by_ + r + lw), fill='black')
        d.ellipse((x0 - lw, y0 - lw, x1 + lw, y1 + lw), fill='black')
        for k in range(14):
            t = 2 * math.pi * k / 14; r = min(a, b) * .32; bx_, by_ = cx + a * .9 * math.cos(t), cy + b * .9 * math.sin(t)
            d.ellipse((bx_ - r, by_ - r, bx_ + r, by_ + r), fill='white')
        d.ellipse((x0, y0, x1, y1), fill='white')
        for rr, u in ((min(a, b) * .22, .45), (min(a, b) * .15, .7), (min(a, b) * .09, .9)):
            ex = cx + a * math.cos(ang) + (px - cx - a * math.cos(ang)) * u; ey = cy + b * math.sin(ang) + (py - cy - b * math.sin(ang)) * u
            d.ellipse((ex - rr - lw, ey - rr - lw, ex + rr + lw, ey + rr + lw), fill='black'); d.ellipse((ex - rr, ey - rr, ex + rr, ey + rr), fill='white')
        return (cx - a * .68, cy - b * .62, cx + a * .68, cy + b * .62)
    if tipo == 'grito':
        pts = []
        for k in range(36):
            t = 2 * math.pi * k / 36; f_ = 1.0 if k % 2 == 0 else 1.22
            pts.append((cx + a * f_ * math.cos(t), cy + b * f_ * math.sin(t)))
        d.polygon(pts, fill='white', outline='black', width=lw)
        d.polygon([base1, (px, py), base2], fill='white', outline='black', width=lw)
        d.polygon([base1, base2, (cx, cy)], fill='white')
        return (cx - a * .66, cy - b * .6, cx + a * .66, cy + b * .6)
    # fala e sussurro: elipse + rabicho triangular
    d.polygon([base1, (px, py), base2], fill='white', outline='black', width=lw)
    d.ellipse((x0, y0, x1, y1), fill='white', outline='black' if tipo == 'fala' else None, width=lw)
    d.polygon([base1, base2, (cx, cy)], fill='white')
    if tipo == 'sussurro':                                              # contorno tracejado (convenção de cochicho)
        pe = pontos_elipse(cx, cy, a, b, 120)
        for k in range(0, 120, 2):
            p1, p2 = pe[k], pe[(k + 1) % 120]
            ang_k = math.atan2(p1[1] - cy, p1[0] - cx)
            if abs((ang_k - ang + math.pi) % (2 * math.pi) - math.pi) < bw * .9: continue      # abre onde sai o rabicho
            d.line([p1, p2], fill='black', width=lw)
        for q0 in (base1, base2):
            for k in range(0, 10, 2):
                u0, u1 = k / 10, (k + 1) / 10
                d.line([(q0[0] + (px - q0[0]) * u0, q0[1] + (py - q0[1]) * u0), (q0[0] + (px - q0[0]) * u1, q0[1] + (py - q0[1]) * u1)], fill='black', width=lw)
    return (cx - a * .7, cy - b * .62, cx + a * .7, cy + b * .62)

_FIT = {}
def quebra_e_fonte(f, caixa, s, chave):
    """maior fonte (até a base) com quebra de linhas que cabe na caixa; as linhas juntas = texto"""
    if chave in _FIT: return _FIT[chave]
    pal = f['texto'].upper().split(); larg, alt = caixa[2] - caixa[0], caixa[3] - caixa[1]
    tam = round(ROT.get('fonte_px', 24) * s * f.get('escala_fonte', 1.0))
    minimo = 20 if tam > 18 else max(6, tam)          # texto pequeno (placa de celular no TikTok): ao menos uma tentativa
    while True:
        fo = fonte_ttf(FONTE_ARQ, tam); tr = max(1, round(tam * TXT_MULT))
        linhas = []; cur = ''
        for p in pal:
            t = (cur + ' ' + p).strip()
            if fo.getlength(t) + 2 * tr <= larg or not cur: cur = t
            else: linhas.append(cur); cur = p
        linhas.append(cur)
        if max(fo.getlength(l) + 2 * tr for l in linhas) <= larg and len(linhas) * tam * 1.06 <= alt * 1.05: break
        if tam <= minimo: break
        tam -= 2
    _FIT[chave] = (fo, tr, linhas); return _FIT[chave]

MED = None
def card_img(pid, visiveis):
    """visiveis: [(n_fala, letras)] já resolvido (um texto por balão)"""
    big, s, orig = base_painel(pid); im = big.copy(); d = ImageDraw.Draw(im)
    rot = {f['n']: f for f in ROT['falas']}; novos = ROT.get('baloes_novos', {})
    for n, letras in visiveis:
        f = rot[n]; bid = f['balao']
        if bid in novos:
            tb = desenha_balao_novo(im, novos[bid], s, orig); caixa = tb
        else:
            t = MED[bid]['texto']; caixa = ((t[0] - orig[0]) * s, (t[1] - orig[1]) * s, (t[2] - orig[0]) * s, (t[3] - orig[1]) * s)
        chave = (pid, n)
        if f.get('partes'):                                  # fala longa: na tela aparece em partes, uma de cada vez (o áudio é o mesmo)
            ini = [0] + [f['texto'].index(c) + len(c) for c in f['partes']]
            k = max(i for i, o in enumerate(ini) if letras > o or i == 0)
            p0 = ini[k]; p1 = ini[k + 1] if k + 1 < len(ini) else len(f['texto'])
            sub = f['texto'][p0:p1]; tira = len(sub) - len(sub.lstrip())
            f = dict(f, texto=sub.strip()); letras = max(0, letras - p0 - tira); chave = (pid, n, k)
        fo, tr, linhas = quebra_e_fonte(f, caixa, s, chave)
        lh = fo.size * 1.06; y = (caixa[1] + caixa[3]) / 2 - lh * len(linhas) / 2; resta = letras
        for l in linhas:
            if resta > 0:
                x = (caixa[0] + caixa[2]) / 2 - fo.getlength(l) / 2
                bb = ROT.get('baloes', {}).get(bid, {}); fc = bb.get('cor', TXT_COR)
                d.text((x, y), l[:resta], font=fo, fill=fc, stroke_width=tr, stroke_fill=bb.get('contorno', TXT_CONT or fc))
            resta -= len(l) + 1; y += lh
    termin = {n for n, letras in visiveis if letras >= len(rot[n]['texto'])}
    ja = max([n for n, _ in visiveis] + [0])
    for pw in ROT.get('palavras', []):
        if pw['painel'] != pid: continue
        ap = pw.get('apos_fala')
        if ap and not (ap in termin or ja > ap): continue
        fo = fonte_ttf(str(Path(__file__).parent / pw.get('fonte', 'fontes/Bangers-Regular.ttf')), max(10, round(pw['tam'] * s)))
        pad = round(pw['tam'] * s * .6)   # 25/11: folga igual em cima e embaixo; o acento (Á, É, Ú) saía cortado no topo. A posição do texto não muda
        cam = Image.new('RGBA', (int(fo.getlength(pw['texto']) + 40), int(pw['tam'] * s * 1.5) + 2 * pad), (0, 0, 0, 0))
        ImageDraw.Draw(cam).text((20, 4 + pad), pw['texto'], font=fo, fill=pw.get('cor', 'black'), stroke_width=max(1, round(pw['tam'] * s * .06)), stroke_fill=pw.get('contorno', 'white'))
        if pw.get('angulo'): cam = cam.rotate(pw['angulo'], resample=Image.Resampling.BICUBIC, expand=True)
        cx, cy = (pw['xy'][0] - orig[0]) * s, (pw['xy'][1] - orig[1]) * s
        im.paste(cam, (int(cx - cam.width / 2), int(cy - cam.height / 2)), cam)
    return im

def com_sombra(card, s=1.0, alfa=1.0):
    if abs(s - 1) > 1e-3: card = card.resize((max(1, round(card.width * s)), max(1, round(card.height * s))), Image.Resampling.BICUBIC)
    reg = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    sh = Image.new('RGBA', (card.width + 140, card.height + 140), (0, 0, 0, 0)); ImageDraw.Draw(sh).rectangle((70, 90, 70 + card.width, 90 + card.height), fill=(0, 0, 0, 130))
    reg.alpha_composite(sh.filter(ImageFilter.GaussianBlur(28)), ((W - card.width) // 2 - 70, CENTRO_Y - card.height // 2 - 70))
    reg.alpha_composite(card.convert('RGBA'), ((W - card.width) // 2, CENTRO_Y - card.height // 2))
    if alfa < 1: reg.putalpha(reg.split()[3].point(lambda v: int(v * alfa)))
    return reg

def montar_cards():
    global MED
    MED = json.loads((R / 'baloes_medidos.json').read_text(encoding='utf-8'))
    tl = json.loads((R / 'timeline.json').read_text(encoding='utf-8')); N = round(tl['duracao'] * FPS); falas = tl['falas']
    rot = {f['n']: f for f in ROT['falas']}
    shutil.rmtree(TMP / 'cards', ignore_errors=True); (TMP / 'cards').mkdir(parents=True, exist_ok=True)
    def troca(f): return f['seg_ini'] - .04
    def estado(t):
        atual = falas[0]
        for f in falas:
            if t >= troca(f): atual = f
        prox = next((f for f in falas if t < troca(f)), None)
        if prox and rot[prox['n']].get('silencio_painel') and (t >= prox['gap'][0] + rot[prox['n']].get('silencio_espera', .10) or prox is falas[0]):
            sp = rot[prox['n']]['silencio_painel']
            if isinstance(sp, list):                              # vários quadros mudos em sequência, divididos por igual
                g0 = 0.0 if prox is falas[0] else prox['gap'][0] + rot[prox['n']].get('silencio_espera', .10); g1 = troca(prox)
                k = min(len(sp) - 1, max(0, int((t - g0) / max(1e-3, g1 - g0) * len(sp))))
                return (sp[k], ())
            return (sp, ())
        if t < troca(atual): return (atual['painel'], ())
        pid = atual['painel']; por_balao = {}
        for f in falas:
            if f['painel'] == pid and f['n'] <= atual['n'] and t >= troca(f) and not rot[f['n']].get('sem_texto'):
                por_balao[f['balao']] = (f['n'], sum(1 for c in f['chars'] if t >= c))    # o mais recente vence
        return (pid, tuple(sorted(por_balao.values())))
    cache, seq = {}, []; ent = round(.28 * FPS)
    for fr in range(N):
        k = estado(fr / FPS); pop = fr < ent; chave = (k, fr) if pop else k
        if chave not in cache:
            img = card_img(k[0], k[1])
            if pop:
                u = (fr + 1) / ent; c1 = 1.5; sc = .62 + .38 * (1 + (c1 + 1) * (u - 1) ** 3 + c1 * (u - 1) ** 2)
                reg = com_sombra(img, sc, min(1, (fr + 1) / 7))
            else: reg = com_sombra(img)
            p = TMP / 'cards' / f'e{len(cache):04d}.png'; reg.save(p, compress_level=2); cache[chave] = p
        if seq and seq[-1][0] == cache[chave]: seq[-1] = (cache[chave], seq[-1][1] + 1)
        else: seq.append((cache[chave], 1))
    linhas = ['ffconcat version 1.0']
    # card parado muito tempo (pausa longa) faz o ffmpeg acumular quadros 4K do fundo e estourar a memória:
    # divide em pedaços de no máximo 30 quadros (0,5 s), mesma imagem
    for img, n in seq:
        while n > 0:
            k = min(n, 30); linhas += [f"file '{img.as_posix()}'", f'duration {k / FPS:.6f}']; n -= k
    linhas.append(f"file '{seq[-1][0].as_posix()}'"); (TMP / 'cards.ffconcat').write_text('\n'.join(linhas) + '\n', encoding='utf-8')
    tams = {pid: tuple(round(v) for v in (base_painel(pid)[0].size)) for pid in ROT['paineis']}
    print(f'cards ok: {N} quadros de video, {len(cache)} imagens; tamanhos dos cards: {tams}')

def montar_video():
    tl = json.loads((R / 'timeline.json').read_text(encoding='utf-8')); D = tl['duracao']; N = round(D * FPS); g = ROT['gameplay']
    fc = (f"[0:v]crop=1215:2160:(iw-1215)/2:0,scale={W}:{H}:flags=lanczos,gblur=sigma={BLUR},eq=brightness=-0.03:saturation=1.08,fps={FPS},setpts=PTS-STARTPTS[bg];"
          f"[1:v]fps={FPS},format=rgba,setpts=PTS-STARTPTS[cd];[bg][cd]overlay=0:0:eof_action=repeat,trim=end_frame={N},format=yuv420p[v]")
    cmd = ['ffmpeg', '-hide_banner', '-y', '-ss', str(g['inicio']), '-t', f'{D + 1:.3f}', '-i', str(R / g['arquivo']),
           '-f', 'concat', '-safe', '0', '-i', str(TMP / 'cards.ffconcat'), '-i', str(R / 'audio/mix_final.wav'),
           '-filter_complex', fc, '-map', '[v]', '-map', '2:a', '-c:v', 'libx264', '-preset', 'slow', '-crf', '16', '-profile:v', 'high', '-level', '5.2',
           '-pix_fmt', 'yuv420p', '-g', '120', '-r', str(FPS), '-c:a', 'aac', '-b:a', '320k', '-ar', '48000', '-t', f'{D:.4f}', '-movflags', '+faststart', str(OUT)]
    with open(R / 'evidence' / 'render.log', 'w', encoding='utf-8') as log:
        if subprocess.run(cmd, stdout=log, stderr=subprocess.STDOUT).returncode: raise SystemExit('render falhou, ver evidence/render.log')
    print('video ok:', OUT)

if __name__ == '__main__':
    TMP.mkdir(parents=True, exist_ok=True)
    if ETAPA in ('limpar', 'tudo'): limpar()
    if ETAPA in ('audio', 'tudo'): montar_audio()
    if ETAPA in ('cards', 'tudo'): montar_cards()
    if ETAPA in ('video', 'tudo'): montar_video()
