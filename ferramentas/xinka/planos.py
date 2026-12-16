"""Prepara a arte de uma tirinha e escreve o roteiro.json do motor montar_meme_v3.py (criado em 03/12/2026).
1) Arte: apaga balões e letreiros em inglês e refaz o fundo com o LaMa do OpenCV (ferramentas/modelos/lama, Apache 2.0, roda local).
2) Planos: cada plano é um recorte da arte limpa, com coordenadas da tirinha original; `extra` estica o quadro para caber balão.
3) Balões: o tamanho do balão sai do texto, com a letra sempre do mesmo tamanho na tela; a quebra de linha é equilibrada.
Uso: ver M25_28_morte_top10/preparar.py. Não usa rede nem créditos."""
import json
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import sys as _sys; from pathlib import Path as _Path
_sys.path.insert(0, str(_Path(__file__).resolve().parent))
from _fontes import fonte_ttf  # carrega a fonte com alternativa fora do Windows

F = Path(__file__).resolve().parent
CARD_W, CARD_H = 2010, 2350
_net = None


def _lama(rgb, m):
    """rgb e máscara de qualquer tamanho; devolve o recorte refeito (só a máscara muda)."""
    global _net
    if _net is None:
        _net = cv2.dnn.readNetFromONNX(str(F / 'modelos/lama/inpainting_lama_2025jan.onnx'))
    h, w = m.shape
    _net.setInput(cv2.dnn.blobFromImage(rgb[..., ::-1].copy(), 1 / 255, (512, 512), (0, 0, 0), False, False), 'image')
    _net.setInput((cv2.dnn.blobFromImage(m, 1.0, (512, 512), (0,), False, False) > 0).astype('float32'), 'mask')
    s = np.clip(_net.forward()[0].transpose(1, 2, 0), 0, 255).astype('uint8')[..., ::-1]
    return cv2.resize(s, (w, h), interpolation=cv2.INTER_CUBIC)


def _grao(a, shape, semente=7):
    """Ruído fino tirado da própria arte (a), para o pedaço novo não ficar liso demais ao lado do papel granulado."""
    a = a.astype('float32')
    alta = (a - cv2.GaussianBlur(a, (0, 0), 2)).reshape(-1, 3)
    alta = alta[np.abs(alta).max(1) < 14]
    return alta[np.random.default_rng(semente).integers(0, len(alta), shape)] if len(alta) else np.zeros((*shape, 3), 'float32')


def _esticar(a, t, b, l, r):
    """Estica as beiradas sem deixar risco: usa a mediana da beira (tira o grão) e devolve o grão depois."""
    def lado(x, n, topo):
        if not n:
            return x
        e = np.median((x[:7] if topo else x[-7:]).astype('float32'), axis=0)[None]
        e = np.repeat(cv2.GaussianBlur(e, (0, 0), 2.2), n, 0)
        e = np.clip(e + _grao(x[:60] if topo else x[-60:], e.shape[:2]), 0, 255).round().astype('uint8')
        return np.concatenate([e, x] if topo else [x, e], 0)
    a = lado(lado(a, t, True), b, False).transpose(1, 0, 2)
    return lado(lado(a, l, True), r, False).transpose(1, 0, 2).copy()


