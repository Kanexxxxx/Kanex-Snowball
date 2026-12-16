"""Vídeo de meme v3 — Evolução de Direção Visual, Balões Animados e Sincronia Word-by-Word.
Preserva 100% do montar_meme_v2.py intacto (script separado para novos lotes M25-13+).

Melhorias visuais e técnicas reais sobre o v2:
- Fronteiras EXATAS quando usado com vozes_isoladas.py (zero deslocamento de corte entre falas);
- Revelação de texto PALAVRA A PALAVRA sincronizada ao áudio (sem cortar palavras ao meio!),
  com layout definitivo pré-calculado por getbbox real (centralização óptica + acentos PT-BR intactos);
- Animação real das bordas dos balões (contorno original percorrido progressivamente 0%->100%
  a partir do falante + micro-halo limpo de destaque no balão ativo + balões novos com pop elástico);
- Transições dinâmicas entre painéis (micro-slide + elastic settle + fade rápido em 6-8 frames),
  micro-zoom sutil em quadros de virada/punchline e micro-shake de impacto em gritos/choques;
- Card editorial com cantos arredondados sutis, borda limpa e sombra profunda sobre parkour 4K;
- Evidências automáticas: evidence/previa_390px.jpg (simulação real celular 390 px) e
  evidence/animacao_baloes.jpg (frames de entrada/desenho do contorno).

Uso: python montar_meme_v3.py <pasta> <tomada> [limpar|audio|cards|video|tudo]
"""
import difflib
import json
import math
import re
import shutil
import subprocess
import sys
import unicodedata
import wave
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
import sys as _sys; from pathlib import Path as _Path
_sys.path.insert(0, str(_Path(__file__).resolve().parent))
from _fontes import fonte_ttf  # carrega a fonte com alternativa fora do Windows

R = Path(sys.argv[1]).resolve()
TOMADA = R / 'audio' / sys.argv[2]
ETAPA = sys.argv[3] if len(sys.argv) > 3 else 'tudo'
ROT = json.loads((R / 'roteiro.json').read_text(encoding='utf-8'))
TMP = R / 'cache_render'
FPS, W, H, SR = 60, 2160, 3840, 48000
OUT = R / 'saida' / ROT['saida']
LEAD, GAP = 0.20, 0.08
CARD_WMAX, CARD_HMAX, CENTRO_Y = 2010, 2350, 1860
BLUR = ROT.get('desfoque_4k', 4)
FONTE_ARQ = str((Path(__file__).parent / ROT['fonte']) if ROT.get('fonte') else r'C:\Windows\Fonts\Inkfree.ttf')
UP = ROT.get('ampliar', 2)
TXT_COR = ROT.get('texto_cor', '#111111')
TXT_CONT = ROT.get('texto_contorno', None)
TXT_MULT = ROT.get('contorno_mult', 0.035)
TOL_BALAO = ROT.get('tol_balao', 28)
MAX_BALAO = ROT.get('max_balao_px', 1200000)
MAX_LETRA = ROT.get('max_letra_px', 25000)
COR_DESTAQUE_DEFAULT = ROT.get('cor_destaque', '#111111')
RAIO_CARD = ROT.get('raio_card', 28)


def norm(t):
    return ''.join(c for c in unicodedata.normalize('NFD', t.lower()) if c.isalnum())


def parse_rgb(c, default=(20, 20, 20)):
    if isinstance(c, (list, tuple)) and len(c) >= 3:
        return tuple(int(v) for v in c[:3])
    if isinstance(c, str) and c.startswith('#') and len(c) == 7:
        return (int(c[1:3], 16), int(c[3:5], 16), int(c[5:7], 16))
    return default


# ================================================================== limpeza + extração de contornos dos balões
def maior_retangulo(mask):
    h = [0] * mask.shape[1]
    best = (0, 0, 0, 0)
    area = 0
    for y, row in enumerate(mask):
        h = [a + 1 if v else 0 for a, v in zip(h, row)]
        st = []
        for x, hh in enumerate(h + [0]):
            ini = x
            while st and st[-1][1] > hh:
                l, ph = st.pop()
                ar = (x - l) * ph
                if ar > area:
                    area = ar
                    best = (l, y - ph + 1, x, y + 1)
                ini = l
            if not st or st[-1][1] < hh:
                st.append((ini, hh))
    return best


def apagar_letras_soltas(arr, area, cor, folga=4):
    H_, W_ = arr.shape[:2]
    x0, y0, x1, y1 = max(0, area[0] - folga), max(0, area[1] - folga), min(W_, area[2] + folga), min(H_, area[3] + folga)
    crop = arr[y0:y1, x0:x1]
    esc = np.abs(crop.astype(int) - cor).max(axis=2) >= 110
    h, w = esc.shape
    vis = np.zeros_like(esc)
    apagar = np.zeros_like(esc)
    for sy, sx in zip(*np.nonzero(esc)):
        if vis[sy, sx]:
            continue
        pilha = [(sy, sx)]
        vis[sy, sx] = True
        pts = []
        borda = False
        while pilha:
            yy, xx = pilha.pop()
            pts.append((yy, xx))
            if yy in (0, h - 1) or xx in (0, w - 1):
                borda = True
            for dy in (-1, 0, 1):
                for dx in (-1, 0, 1):
                    ny, nx = yy + dy, xx + dx
                    if 0 <= ny < h and 0 <= nx < w and esc[ny, nx] and not vis[ny, nx]:
                        vis[ny, nx] = True
                        pilha.append((ny, nx))
        if not borda and len(pts) < MAX_LETRA:
            for yy, xx in pts:
                apagar[yy, xx] = True
    if apagar.any():
        a2 = apagar.copy()
        for _ in range(2):
            b_ = a2.copy()
            b_[1:] |= a2[:-1]
            b_[:-1] |= a2[1:]
            b_[:, 1:] |= a2[:, :-1]
            b_[:, :-1] |= a2[:, 1:]
            a2 = b_
        claro = np.abs(crop.astype(int) - cor).max(axis=2) < 110
        alvo = a2 & (apagar | claro)
        crop[alvo] = cor
        arr[y0:y1, x0:x1] = crop


def extrair_contorno_ordenado(cheio_mask, ox, oy, passo_max=90):
    """Extrai o polígono externo ordenado da máscara real do balão (em coordenadas da tirinha original),
    para desenhar o contorno real do balão progressivamente (0% -> 100%) na animação de entrada."""
    m = cv2.dilate(cheio_mask.astype('uint8') * 255, np.ones((3, 3), np.uint8))
    cnts, _ = cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    if not cnts:
        return []
    cnt = max(cnts, key=cv2.contourArea).reshape(-1, 2)
    if len(cnt) < 8:
        return []
    # Reamostrar uniformemente em ~passo_max pontos preservando forma fiel + cauda!
    idx = np.linspace(0, len(cnt) - 1, min(len(cnt), passo_max), dtype=int)
    pts = cnt[idx]
    # Começar pelo ponto mais baixo (próximo à cauda/falante)
    start_i = int(np.argmax(pts[:, 1]))
    pts = np.roll(pts, -start_i, axis=0)
    return [[int(ox + p[0]), int(oy + p[1])] for p in pts]


def contorno_elipse_caixa(caixa, n=64):
    x0, y0, x1, y1 = caixa
    cx, cy, a, b = (x0 + x1) / 2, (y0 + y1) / 2, (x1 - x0) / 2, (y1 - y0) / 2
    pts = []
    for k in range(n):
        t = math.pi / 2 + 2 * math.pi * k / n
        pts.append([round(cx + a * math.cos(t), 1), round(cy + b * math.sin(t), 1)])
    return pts