class Arte:
    def __init__(self, arq):
        self.src = np.array(Image.open(arq).convert('RGB'))
        self.o = self.src.copy()

    def balao(self, semente, lim, branco=215, borda=11):
        """Máscara do balão ligado à semente, com texto e contorno, dentro de lim."""
        x0, y0, x1, y1 = lim
        reg = self.src[y0:y1, x0:x1]
        claro = (reg.min(2) > branco).astype('uint8')
        _, lab = cv2.connectedComponents(claro, connectivity=4)
        k = lab[semente[1] - y0, semente[0] - x0]
        assert k, f'semente {semente} não caiu no branco'
        m = (lab == k).astype('uint8')
        for fx in (m[0], m[-1], m[:, 0], m[:, -1]):      # balão aberto na moldura: fecha a beirada, senão letra encostada escapa
            q = np.flatnonzero(fx)
            if len(q):
                fx[q[0]:q[-1] + 1] = 1
        cs, _ = cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
        cv2.drawContours(m, cs, -1, 1, -1)
        m = cv2.dilate(m, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (borda, borda)))
        t = np.zeros(self.o.shape[:2], 'uint8')
        t[y0:y1, x0:x1] = m
        return t

    def ret(self, *c):
        t = np.zeros(self.o.shape[:2], 'uint8')
        for x0, y0, x1, y1 in c:
            t[y0:y1, x0:x1] = 1
        return t

    def poligono(self, *p):
        t = np.zeros(self.o.shape[:2], 'uint8')
        for q in p:
            cv2.fillPoly(t, [np.array(q, 'int32')], 1)
        return t

    def refazer(self, m, ctx, passes=1):
        """Refaz a máscara com o LaMa, olhando só para o recorte ctx (o próprio quadro)."""
        x0, y0, x1, y1 = ctx
        for _ in range(passes):
            r = self.o[y0:y1, x0:x1].copy()
            mm = m[y0:y1, x0:x1]
            n = _lama(r, mm * 255)
            a = np.clip(cv2.GaussianBlur(mm.astype('float32'), (0, 0), 1.2) * 1.6, 0, 1)[..., None]
            self.o[y0:y1, x0:x1] = (r * (1 - a) + n * a).round().astype('uint8')

    def liso(self, m, ctx, ignora=None, grao=True):
        """Fundo liso ou em degradê: preenche a máscara com a transição suave das cores em volta (equação de Laplace).
        ignora = máscara de pixels que não servem de vizinho (árvore, contorno preto)."""
        x0, y0, x1, y1 = ctx
        r = self.o[y0:y1, x0:x1].astype('float32')
        mm = m[y0:y1, x0:x1] > 0
        conhec = ~mm if ignora is None else ~mm & ~(ignora[y0:y1, x0:x1] > 0)

        def resolve(im, kn, nivel=0):
            h, w = kn.shape
            if min(h, w) > 8:
                hh, ww = (h + 1) // 2, (w + 1) // 2
                k = cv2.copyMakeBorder(kn.astype('float32'), 0, hh * 2 - h, 0, ww * 2 - w, cv2.BORDER_REPLICATE)
                i = cv2.copyMakeBorder(im, 0, hh * 2 - h, 0, ww * 2 - w, cv2.BORDER_REPLICATE)
                soma = k.reshape(hh, 2, ww, 2).sum((1, 3))
                peq = (i * k[..., None]).reshape(hh, 2, ww, 2, 3).sum((1, 3)) / np.maximum(soma, 1e-6)[..., None]
                x = cv2.resize(resolve(peq, soma > 0, nivel + 1), (ww * 2, hh * 2), interpolation=cv2.INTER_LINEAR)[:h, :w]
            else:
                x = np.full_like(im, im[kn].mean(0) if kn.any() else 128)
            x[kn] = im[kn]
            for _ in range(60):
                v = cv2.copyMakeBorder(x, 1, 1, 1, 1, cv2.BORDER_REPLICATE)
                v = (v[:-2, 1:-1] + v[2:, 1:-1] + v[1:-1, :-2] + v[1:-1, 2:]) / 4
                x[~kn] = v[~kn]
            return x

        n = resolve(r, conhec)
        if grao:
            alta = r - cv2.GaussianBlur(r, (0, 0), 2)
            beira = (cv2.dilate(mm.astype('uint8'), np.ones((41, 41), 'uint8')) > 0) & conhec
            am = alta[beira]
            am = am[np.abs(am).max(1) < 14]
            if len(am):
                n = n + am[np.random.default_rng(7).integers(0, len(am), mm.shape)]
        a = np.clip(cv2.GaussianBlur(mm.astype('float32'), (0, 0), 1.0) * 1.8, 0, 1)[..., None]
        self.o[y0:y1, x0:x1] = np.clip(r * (1 - a) + n * a, 0, 255).round().astype('uint8')

    def cor(self, m, c):
        self.o[m > 0] = c

    def protege(self, caixa, cores, tol=26, dil=13):
        """Máscara do personagem: as cores dadas, dentro da caixa, alargadas para pegar o contorno preto."""
        x0, y0, x1, y1 = caixa
        r = self.src[y0:y1, x0:x1].astype('int16')
        m = np.zeros(r.shape[:2], 'uint8')
        for c in cores:
            m |= (np.abs(r - np.array(c)).max(2) < tol).astype('uint8')
        m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((3, 3), 'uint8'))
        t = np.zeros(self.o.shape[:2], 'uint8')
        t[y0:y1, x0:x1] = cv2.dilate(m, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (dil, dil)))
        return t

    def pintar(self, m, *formas):
        """Fundo chapado: pinta os polígonos (pontos, cor), na ordem, só dentro da máscara, com borda suave."""
        n = self.o.copy()
        for pts, c in formas:
            cv2.fillPoly(n, [np.array(pts, 'int32')], tuple(int(v) for v in c), cv2.LINE_AA)
        al = np.clip(cv2.GaussianBlur((m > 0).astype('float32'), (0, 0), 0.8), 0, 1)[..., None]
        self.o[:] = (self.o * (1 - al) + n * al).round().astype('uint8')

    def degrade(self, m, pts, cols, linhas):
        """Céu de janela: preenche o polígono (só dentro da máscara) com a cor de cada linha medida nas colunas cols da arte original."""
        y0, y1 = linhas
        ref = self.src[y0:y1, cols[0]:cols[1]]
        c = cv2.GaussianBlur(np.median(ref, axis=1).astype('float32')[:, None], (0, 0), 3)[:, 0]
        H, W = self.o.shape[:2]
        n = np.repeat(c[np.clip(np.arange(H) - y0, 0, len(c) - 1)][:, None], W, 1) + _grao(ref, (H, W))
        al = np.clip(cv2.GaussianBlur((self.poligono(pts) & (m > 0)).astype('float32'), (0, 0), 0.8), 0, 1)[..., None]
        self.o[:] = np.clip(self.o * (1 - al) + n * al, 0, 255).round().astype('uint8')

    def traco(self, pts, esp=10, cor=(0, 0, 0)):
        cv2.polylines(self.o, [np.array(pts, 'int32')], False, cor, esp, cv2.LINE_AA)

    def recorte(self, x0, y0, x1, y1):
        return Image.fromarray(self.o[y0:y1, x0:x1])