def limpar():
    orig = Image.open(R / ROT['tirinha']).convert('RGB')
    arr = np.asarray(orig).copy()
    info = {}
    contornos = {}
    itens = list(ROT.get('baloes', {}).items()) + [
        (f'fixo{i}', {'area': t['area']}) for i, t in enumerate(ROT.get('textos_fixos', [])) if not t.get('sem_limpar')
    ]

    def inpaint(r):
        x0, y0, x1, y1 = r[:4]
        M_ = 24
        X0, Y0, X1, Y1 = max(0, x0 - M_), max(0, y0 - M_), min(arr.shape[1], x1 + M_), min(arr.shape[0], y1 + M_)
        sub = arr[y0:y1, x0:x1]
        borda = np.concatenate([sub[0], sub[-1], sub[:, 0], sub[:, -1]]).astype(int)
        fundo = np.median(borda, axis=0)
        m = (np.abs(sub.astype(int) - fundo).max(axis=2) > ROT.get('tol_inpaint', 45)).astype('uint8') * 255
        if len(r) > 4 and r[4] == 'todo':
            m[:] = 255
        m = cv2.dilate(m, np.ones((9, 9), np.uint8))
        mg = np.zeros((Y1 - Y0, X1 - X0), 'uint8')
        mg[y0 - Y0:y1 - Y0, x0 - X0:x1 - X0] = m
        arr[Y0:Y1, X0:X1] = cv2.inpaint(np.ascontiguousarray(arr[Y0:Y1, X0:X1]), mg, 9, cv2.INPAINT_TELEA)

    for r in ROT.get('inpaint', []):
        inpaint(r)
    for e in ROT.get('preencher', []):
        if e.get('ret'):
            x0, y0, x1, y1 = e['ret']
            arr[y0:y1, x0:x1] = e.get('cor', [255, 255, 255])
            continue
        if e.get('semente'):
            sx, sy = e['semente']
            claro = (arr.min(axis=2) > e.get('min_claro', 200)).astype('uint8')
            lx0, ly0, lx1, ly1 = e['limite']
            lm = np.zeros_like(claro)
            lm[ly0:ly1, lx0:lx1] = 1
            claro &= lm
            _, lab = cv2.connectedComponents(claro, connectivity=4)
            comp = lab == lab[sy, sx]
            ys, xs = np.where(comp)
            l, t, r_, btm = xs.min(), ys.min(), xs.max() + 1, ys.max() + 1
            reg = comp[t:btm, l:r_]
            _, fora = cv2.connectedComponents(np.pad(~reg, 1, constant_values=True).astype('uint8'), connectivity=4)
            cheio = reg | (fora[1:-1, 1:-1] != fora[0, 0])
            sub = arr[t:btm, l:r_]
            sub[cheio] = e.get('cor', [245, 246, 248])
            arr[t:btm, l:r_] = sub
            continue
        x0, y0, x1, y1 = e['elipse']
        m = Image.new('L', (arr.shape[1], arr.shape[0]), 0)
        ImageDraw.Draw(m).ellipse((x0, y0, x1, y1), fill=255)
        m = np.asarray(m) > 0
        arr[m] = e.get('cor', [255, 255, 255])

    for bid, b in itens:
        if b.get('livre'):
            if not b.get('sem_inpaint'):
                inpaint(b['area'])
            info[bid] = {'texto': list(b.get('caixa', b['area']))}
            if b.get('animar_borda') and b.get('caixa'):
                contornos[bid] = contorno_elipse_caixa(b['caixa'])
            continue
        x0, y0, x1, y1 = b['area']
        cx, cy = (x0 + x1) // 2, (y0 + y1) // 2
        if ROT.get('modo_balao') == 'contorno':
            pg = next(pp['caixa'] for pp in ROT['paineis'].values() if pp['caixa'][1] <= cy < pp['caixa'][3])
            sub = arr[pg[1]:pg[3], pg[0]:pg[2]]
            lumg = sub.astype(int).mean(axis=2)
            ref = np.median(arr[y0:y1, x0:x1].astype(int).mean(axis=2))
            livre = lumg > ref * ROT.get('fator_contorno', 0.5)
            if b.get('limite'):
                lx0, ly0, lx1, ly1 = b['limite']
                mlim = np.zeros_like(livre)
                mlim[max(0, ly0 - pg[1]):ly1 - pg[1], max(0, lx0 - pg[0]):lx1 - pg[0]] = True
                livre &= mlim
            lim = min(MAX_BALAO, ROT.get('fator_area_balao', 4) * (x1 - x0) * (y1 - y0))
            ok = False
            sementes = [(cx, cy)] + [
                (x0 + (x1 - x0) * a // 6, y0 + (y1 - y0) * b_ // 6) for a in range(1, 6) for b_ in range(1, 6)
            ]
            for K in (0, 15, 25, 35):
                if K:
                    ker = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (K, K))
                    parede = cv2.dilate((~livre).astype('uint8'), ker)
                else:
                    parede = (~livre).astype('uint8')
                _, lab = cv2.connectedComponents((1 - parede).astype('uint8'), connectivity=4)
                for sx, sy in sementes:
                    k = lab[sy - pg[1], sx - pg[0]]
                    if not k:
                        continue
                    comp = lab == k
                    n_ = int(comp.sum())
                    if 800 < n_ < lim:
                        if b.get('uniao'):
                            ks = {lab[yy - pg[1], xx - pg[0]] for xx, yy in sementes} - {0}
                            comp = np.isin(lab, [kk for kk in ks if (lab == kk).sum() < lim])
                        if K:
                            comp = cv2.dilate(comp.astype('uint8'), ker).astype(bool) & livre
                        ok = True
                    break
                if ok:
                    break
            if ok and b.get('convexo', True):
                pts = cv2.findNonZero(comp.astype('uint8'))
                hull = cv2.convexHull(pts)
                casco = np.zeros(comp.shape, 'uint8')
                cv2.fillPoly(casco, [hull], 1)
                casco = cv2.erode(casco, np.ones((5, 5), np.uint8)).astype(bool)
                comp = comp | casco
            if ok:
                ys, xs = np.where(comp)
                l, t, r_, btm = int(xs.min()), int(ys.min()), int(xs.max()) + 1, int(ys.max()) + 1
                reg = comp[t:btm, l:r_]
                _, fora = cv2.connectedComponents(np.pad(~reg, 1, constant_values=True).astype('uint8'), connectivity=4)
                cheio = reg | (fora[1:-1, 1:-1] != fora[0, 0])
                px = sub[t:btm, l:r_][reg].astype(int)
                lum = px.mean(1)
                sel = (lum <= np.percentile(lum, 70)) & (lum >= np.percentile(lum, 10))
                cor = np.median(px[sel] if sel.any() else px, axis=0).astype(int)
                bloco = sub[t:btm, l:r_]
                bloco[cheio] = cor
                sub[t:btm, l:r_] = bloco
                arr[pg[1]:pg[3], pg[0]:pg[2]] = sub
                ox, oy = pg[0] + l, pg[1] + t
                contornos[bid] = extrair_contorno_ordenado(cheio, ox, oy)
                ex, ey = int((x1 - x0) * 0.12) + 6, int((y1 - y0) * 0.25) + 6
                perto = np.zeros_like(cheio)
                py0, py1 = max(0, y0 - ey - oy), min(cheio.shape[0], y1 + ey - oy)
                px0, px1 = max(0, x0 - ex - ox), min(cheio.shape[1], x1 + ex - ox)
                perto[py0:py1, px0:px1] = cheio[py0:py1, px0:px1]
                a0, b0, a1, b1 = maior_retangulo(perto)
                mx = max(5, int((a1 - a0) * 0.07))
                my = max(3, int((b1 - b0) * 0.06))
                caixa_t = [ox + a0 + mx, oy + b0 + my, ox + a1 - mx, oy + b1 - my]
                if (caixa_t[2] - caixa_t[0]) * (caixa_t[3] - caixa_t[1]) < 0.45 * (x1 - x0) * (y1 - y0):
                    ix, iy = (x1 - x0) * 0.04, (y1 - y0) * 0.04
                    caixa_t = [int(x0 + ix), int(y0 + iy), int(x1 - ix), int(y1 - iy)]
                info[bid] = {'interior': [ox, oy, ox + r_ - l, oy + btm - t], 'texto': caixa_t, 'cor': cor.tolist()}
                continue

        # Modo por cor (padrão)
        px = arr[y0:y1, x0:x1].reshape(-1, 3).astype(int)
        lum = px.mean(1)
        cor = np.median(px[lum >= np.percentile(lum, 55)], axis=0).astype(int)
        branco = (np.abs(arr.astype(int) - cor).max(axis=2) < TOL_BALAO)
        if b.get('limite'):
            lx0, ly0, lx1, ly1 = b['limite']
            mlim = np.zeros_like(branco)
            mlim[ly0:ly1, lx0:lx1] = True
            branco &= mlim
        cand = np.argwhere(branco[y0:y1, x0:x1])
        ok = False
        if len(cand):
            d = (cand[:, 0] + y0 - cy) ** 2 + (cand[:, 1] + x0 - cx) ** 2
            for k in np.argsort(d)[::max(1, len(d) // 25)][:25]:
                sy, sx = cand[k][0] + y0, cand[k][1] + x0
                m = Image.fromarray((branco * 255).astype('uint8')).copy()
                ImageDraw.floodfill(m, (int(sx), int(sy)), 128, thresh=0)
                comp = np.asarray(m) == 128
                n = int(comp.sum())
                if 800 < n < MAX_BALAO:
                    ok = True
                    break
        if not ok:
            print('  aviso: balão', bid, 'sem interior fechado; apagando área marcada')
            arr[y0:y1, x0:x1] = cor
            info[bid] = {'texto': [x0 + 4, y0 + 2, x1 - 4, y1 - 2]}
            contornos[bid] = contorno_elipse_caixa(b.get('caixa', b['area']))
            continue
        ys, xs = np.where(comp)
        l, t, r_, btm = int(xs.min()), int(ys.min()), int(xs.max()) + 1, int(ys.max()) + 1
        reg = comp[t:btm, l:r_]
        inv = Image.fromarray(np.pad(np.where(reg, 0, 255).astype('uint8'), 1, constant_values=255)).copy()
        ImageDraw.floodfill(inv, (0, 0), 128, thresh=0)
        cheio = reg | (np.asarray(inv)[1:-1, 1:-1] == 255)
        sub = arr[t:btm, l:r_]
        sub[cheio] = cor
        arr[t:btm, l:r_] = sub
        apagar_letras_soltas(arr, b['area'], cor)
        contornos[bid] = extrair_contorno_ordenado(cheio, l, t)

        ex, ey = int((x1 - x0) * 0.12) + 6, int((y1 - y0) * 0.25) + 6
        perto = np.zeros_like(cheio)
        py0, py1 = max(0, y0 - ey - t), min(cheio.shape[0], y1 + ey - t)
        px0, px1 = max(0, x0 - ex - l), min(cheio.shape[1], x1 + ex - l)
        perto[py0:py1, px0:px1] = cheio[py0:py1, px0:px1]
        a0, b0, a1, b1 = maior_retangulo(perto)
        mx = max(5, int((a1 - a0) * 0.06))
        my = max(3, int((b1 - b0) * 0.08))
        caixa_t = [l + a0 + mx, t + b0 + my, l + a1 - mx, t + b1 - my]
        if (caixa_t[2] - caixa_t[0]) * (caixa_t[3] - caixa_t[1]) < 0.45 * (x1 - x0) * (y1 - y0):
            ix, iy = (x1 - x0) * 0.07, (y1 - y0) * 0.07
            caixa_t = [int(x0 + ix), int(y0 + iy), int(x1 - ix), int(y1 - iy)]
        info[bid] = {'interior': [l, t, r_, btm], 'texto': caixa_t}

    for bid, b in ROT.get('baloes', {}).items():
        if b.get('caixa') and bid in info:
            info[bid]['texto'] = b['caixa']
        if bid not in contornos and bid in info and not b.get('sem_borda_animada'):
            contornos[bid] = contorno_elipse_caixa(info[bid]['texto'])

    for r in ROT.get('apagar', []):
        x0, y0, x1, y1 = r[:4]
        px = arr[y0:y1, x0:x1].reshape(-1, 3).astype(int)
        lum = px.mean(1)
        cor = np.median(px[lum >= np.percentile(lum, 60)], axis=0).astype(int) if len(r) < 5 else np.array(r[4])
        sub = arr[y0:y1, x0:x1]
        escuro = (np.abs(sub.astype(int) - cor).max(axis=2) >= 40) & (sub.max(axis=2) < 150)
        sub[escuro] = cor
        arr[y0:y1, x0:x1] = sub

    if ROT.get('tracos'):
        im_ = Image.fromarray(arr)
        d_ = ImageDraw.Draw(im_)
        for x0, y0, x1, y1, lw, dx in ROT['tracos']:
            d_.line([(x0 + dx, y0), (x1 + dx, y1)], fill='white', width=lw + 4)
            d_.line([(x0, y0), (x1, y1)], fill='black', width=lw)
        arr = np.asarray(im_).copy()

    TMP.mkdir(parents=True, exist_ok=True)
    limpa = TMP / 'tirinha_limpa.png'
    Image.fromarray(arr).save(limpa)
    up = TMP / 'tirinha_xbr.png'
    if UP == 1:
        shutil.copy(limpa, up)
    else:
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(limpa), '-vf', f'xbr={UP}', str(up)], check=True)
    (R / 'baloes_medidos.json').write_text(json.dumps(info, indent=1), encoding='utf-8')
    (R / 'baloes_contornos.json').write_text(json.dumps(contornos), encoding='utf-8')
    print(f'limpeza v3 ok: {len(info)} balões, {len(contornos)} contornos reais extraídos; xBR={UP}x')


# ================================================================== áudio (fronteiras exatas + palavras STT)
def ler(p):
    return np.frombuffer(
        subprocess.check_output(['ffmpeg', '-v', 'error', '-i', str(p), '-f', 'f32le', '-ac', '1', '-ar', str(SR), '-']),
        dtype=np.float32,
    ).copy()


def grava(p, a, canais=1):
    a = np.clip(a, -1, 1)
    if canais == 2:
        a = np.repeat(a[:, None], 2, axis=1)
    with wave.open(str(p), 'wb') as w:
        w.setnchannels(canais)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((a * 32767).astype(np.int16).tobytes())


def tempos_das_palavras():
    stt = json.loads((TOMADA / 'stt.json').read_text(encoding='utf-8'))
    ouv = [w for w in stt['words'] if w['type'] == 'word']
    rot = []
    for f in ROT['falas']:
        for k, tok in enumerate(f['texto'].split()):
            rot.append((f['n'], k, tok))
    sm = difflib.SequenceMatcher(None, [norm(t) for _, _, t in rot], [norm(w['text']) for w in ouv], autojunk=False)
    mapa = {}
    for blk in sm.get_matching_blocks():
        for i in range(blk.size):
            mapa[blk.a + i] = ouv[blk.b + i]
    res = [
        [n, k, tok, mapa[i]['start'], mapa[i]['end']] if i in mapa else [n, k, tok, None, None]
        for i, (n, k, tok) in enumerate(rot)
    ]
    for i, r in enumerate(res):
        if r[3] is None:
            prev = next((res[j][4] for j in range(i - 1, -1, -1) if res[j][4] is not None), 0.0)
            nxt = next((res[j][3] for j in range(i + 1, len(res)) if res[j][3] is not None), prev + 0.3)
            r[3], r[4] = prev, max(prev + 0.05, min(nxt, prev + 0.3))
    return res, sum(1 for i in range(len(rot)) if i not in mapa)