class Producao:
    """Junta os planos numa imagem só (material/tirinha_pre.png) e monta painéis, balões e falas."""

    def __init__(self, pasta, arte, fonte, letra=136, traco=5.0, raio=60):
        self.R, self.arte, self.fonte, self.letra, self.traco, self.raio = Path(pasta), arte, fonte, letra, traco, raio
        self.pl, self.baloes, self.falas, self.y = {}, {}, [], 4

    def plano(self, nome, caixa, extra=(0, 0, 0, 0), espelho=False, igual=None, img=None, **k):
        """caixa em pixels da tirinha original. extra = (esq, topo, dir, baixo) esticados da borda (ou espelhados)."""
        if igual:
            self.pl[nome] = dict(self.pl[igual], **k)
            return
        x0, y0, x1, y1 = caixa
        l, t, r, b = extra
        a = np.array(img) if img is not None else self.arte.o[y0:y1, x0:x1]
        if any(extra):
            a = cv2.copyMakeBorder(a, t, b, l, r, cv2.BORDER_REFLECT_101) if espelho else _esticar(a, t, b, l, r)
        h, w = a.shape[:2]
        self.pl[nome] = dict(img=a, x=6, y=self.y, w=w, h=h, dx=6 - x0 + l, dy=self.y - y0 + t, s=min(CARD_W / w, CARD_H / h), opc=k)
        self.y += h + 8

    def _linhas(self, texto, tam, larg, fixa=None):
        fo = fonte_ttf(str(F / self.fonte), round(tam))
        p = texto.upper().split()
        L = lambda i, j: fo.getlength(' '.join(p[i:j]))
        if fixa:
            assert sum(fixa) == len(p), f'quebra não soma {len(p)}: {texto}'
            return max(L(sum(fixa[:i]), sum(fixa[:i + 1])) for i in range(len(fixa))), fixa, len(fixa)
        for n in range(1, len(p) + 1):      # menor número de linhas que cabe; entre as quebras possíveis, a mais parelha
            best = {(0, 0): (0.0, 0.0, [])}
            for k in range(1, n + 1):
                for j in range(k, len(p) + 1):
                    c = [(max(best[(k - 1, i)][0], L(i, j)), best[(k - 1, i)][1] + L(i, j) ** 2, best[(k - 1, i)][2] + [j - i]) for i in range(k - 1, j) if (k - 1, i) in best]
                    if c:
                        best[(k, j)] = min(c)
            w, _, q = best[(n, len(p))]
            if w <= larg or n == len(p):
                return w, q, n

    def fala(self, texto, quem, plano, x, y, larg, ponta=None, base=None, letra=1.0, tipo='fala', largura=None, curva=0,
             ancora='mt', pausa=0.25, caudas=None, min_w=0, original=None, folga=None, linhas=None, **k):
        """x, y = âncora do balão em pixels da tirinha (m=meio, l=esq, r=dir; t=topo, m=meio, b=baixo); larg = largura máxima do texto.
        ponta = onde o rabicho termina. original = usa o balão da arte (caixa de texto), sem desenhar outro."""
        P = self.pl[plano]
        s, dx, dy = P['s'], P['dx'], P['dy']
        n = len(self.falas) + 1
        bid = k.pop('balao', f'b{n}')
        tam = self.letra * letra
        w, q, nl = self._linhas(texto, tam, (original[2] - original[0] if original else larg) * s, linhas)
        w, h = w / s / 0.93, nl * tam * 1.20 / s / 0.93
        if original:
            c = [original[0] + dx, original[1] + dy, original[2] + dx, original[3] + dy]
            self.baloes[bid] = dict(area=c, caixa=c, dono=quem, livre=True, sem_inpaint=True, sem_borda_animada=True)
        else:
            mx, my = folga or {'fala': (46, 30), 'grito': (150, 116)}.get(tipo, (86, 78))
            bw, bh = max(w + 2 * mx / s, min_w), h + 2 * my / s
            X0 = x - {'l': 0, 'm': bw / 2, 'r': bw}[ancora[0]]
            Y0 = y - {'t': 0, 'm': bh / 2, 'b': bh}[ancora[1]]
            corpo = [round(v, 1) for v in (X0 + dx, Y0 + dy, X0 + bw + dx, Y0 + bh + dy)]
            cx, cy = (corpo[0] + corpo[2]) / 2, (corpo[1] + corpo[3]) / 2
            cd = []
            for q_ in (caudas or ([dict(ponta=ponta, base=base, curva=curva, largura=largura)] if ponta else [])):
                tx, ty = q_['ponta'][0] + dx, q_['ponta'][1] + dy
                if q_.get('base'):
                    bx, by = q_['base'][0] + dx, q_['base'][1] + dy
                else:                         # sai do lado do balão mais perto da ponta, um pouco para dentro
                    e = 14 / s
                    rr = self.raio / s * 1.1 + 30 / s
                    if ty > corpo[3] or ty < corpo[1]:
                        bx, by = min(max(tx, corpo[0] + rr), corpo[2] - rr), (corpo[3] - e if ty > corpo[3] else corpo[1] + e)
                    else:
                        bx, by = (corpo[2] - e if tx > corpo[2] else corpo[0] + e), min(max(ty, corpo[1] + rr), corpo[3] - rr)
                cd.append(dict(base=[round(bx, 1), round(by, 1)], ponta=[round(tx, 1), round(ty, 1)],
                               largura=round((q_.get('largura') or 92) / s, 1), curva=round((q_.get('curva') or 0) / s, 1)))
            cz = [cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2]
            self.baloes[bid] = dict(area=[round(v) for v in corpo], caixa=[round(v, 1) for v in cz], dono=quem, livre=True, sem_inpaint=True,
                                    sem_borda_animada=True, criado=dict(tipo=tipo, corpo=corpo, cauda=cd, raio=round(self.raio / s, 2),
                                                                        traco=round(self.traco / s, 2), **k.pop('estilo', {})))
        f = dict(n=n, quem=quem, painel=plano, balao=bid, pausa_antes=pausa, texto=texto, escala_fonte=round(tam / s / self.ref, 4), quebra=q, **k)
        self.falas.append(f)

    def tags(self, lista):
        """Direção de atuação de cada fala (só vai para o gerador de voz, nunca para a tela), na ordem das falas."""
        assert len(lista) == len(self.falas), f'{len(lista)} tags para {len(self.falas)} falas'
        for f, t in zip(self.falas, lista):
            f['tag'] = f'[{t}]'

    def letreiro(self, texto, plano, x, y, cor=(255, 255, 255), letra=0.85):
        """Letreiro de passagem de tempo, sem voz ("4 HORAS DEPOIS..."): tarja da própria tirinha, desenhada na arte do plano.
        x, y = canto de cima à esquerda, em pixels da tirinha original."""
        P = self.pl[plano]
        s, z = P['s'], 4
        fo = fonte_ttf(str(F / self.fonte), round(self.letra * letra / s * z))
        X0, Y0 = x + P['dx'] - P['x'], y + P['dy'] - P['y']
        w, (_, t, _, b) = fo.getlength(texto), fo.getbbox('H')
        mx, my, e = 40 / s, 30 / s, max(1, round(self.traco * 1.2 / s * z))
        W, H = round(w / z + 2 * mx), round((b - t) / z + 2 * my)
        c = Image.new('RGB', (W * z, H * z), cor)
        d = ImageDraw.Draw(c)
        d.rectangle([0, 0, W * z - 1, H * z - 1], outline=(0, 0, 0), width=e)
        d.text((mx * z, my * z - t), texto, font=fo, fill=(38, 38, 38))
        img = Image.fromarray(P['img'])
        img.paste(c.resize((W, H), Image.LANCZOS), (round(X0), round(Y0)))
        P['img'] = np.array(img)

    ref = 30.0

    def gravar(self, **topo):
        H, W = self.y + 4, max(p['w'] for p in self.pl.values()) + 12
        tela = np.full((H, W, 3), 255, 'uint8')
        for p in self.pl.values():
            tela[p['y']:p['y'] + p['h'], p['x']:p['x'] + p['w']] = p['img']
        (self.R / 'material').mkdir(exist_ok=True)
        Image.fromarray(tela).save(self.R / 'material/tirinha_pre.png')
        rp = self.R / 'roteiro.json'
        velho = json.loads(rp.read_text(encoding='utf-8')) if rp.exists() else {}
        d = dict(tirinha='material/tirinha_pre.png', fonte=self.fonte, fonte_px=self.ref, texto_cor='#262626', contorno_mult=0.0, ampliar=2,
                 model_id='eleven_v4', estabilidade=0.5, nivelar_falas=True, corte_silencio=0.6, folga_corte=0.1, cauda_final=1.8,
                 max_balao_px=1200000, max_letra_px=25000, limites='stt', sfx={}, vozes=velho.get('vozes', {}))
        d.update(topo)
        d['paineis'] = {n: dict(caixa=[p['x'], p['y'], p['x'] + p['w'], p['y'] + p['h']], **p.get('opc', {})) for n, p in self.pl.items()}
        d['baloes'], d['falas'] = self.baloes, self.falas
        rp.write_text(json.dumps(d, ensure_ascii=False, indent=1), encoding='utf-8')
        print(self.R.name, len(self.pl), 'planos,', len(self.falas), 'falas,', sum(len(f['texto'].split()) for f in self.falas), 'palavras')


def conferir_texto(prod, n):
    """As falas do roteiro têm que ser, letra por letra, as do texto aprovado (falas divididas em duas contam juntas)."""
    ap = json.loads((F.parent / 'estudo_referencias/lote_5_aprovados_2026-12-03/textos_para_aprovacao.json').read_text(encoding='utf-8'))
    a = ' '.join(f['texto'] for f in next(x for x in ap if x['n'] == n)['falas'])
    b = ' '.join(f['texto'] for f in prod.falas)
    assert a == b, f'texto diferente do aprovado:\n{a}\n{b}'