def montar_audio():
    a = ler(TOMADA / 'dialogo.mp3')
    dt = json.loads((TOMADA / 'dialogo_tempos.json').read_text(encoding='utf-8'))
    seg = dt['voice_segments']
    isolada = dt.get('origem') == 'vozes_isoladas'
    win = int(0.01 * SR)
    env = np.array([np.sqrt((a[i:i + win] ** 2).mean()) for i in range(0, len(a) - win, win)])
    lim = max(env.max() * 10 ** (-40 / 20), 1e-4)
    palavras, faltando = tempos_das_palavras()
    blocos = []
    pos = LEAD
    partes = [np.zeros(int(LEAD * SR), np.float32)]
    gaps = {}
    segs = {}

    for idx, (f, s) in enumerate(zip(ROT['falas'], seg)):
        s0 = s['start_time_seconds']
        s1 = min(s['end_time_seconds'], len(a) / SR)
        if not isolada and s is seg[-1]:
            s1 = len(a) / SR
        voz = np.where(env[int(s0 * 100):int(s1 * 100)] > lim)[0]
        v0 = max(s0, s0 + voz[0] / 100 - 0.03) if len(voz) else s0
        v1 = min(s1, s0 + voz[-1] / 100 + 0.08) if len(voz) else s1
        gap = f.get('pausa_antes', GAP if f['n'] > 1 else 0)
        gaps[f['n']] = (pos, pos + gap)
        partes.append(np.zeros(int(gap * SR), np.float32))
        pos += gap
        k0 = int(v0 * 100)
        mudo = env[k0:int(v1 * 100)] <= lim
        cortes = []
        i = 0
        while i < len(mudo):
            if mudo[i]:
                j = i
                while j < len(mudo) and mudo[j]:
                    j += 1
                if (j - i) / 100 > ROT.get('corte_silencio', 0.36):
                    cortes.append(((k0 + i) / 100 + ROT.get('folga_corte', 0.12), (k0 + j) / 100 - ROT.get('folga_corte', 0.12)))
                i = j
            else:
                i += 1
        t = v0
        ini = pos
        ganho = 10 ** (f.get('ganho_db', 0) / 20)
        # Nivelamento suave de diálogo por fala (evita personagem 10 dB mais baixo que outro no mix!)
        if ROT.get('nivelar_falas', True):
            seg_raw = a[int(v0 * SR):int(v1 * SR)]
            if len(seg_raw) > int(0.08 * SR):
                e_seg = float(np.sqrt(np.mean(seg_raw ** 2)) + 1e-9)
                peak_seg = float(np.max(np.abs(seg_raw)) + 1e-9)
                rms_seg_db = 20.0 * math.log10(e_seg)
                corr_db = max(-6.0, min(18.0, -18.0 - rms_seg_db))
                ganho = min(ganho * (10 ** (corr_db / 20.0)), 0.85 / peak_seg)
        for c0, c1 in cortes + [(v1, v1)]:
            p = a[int(t * SR):int(c0 * SR)].copy() * ganho
            if len(p) > 64:
                fd = min(len(p) // 4, int(0.008 * SR))
                p[:fd] *= np.linspace(0, 1, fd)
                p[-fd:] *= np.linspace(1, 0, fd)
            blocos.append((t, c0, pos))
            partes.append(p)
            pos += len(p) / SR
            t = c1
        segs[f['n']] = (ini, pos)

    cauda = ROT.get('cauda_final', 0.9)
    partes.append(np.zeros(int(cauda * SR), np.float32))
    voz = np.concatenate(partes)
    total = math.ceil(len(voz) / SR * FPS) / FPS
    voz = np.pad(voz, (0, max(0, round(total * SR) - len(voz))))

    def mapeia(t):
        for b0, b1, o in blocos:
            if b0 - 1e-6 <= t <= b1 + 1e-6:
                return o + (t - b0)
        c = [o + (b1 - b0) for b0, b1, o in blocos if b1 < t]
        return c[-1] if c else LEAD

    tl = []
    for f in ROT['falas']:
        si, sf = segs[f['n']]
        ws = [(tok, max(si, min(sf, mapeia(s0))), max(si, min(sf, mapeia(s1)))) for n, k, tok, s0, s1 in palavras if n == f['n']]
        # Garantir monotonicidade suave dos tempos das palavras dentro de [si, sf]
        word_times = []
        last_t = si
        for tok, w0, w1 in ws:
            t0 = max(last_t, min(w0, sf - 0.03))
            t1 = max(t0 + 0.04, min(w1, sf))
            word_times.append([tok, round(t0, 4), round(t1, 4)])
            last_t = t0
        if word_times:
            word_times[0][1] = round(si, 4)
        tl.append(dict(
            n=f['n'], quem=f['quem'], painel=f['painel'], balao=f.get('balao'), texto=f['texto'],
            seg_ini=round(si, 4), seg_fim=round(sf, 4),
            ini=round(word_times[0][1], 4) if word_times else round(si, 4),
            fim=round(word_times[-1][2], 4) if word_times else round(sf, 4),
            words=word_times, gap=[round(gaps[f['n']][0], 4), round(gaps[f['n']][1], 4)],
        ))

    fx = np.zeros_like(voz)
    def poe(nome, t, ganho):
        sp = R / 'audio' / f'sfx_{nome}.mp3'
        if not sp.exists():
            return
        s = ler(sp) * ganho
        i = max(0, int(t * SR))
        j = min(len(fx), i + len(s))
        if j > i:
            fx[i:j] += s[:j - i]

    for f, t in zip(ROT['falas'], tl):
        for e in f.get('sfx', []):
            q = e.get('quando', 'gap')
            if q == 'gap':
                base = t['gap'][0]
            elif q == 'fim':
                base = t['seg_fim']
            else:
                base = t['seg_ini']
            poe(e['nome'], base + e.get('atraso', 0), e.get('ganho', 0.48))

    for e in ROT.get('sfx_final', []):
        base = tl[-1]['seg_fim']
        poe(e['nome'], base + e.get('atraso', 0.15), e.get('ganho', 0.55))

    grava(R / 'audio/mix_bruto.wav', voz + fx)
    med = subprocess.run(
        ['ffmpeg', '-hide_banner', '-i', str(R / 'audio/mix_bruto.wav'),
         '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json', '-f', 'null', '-'],
        capture_output=True, text=True,
    ).stderr
    m = json.loads(med[med.rindex('{'):med.rindex('}') + 1])
    subprocess.run([
        'ffmpeg', '-v', 'error', '-y', '-i', str(R / 'audio/mix_bruto.wav'), '-af',
        f"loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={m['input_i']}:measured_TP={m['input_tp']}:"
        f"measured_LRA={m['input_lra']}:measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true",
        '-ar', str(SR), '-ac', '2', str(R / 'audio/mix_ln.wav'),
    ], check=True)
    e = subprocess.run(
        ['ffmpeg', '-hide_banner', '-i', str(R / 'audio/mix_ln.wav'), '-af', 'ebur128=peak=true', '-f', 'null', '-'],
        capture_output=True, text=True,
    ).stderr
    I = float(re.findall(r'I:\s+(-?[\d.]+) LUFS', e)[-1])
    P = float(re.findall(r'Peak:\s+(-?[\d.]+) dBFS', e)[-1])
    g = min(-14.0 - I, -1.5 - P)
    subprocess.run([
        'ffmpeg', '-v', 'error', '-y', '-i', str(R / 'audio/mix_ln.wav'),
        '-af', f'volume={g:.2f}dB', '-ar', str(SR), '-ac', '2', str(R / 'audio/mix_final.wav'),
    ], check=True)
    letras = sum(len(f['texto']) for f in ROT['falas'])
    tempo = sum(max(0.05, t['fim'] - t['ini']) for t in tl)
    json.dump({'tomada': TOMADA.name, 'origem': dt.get('origem', 'padrao'), 'duracao': total, 'falas': tl},
              open(R / 'timeline.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print(f'audio v3 ok: {total:.2f}s (isolada={isolada}) | sem tempo STT: {faltando} | ritmo {letras/tempo:.1f} letras/s | ganho {g:+.1f} dB')


# ================================================================== direção visual, tipografia e animação de balões
def escala_painel(p):
    x0, y0, x1, y1 = p['caixa']
    return min(CARD_WMAX / (x1 - x0), CARD_HMAX / (y1 - y0 + p.get('extra_topo', 0)))


_FIT = {}
def quebra_e_fonte(f, caixa, s, chave):
    """Mede por getbbox REAL (incluindo acentos Á É Í Ó Ú Ã Õ Ç e descendentes) e encontra a maior
    fonte confortável que cabe na área útil do balão com folga óptica."""
    if chave in _FIT:
        return _FIT[chave]
    pal = f['texto'].upper().split()
    larg, alt = caixa[2] - caixa[0], caixa[3] - caixa[1]
    tam = round(ROT.get('fonte_px', 30) * s * f.get('escala_fonte', 1.0))
    minimo = 22 if tam > 22 else max(10, tam)
    fonte_path = str(Path(__file__).parent / f['fonte']) if f.get('fonte') else FONTE_ARQ
    while True:
        fo = fonte_ttf(fonte_path, tam)
        tr = max(1, round(tam * TXT_MULT))
        linhas = []
        cur = ''
        for p in pal:
            t = (cur + ' ' + p).strip()
            bb = fo.getbbox(t, stroke_width=tr)
            w_t = bb[2] - bb[0]
            if w_t <= larg * 0.96 or not cur:
                cur = t
            else:
                linhas.append(cur)
                cur = p
        linhas.append(cur)
        if f.get('quebra'):   # quebra fixa: quantas palavras em cada linha
            assert sum(f['quebra']) == len(pal), f"fala {f['n']}: quebra não soma {len(pal)} palavras"
            linhas = [' '.join(pal[sum(f['quebra'][:i]):sum(f['quebra'][:i + 1])]) for i in range(len(f['quebra']))]
        # Medir altura real com acentos de referência
        ref_bb = fo.getbbox('ÁÉÓÃÇgpqy', stroke_width=tr)
        line_h = max(tam * 1.12, (ref_bb[3] - ref_bb[1]) * 1.12)
        max_w = max((fo.getbbox(l, stroke_width=tr)[2] - fo.getbbox(l, stroke_width=tr)[0]) for l in linhas)
        tot_h = line_h * len(linhas)
        if max_w <= larg * 0.96 and tot_h <= alt * 0.96:
            break
        if tam <= minimo:
            break
        tam -= 2
    _FIT[chave] = (fo, tr, linhas, line_h)
    return _FIT[chave]


def desenhar_balao_criado(im_rgba, c, orig, s, prog=1.0):
    """Balão que não existe na arte original (regra do dono, 02/12/2026: sem balão, a gente cria).
    c = {tipo: 'fala'|'pensamento'|'grito', corpo: [x0,y0,x1,y1], cauda: {base: [x,y], largura: n, ponta: [x,y], curva: n},
         cor, contorno, traco, raio, fixo}; medidas em pixels da tirinha. Corpo e rabicho viram uma forma só,
    com contorno contínuo. fixo=true fica sempre no quadro; sem isso, o balão entra junto com a fala."""
    x0, y0, x1, y1 = c['corpo']
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    e = 1.0 - (1.0 - min(1.0, prog)) ** 3
    z = 0.80 + 0.20 * e
    ss = 2
    k = s * ss
    folga = 12
    caudas = c.get('cauda') or []
    caudas = caudas if isinstance(caudas, list) else [caudas]
    pts_ext = [(x0, y0), (x1, y1)] + [tuple(q['ponta']) for q in caudas]
    ox, oy = min(p[0] for p in pts_ext) - folga, min(p[1] for p in pts_ext) - folga
    lx, ly = max(p[0] for p in pts_ext) + folga, max(p[1] for p in pts_ext) + folga
    m = Image.new('L', (round((lx - ox) * k), round((ly - oy) * k)), 0)
    d = ImageDraw.Draw(m)
    P = lambda x, y: ((cx + (x - cx) * z - ox) * k, (cy + (y - cy) * z - oy) * k)
    if c.get('tipo') == 'pensamento':
        w_, h_ = x1 - x0, y1 - y0
        r = c.get('raio', min(w_, h_) * 0.20)
        d.rounded_rectangle(P(x0 + r * .55, y0 + r * .55) + P(x1 - r * .55, y1 - r * .55), radius=r * k * z, fill=255)
        nx, ny = max(3, round(w_ / (r * 1.55))), max(2, round(h_ / (r * 1.55)))
        bolhas = [(x0 + r + (w_ - 2 * r) * i / nx, y) for i in range(nx + 1) for y in (y0 + r, y1 - r)]
        bolhas += [(x, y0 + r + (h_ - 2 * r) * i / ny) for i in range(1, ny) for x in (x0 + r, x1 - r)]
        for bx, by in bolhas:
            d.ellipse(P(bx - r, by - r) + P(bx + r, by + r), fill=255)
        for q in caudas:
            (bx, by), (tx, ty) = q['base'], q['ponta']
            for u, rr in ((0.30, 5.2), (0.66, 3.8), (1.0, 2.6)):
                x, y = bx + (tx - bx) * u, by + (ty - by) * u
                d.ellipse(P(x - rr, y - rr) + P(x + rr, y + rr), fill=255)
    else:
        if c.get('tipo') == 'grito':      # balão pontudo de golpe/grito: pontas alternadas sobre um retângulo arredondado
            amp = c.get('raio', 15)
            n_ = max(9, round((x1 - x0 + y1 - y0) / (amp * 2.1)))
            pts = []
            for i in range(2 * n_):
                th = math.pi * (i + 0.5) / n_
                co, se = math.cos(th), math.sin(th)
                q_ = amp * (0 if i % 2 == 0 else 1) + amp * 0.35 * (i % 4 == 0)
                rr = (abs(co) ** 4 + abs(se) ** 4) ** -0.25
                pts.append(P(cx + ((x1 - x0) / 2 - q_) * rr * co, cy + ((y1 - y0) / 2 - q_) * rr * se))
            d.polygon(pts, fill=255)
        else:
            d.rounded_rectangle(P(x0, y0) + P(x1, y1), radius=c.get('raio', 15) * k * z, fill=255)
        for q in caudas:
            (bx, by), (tx, ty), L, crv = q['base'], q['ponta'], q.get('largura', 16) / 2, q.get('curva', 0)
            vx, vy = tx - bx, ty - by
            n = math.hypot(vx, vy) or 1
            px, py = -vy / n, vx / n
            lado = []
            for sg in (1, -1):
                a = (bx + px * L * sg, by + py * L * sg)
                m_ = ((a[0] + tx) / 2 + px * crv, (a[1] + ty) / 2 + py * crv)
                lado.append([((1 - u) ** 2 * a[0] + 2 * u * (1 - u) * m_[0] + u * u * tx,
                              (1 - u) ** 2 * a[1] + 2 * u * (1 - u) * m_[1] + u * u * ty) for u in np.linspace(0, 1, 24)])
            d.polygon([P(*p) for p in lado[0] + lado[1][::-1]], fill=255)
    a = (np.asarray(m) > 127).astype('uint8')
    dist = cv2.distanceTransform(np.pad(a, 1), cv2.DIST_L2, 5)[1:-1, 1:-1]
    tr_ = c.get('traco', 2.0) * k
    dentro = np.clip(dist - tr_ + .5, 0, 1)[..., None]
    cor, cont = np.array(parse_rgb(c.get('cor', '#FFFFFF'))), np.array(parse_rgb(c.get('contorno', '#000000')))
    rgba = np.dstack([cont * (1 - dentro) + cor * dentro, a * 255.0 * min(1.0, 0.25 + e)]).round().astype('uint8')
    layer = Image.fromarray(rgba, 'RGBA')
    layer = layer.resize((max(1, layer.width // ss), max(1, layer.height // ss)), Image.Resampling.LANCZOS)
    base = Image.new('RGBA', im_rgba.size, (0, 0, 0, 0))
    base.paste(layer, (round((ox - orig[0]) * s), round((oy - orig[1]) * s)))
    im_rgba.alpha_composite(base)


def checar_falas_com_balao():
    """Trava de 02/12/2026 (87, nota 5): toda fala com voz precisa de texto em balão. Só som sem palavra
    (riso, suspiro) pode usar sem_texto, com o motivo escrito em sem_texto_motivo."""
    ruins = [f"fala {f['n']} ({f['quem']}): {f['texto']}" for f in ROT['falas']
             if (f.get('sem_texto') and not f.get('sem_texto_motivo')) or f.get('balao') not in ROT.get('baloes', {})]
    if ruins:
        raise SystemExit('REPROVADO: fala com voz e sem balão com texto. Crie o balão (campo "criado").\n' + '\n'.join(ruins))


_BASE = {}
def base_painel(pid):
    if pid in _BASE:
        return _BASE[pid]
    p = ROT['paineis'][pid]
    x0, y0, x1, y1 = p['caixa']
    s = escala_painel(p)
    big = Image.open(TMP / 'tirinha_xbr.png').convert('RGB').crop((x0 * UP, y0 * UP, x1 * UP, y1 * UP))
    big = big.resize((round((x1 - x0) * s), round((y1 - y0) * s)), Image.Resampling.LANCZOS)
    for tf in ROT.get('textos_fixos', []):
        a = tf['area']
        if a[2] <= x0 or a[0] >= x1 or a[3] <= y0 or a[1] >= y1:
            continue
        caixa = ((a[0] - x0) * s, (a[1] - y0) * s, (a[2] - x0) * s, (a[3] - y0) * s)
        fo, tr, linhas, lh = quebra_e_fonte({'texto': tf['texto'], 'escala_fonte': tf.get('escala_fonte', 1.15)}, caixa, s, ('fixo', tf['texto'], pid))
        d = ImageDraw.Draw(big)
        y = (caixa[1] + caixa[3]) / 2 - lh * len(linhas) / 2
        for l in linhas:
            bb = fo.getbbox(l, stroke_width=tr)
            x = (caixa[0] + caixa[2]) / 2 - (bb[2] - bb[0]) / 2 - bb[0]
            y_draw = y + (lh - (bb[3] - bb[1])) / 2 - bb[1]
            d.text((x, y_draw), l, font=fo, fill=tf.get('cor', TXT_COR), stroke_width=tr, stroke_fill=tf.get('contorno', TXT_CONT or tf.get('cor', TXT_COR)))
            y += lh
    fixos = {f['balao'] for f in ROT['falas'] if f['painel'] == pid}
    fixos = [b['criado'] for k, b in ROT.get('baloes', {}).items() if k in fixos and b.get('criado', {}).get('fixo')]
    if fixos:
        big = big.convert('RGBA')
        for c in fixos:
            desenhar_balao_criado(big, c, (x0, y0), s)
        big = big.convert('RGB')
    _BASE[pid] = (big, s, (x0, y0))
    return _BASE[pid]


def desenhar_contorno_animado(im_rgba, pts_orig, orig, s, prog, cor_accent=(20, 20, 20), ativo=True, grito=False):
    """Desenha animação real do contorno do balão:
    - prog in (0, 1): traçado progressivo do contorno real (draw-on) a partir da cauda do falante + leve brilho temático;
    - prog >= 1 e ativo: reforço nítido elegante no contorno do balão ativo para destacar quem fala agora."""
    if not pts_orig or len(pts_orig) < 4:
        return
    ox, oy = orig
    pts = [((p[0] - ox) * s, (p[1] - oy) * s) for p in pts_orig]
    pts.append(pts[0])  # fechar ciclo
    lw = max(5, round((3.4 if grito else 2.6) * s))
    overlay = Image.new('RGBA', im_rgba.size, (0, 0, 0, 0))
    dr = ImageDraw.Draw(overlay)

    if prog < 1.0:
        # Quantos segmentos desenhar em prog (com ease-out)
        u = 1.0 - (1.0 - max(0.02, prog)) ** 2
        total_segs = len(pts) - 1
        n_segs = max(2, int(total_segs * u))
        sub = pts[:n_segs + 1]
        # Halo suave sob o traço sendo desenhado
        r, g, b = cor_accent
        dr.line(sub, fill=(r, g, b, 95), width=lw + max(6, round(3.0 * s)), joint='curve')
        # Traço principal nítido sendo desenhado
        dr.line(sub, fill=(15, 15, 15, 245), width=lw, joint='curve')
        # Ponta luminosa na extremidade da caneta
        px, py = sub[-1]
        rad = lw * 0.9
        dr.ellipse((px - rad, py - rad, px + rad, py + rad), fill=(r, g, b, 220))
        im_rgba.alpha_composite(overlay)
    elif ativo:
        # Balão ativo já fechado: halo ultra-sutil e traço nítido reforçado
        r, g, b = cor_accent
        dr.line(pts, fill=(r, g, b, 55), width=lw + max(5, round(2.2 * s)), joint='curve')
        dr.line(pts, fill=(12, 12, 12, 235), width=max(4, round(2.1 * s)), joint='curve')
        im_rgba.alpha_composite(overlay)


def desenhar_texto_palavras(im_rgba, f, caixa, s, pid, n_words, word_pop_u=1.0):
    """Desenha as primeiras `n_words` palavras no layout definitivo (sem pular linha!),
    centralizado geometricamente e opticamente por getbbox real, com micro-pop na última palavra."""
    if n_words <= 0:
        return
    chave = (pid, f['n'])
    fo, tr, linhas, lh = quebra_e_fonte(f, caixa, s, chave)
    bb_cfg = ROT.get('baloes', {}).get(f['balao'], {})
    fc = parse_rgb(f.get('cor', bb_cfg.get('cor', TXT_COR)))
    sc = parse_rgb(f.get('contorno', bb_cfg.get('contorno', TXT_CONT or bb_cfg.get('cor', TXT_COR))))

    # Calcular posições exatas de cada linha e cada palavra no layout final fixo
    tot_h = lh * len(linhas)
    y_top = (caixa[1] + caixa[3]) / 2.0 - tot_h / 2.0

    # Contar palavras acumuladas
    w_idx = 0
    layer = Image.new('RGBA', im_rgba.size, (0, 0, 0, 0))
    dl = ImageDraw.Draw(layer)
    for l_idx, linha in enumerate(linhas):
        bb_l = fo.getbbox(linha, stroke_width=tr)
        l_w = bb_l[2] - bb_l[0]
        x_start = (caixa[0] + caixa[2]) / 2.0 - l_w / 2.0 - bb_l[0]
        bb_h = fo.getbbox('H', stroke_width=tr)      # mesma linha de base em todas as linhas: acento não empurra o texto
        y_draw = y_top + l_idx * lh + (lh - (bb_h[3] - bb_h[1])) / 2.0 - bb_h[1]

        palavras_linha = linha.split(' ')
        x_cur = x_start
        for p_i, pal in enumerate(palavras_linha):
            w_idx += 1
            prefix = ' '.join(palavras_linha[:p_i])
            if p_i == 0:
                x_w = x_start
            else:
                x_w = x_start + fo.getlength(prefix + ' ')
            if w_idx < n_words:
                dl.text((x_w, y_draw), pal, font=fo, fill=fc + (255,), stroke_width=tr, stroke_fill=sc + (255,))
            elif w_idx == n_words:
                # Micro-pop na palavra entrando agora (fade + leve deslocamento vertical de 6px -> 0)
                alpha = int(255 * min(1.0, 0.35 + 0.65 * word_pop_u))
                dy = (1.0 - word_pop_u) * 8.0
                dl.text((x_w, y_draw + dy), pal, font=fo, fill=fc + (alpha,), stroke_width=tr, stroke_fill=sc + (alpha,))
    im_rgba.alpha_composite(layer)


MED = None
CONTORNOS = None

def card_img(pid, falas_estado, ativo_n):
    """falas_estado: [(n_fala, n_words, border_prog, word_pop_u)]"""
    big, s, orig = base_painel(pid)
    im = big.convert('RGBA')
    rot = {f['n']: f for f in ROT['falas']}
    vozes_cfg = ROT.get('vozes', {})

    for n, n_words, b_prog, w_pop in falas_estado:
        f = rot[n]
        bid = f['balao']
        t = MED[bid]['texto']
        caixa = ((t[0] - orig[0]) * s, (t[1] - orig[1]) * s, (t[2] - orig[0]) * s, (t[3] - orig[1]) * s)
        vcfg = vozes_cfg.get(f['quem'], {})
        cor_acc = parse_rgb(vcfg.get('cor_destaque') or vcfg.get('cor') or COR_DESTAQUE_DEFAULT)
        criado = ROT.get('baloes', {}).get(bid, {}).get('criado')
        if criado and not criado.get('fixo'):
            desenhar_balao_criado(im, criado, orig, s, b_prog)
        if not ROT.get('baloes', {}).get(bid, {}).get('sem_borda_animada'):
            desenhar_contorno_animado(
                im, CONTORNOS.get(bid, []), orig, s, b_prog,
                cor_accent=cor_acc, ativo=(n == ativo_n), grito=bool(f.get('impacto') or f.get('grito')),
            )
        desenhar_texto_palavras(im, f, caixa, s, pid, n_words, word_pop_u=w_pop)
    return im


def aplicar_moldura_e_sombra(card_rgba, scale=1.0, alfa=1.0, dx=0, dy=0):
    """Moldura editorial limpa (cantos levemente arredondados + borda preta nítida + sombra profunda)."""
    # Arredondar cantos + borda externa limpa no card em escala 1x
    cw, ch = card_rgba.size
    mask = Image.new('L', (cw, ch), 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, cw - 1, ch - 1), radius=RAIO_CARD, fill=255)
    framed = Image.new('RGBA', (cw, ch), (0, 0, 0, 0))
    framed.paste(card_rgba, (0, 0), mask)
    ImageDraw.Draw(framed).rounded_rectangle((2, 2, cw - 3, ch - 3), radius=RAIO_CARD, outline=(18, 18, 18, 255), width=6)

    if abs(scale - 1.0) > 1e-3:
        nw, nh = max(1, round(cw * scale)), max(1, round(ch * scale))
        framed = framed.resize((nw, nh), Image.Resampling.BICUBIC)
    reg = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    sh = Image.new('RGBA', (framed.width + 140, framed.height + 140), (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle(
        (70, 92, 70 + framed.width, 92 + framed.height), radius=RAIO_CARD, fill=(0, 0, 0, 145)
    )
    px = (W - framed.width) // 2 + round(dx)
    py = CENTRO_Y - framed.height // 2 + round(dy)
    reg.alpha_composite(sh.filter(ImageFilter.GaussianBlur(30)), (px - 70, py - 70))
    reg.alpha_composite(framed, (px, py))
    if alfa < 0.999:
        reg.putalpha(reg.split()[3].point(lambda v: int(v * alfa)))
    return reg


def gerar_previa_390px():
    """Gera evidence/previa_390px.jpg com TODOS os painéis completos reduzidos à largura exata de celular 390 px."""
    global MED, CONTORNOS
    MED = json.loads((R / 'baloes_medidos.json').read_text(encoding='utf-8'))
    CONTORNOS = json.loads((R / 'baloes_contornos.json').read_text(encoding='utf-8'))
    rot = {f['n']: f for f in ROT['falas']}
    por_painel = {}
    for f in ROT['falas']:
        if f.get('sem_texto'):
            continue
        por_painel.setdefault(f['painel'], []).append((f['n'], len(f['texto'].split()), 1.0, 1.0))

    paineis_ordem = list(ROT['paineis'].keys())
    thumbs = []
    for pid in paineis_ordem:
        est = por_painel.get(pid, [])
        ativo = est[-1][0] if est else None
        im = card_img(pid, est, ativo).convert('RGB')
        # Escala exata de celular 390px (card ocupa ~93% -> ~363 px)
        tw = 363
        th = round(im.height * tw / im.width)
        thumbs.append(im.resize((tw, th), Image.Resampling.LANCZOS))

    cols = min(3, len(thumbs))
    rows = (len(thumbs) + cols - 1) // cols
    cell_w = 390
    cell_h = max(t.height for t in thumbs) + 28
    sheet = Image.new('RGB', (cols * cell_w + 16, rows * cell_h + 16), (26, 26, 30))
    for i, th_im in enumerate(thumbs):
        r_, c_ = divmod(i, cols)
        x = 8 + c_ * cell_w + (cell_w - th_im.width) // 2
        y = 8 + r_ * cell_h + (cell_h - th_im.height) // 2
        sheet.paste(th_im, (x, y))
    (R / 'evidence').mkdir(exist_ok=True)
    sheet.save(R / 'evidence' / 'previa_390px.jpg', quality=92)
    print('previa 390px ok:', R / 'evidence' / 'previa_390px.jpg')


def montar_cards():
    global MED, CONTORNOS
    MED = json.loads((R / 'baloes_medidos.json').read_text(encoding='utf-8'))
    CONTORNOS = json.loads((R / 'baloes_contornos.json').read_text(encoding='utf-8'))
    tl = json.loads((R / 'timeline.json').read_text(encoding='utf-8'))
    N = round(tl['duracao'] * FPS)
    falas = tl['falas']
    rot = {f['n']: f for f in ROT['falas']}
    shutil.rmtree(TMP / 'cards', ignore_errors=True)
    (TMP / 'cards').mkdir(parents=True, exist_ok=True)

    BORDER_ANIM_S = 0.22   # ~13 frames de contorno sendo desenhado
    WORD_POP_S = 0.05      # 3 frames de micro-pop na palavra entrando
    PANEL_TRANS_S = 0.12   # ~7 frames de transição suave entre painéis
    SHAKE_S = 0.14         # ~8 frames de impacto em falas com impacto/grito

    def troca(f):
        return f['seg_ini'] - 0.04

    # Mapear primeiro timestamp de cada aparição de painel (para disparar transição de entrada!)
    panel_starts = {}
    prev_pid = None
    for fr in range(N):
        t = fr / FPS
        atual = falas[0]
        for f in falas:
            if t >= troca(f):
                atual = f
        prox = next((f for f in falas if t < troca(f)), None)
        if prox and rot[prox['n']].get('silencio_painel') and (t >= prox['gap'][0] + rot[prox['n']].get('silencio_espera', 0.10) or prox is falas[0]):
            sp = rot[prox['n']]['silencio_painel']
            if isinstance(sp, list):
                g0 = 0.0 if prox is falas[0] else prox['gap'][0] + rot[prox['n']].get('silencio_espera', 0.10)
                g1 = troca(prox)
                k = min(len(sp) - 1, max(0, int((t - g0) / max(1e-3, g1 - g0) * len(sp))))
                pid = sp[k]
            else:
                pid = sp
        elif prox is None and ROT.get('painel_final_mudo') and t >= falas[-1]['seg_fim'] + ROT.get('painel_final_espera', 0.18):
            pid = ROT['painel_final_mudo']
        else:
            pid = atual['painel']
        if pid != prev_pid:
            panel_starts[fr] = (pid, t)
            prev_pid = pid

    # Para cada frame, resolver o estado quantizado (alto reuso em cache -> rápido e leve!)
    cache, seq = {}, []
    active_panel_start_t = 0.0
    last_pid = None
    sample_anim_frames = []

    for fr in range(N):
        t = fr / FPS
        atual = falas[0]
        for f in falas:
            if t >= troca(f):
                atual = f
        prox = next((f for f in falas if t < troca(f)), None)
        silencio = False
        if prox and rot[prox['n']].get('silencio_painel') and (t >= prox['gap'][0] + rot[prox['n']].get('silencio_espera', 0.10) or prox is falas[0]):
            sp = rot[prox['n']]['silencio_painel']
            if isinstance(sp, list):
                g0 = 0.0 if prox is falas[0] else prox['gap'][0] + rot[prox['n']].get('silencio_espera', 0.10)
                g1 = troca(prox)
                k = min(len(sp) - 1, max(0, int((t - g0) / max(1e-3, g1 - g0) * len(sp))))
                pid = sp[k]
            else:
                pid = sp
            silencio = True
        elif prox is None and ROT.get('painel_final_mudo') and t >= falas[-1]['seg_fim'] + ROT.get('painel_final_espera', 0.18):
            pid = ROT['painel_final_mudo']
            silencio = True
        else:
            pid = atual['painel']

        if pid != last_pid:
            active_panel_start_t = t
            last_pid = pid

        # Estado das falas visíveis no painel
        por_balao = {}
        ativo_n = None
        if not silencio and t >= troca(atual):
            ativo_n = atual['n']
            for f in falas:
                if f['painel'] == pid and f['n'] <= atual['n'] and t >= troca(f) and not rot[f['n']].get('sem_texto'):
                    dt_b = t - troca(f)
                    # Quantizar animação de borda em 7 passos (super fluido em 0,22s, baixo uso de disco)
                    if dt_b < BORDER_ANIM_S:
                        b_prog = round(max(0.14, min(0.95, dt_b / BORDER_ANIM_S)) * 7) / 7.0
                    else:
                        b_prog = 1.0
                    # Palavras visíveis + pop da última palavra (quantizado em 3 passos)
                    ws = f['words']
                    n_w = sum(1 for _, w0, _ in ws if t >= w0 - 0.01)
                    if n_w > 0 and n_w <= len(ws):
                        dt_w = t - (ws[n_w - 1][1] - 0.01)
                        w_pop = 1.0 if dt_w >= WORD_POP_S else round(max(0.33, dt_w / WORD_POP_S) * 3) / 3.0
                    else:
                        w_pop = 1.0
                    por_balao[f['balao']] = (f['n'], n_w, b_prog, w_pop)

        falas_tup = tuple(sorted(por_balao.values()))

        # Transição de entrada de painel + impacto/zoom
        dt_p = t - active_panel_start_t
        sc, alfa, dx, dy = 1.0, 1.0, 0.0, 0.0
        if fr < round(0.24 * FPS):
            # Pop inicial de abertura do vídeo
            u = (fr + 1) / round(0.24 * FPS)
            c1 = 1.4
            sc = 0.72 + 0.28 * (1 + (c1 + 1) * (u - 1) ** 3 + c1 * (u - 1) ** 2)
            alfa = min(1.0, (fr + 1) / 6.0)
        elif dt_p < PANEL_TRANS_S:
            # Transição limpa e elegante entre painéis (7 frames)
            u = max(0.0, min(1.0, dt_p / PANEL_TRANS_S))
            ease = 1.0 - (1.0 - u) ** 3
            sc = round(0.945 + 0.055 * ease, 3)
            dy = round((1.0 - ease) * 34.0, 1)
            alfa = round(0.35 + 0.65 * ease, 2)
        elif ROT['paineis'][pid].get('zoom_enfase'):
            # Micro-zoom sutil em painel de punchline/virada (quantizado em 10 passos)
            z_step = min(10, int(dt_p / 0.22))
            sc = round(1.0 + 0.004 * z_step, 3)

        # Impacto / micro-shake em grito ou punchline marcada
        if not silencio and (rot[atual['n']].get('impacto') or rot[atual['n']].get('grito')):
            dt_f = t - atual['seg_ini']
            if 0.0 <= dt_f < SHAKE_S:
                u_s = dt_f / SHAKE_S
                amp = (1.0 - u_s) * 14.0
                ang = fr * 2.3
                dx = round(math.cos(ang) * amp, 1)
                dy = round(math.sin(ang * 1.4) * amp, 1)

        chave = (pid, falas_tup, ativo_n, sc, alfa, dx, dy)
        if chave not in cache:
            img = card_img(pid, falas_tup, ativo_n)
            reg = aplicar_moldura_e_sombra(img, sc, alfa, dx, dy)
            p = TMP / 'cards' / f'e{len(cache):04d}.png'
            reg.save(p, compress_level=2)
            cache[chave] = p
            # Guardar até 12 frames de demonstração de animação de borda/transição
            if len(sample_anim_frames) < 12 and (any(x[2] < 1.0 for x in falas_tup) or dy != 0.0):
                sample_anim_frames.append(img.convert('RGB'))
        if seq and seq[-1][0] == cache[chave]:
            seq[-1] = (cache[chave], seq[-1][1] + 1)
        else:
            seq.append((cache[chave], 1))

    linhas = ['ffconcat version 1.0']
    for img_p, n_fr in seq:
        while n_fr > 0:
            k = min(n_fr, 30)
            linhas += [f"file '{img_p.as_posix()}'", f'duration {k / FPS:.6f}']
            n_fr -= k
    linhas.append(f"file '{seq[-1][0].as_posix()}'")
    (TMP / 'cards.ffconcat').write_text('\n'.join(linhas) + '\n', encoding='utf-8')

    # Salvar folha de demonstração das animações de balão para QA visual!
    if sample_anim_frames:
        tw = 360
        rs = [im.resize((tw, round(im.height * tw / im.width)), Image.Resampling.LANCZOS) for im in sample_anim_frames]
        cols = min(4, len(rs))
        rows = (len(rs) + cols - 1) // cols
        ch = max(r_.height for r_ in rs)
        sh_im = Image.new('RGB', (cols * (tw + 8) + 8, rows * (ch + 8) + 8), (20, 20, 24))
        for i, r_im in enumerate(rs):
            rr, cc = divmod(i, cols)
            sh_im.paste(r_im, (8 + cc * (tw + 8), 8 + rr * (ch + 8)))
        (R / 'evidence').mkdir(exist_ok=True)
        sh_im.save(R / 'evidence' / 'animacao_baloes.jpg', quality=90)

    gerar_previa_390px()
    tams = {pid: tuple(round(v) for v in (base_painel(pid)[0].size)) for pid in ROT['paineis']}
    print(f'cards v3 ok: {N} quadros de vídeo, {len(cache)} imagens únicas; tamanhos: {tams}')


def montar_video():
    tl = json.loads((R / 'timeline.json').read_text(encoding='utf-8'))
    D = tl['duracao']
    N = round(D * FPS)
    g = ROT['gameplay']
    fc = (
        f"[0:v]crop=1215:2160:(iw-1215)/2:0,scale={W}:{H}:flags=lanczos,setsar=1,gblur=sigma={BLUR},"
        f"eq=brightness=-0.04:saturation=1.10,fps={FPS},setpts=PTS-STARTPTS[bg];"
        f"[1:v]fps={FPS},format=rgba,setpts=PTS-STARTPTS[cd];"
        f"[bg][cd]overlay=0:0:eof_action=repeat,trim=end_frame={N},format=yuv420p[v]"
    )
    cmd = [
        'ffmpeg', '-hide_banner', '-y', '-ss', str(g['inicio']), '-t', f'{D + 1:.3f}', '-i', str(R / g['arquivo']),
        '-f', 'concat', '-safe', '0', '-i', str(TMP / 'cards.ffconcat'), '-i', str(R / 'audio/mix_final.wav'),
        '-filter_complex', fc, '-map', '[v]', '-map', '2:a',
        '-c:v', 'libx264', '-preset', 'slow', '-crf', '16', '-profile:v', 'high', '-level', '5.2',
        '-pix_fmt', 'yuv420p', '-g', '120', '-r', str(FPS),
        '-c:a', 'aac', '-b:a', '320k', '-ar', '48000', '-t', f'{D:.4f}', '-movflags', '+faststart', str(OUT),
    ]
    (R / 'evidence').mkdir(exist_ok=True)
    with open(R / 'evidence' / 'render.log', 'w', encoding='utf-8') as log:
        if subprocess.run(cmd, stdout=log, stderr=subprocess.STDOUT).returncode:
            raise SystemExit('render falhou, ver evidence/render.log')
    print('video v3 ok:', OUT)


if __name__ == '__main__':
    TMP.mkdir(parents=True, exist_ok=True)
    checar_falas_com_balao()
    if ETAPA in ('limpar', 'tudo'):
        limpar()
        if ETAPA == 'limpar':
            gerar_previa_390px()
    if ETAPA in ('audio', 'tudo'):
        montar_audio()
    if ETAPA in ('cards', 'tudo'):
        montar_cards()
    if ETAPA in ('video', 'tudo'):
        montar_video()
