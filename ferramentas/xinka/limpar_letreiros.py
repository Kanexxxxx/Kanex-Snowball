"""Apaga letreiros desenhados na arte (onomatopeias, rótulos, placas) antes do montar_meme_v2.
Uso (de 03 - Producao):  ../.venv/Scripts/python.exe -I ferramentas/limpar_letreiros.py <pasta>
Lê <pasta>/material/letreiros.json:
  {"entrada": "material/tirinha_orig.png", "saida": "material/tirinha_pre.png",
   "itens": [{"nome": "honk1", "centro": [x, y], "tam": [larg, alt], "angulo": 35, "modo": "todo",
              "limite": [x0, y0, x1, y1], "dilata": 3, "limiar": 150, "raio": 7,
              "proteger": [[x0, y0, x1, y1]], "cor_protecao": [r, g, b]}]}
- centro/tam: retângulo do letreiro na direção do texto (larg ao longo da linha), em px da tirinha;
- angulo: giro anti-horário do texto na arte, em graus (texto subindo para a direita = positivo);
- modo 'escuro': refaz só a tinta escura (luminância < limiar), engordada 'dilata' px: texto preto em fundo liso;
  com 'limiar_claro', refaz também o branco (luminância > limiar_claro): letra vazada com halo branco;
- modo 'todo': refaz o retângulo inteiro (texto com halo branco por cima do desenho);
- limite: recorte opcional que a máscara nunca ultrapassa (protege bordas de quadro);
- raio: raio do inpaint (padrão 3 no 'escuro', 7 no 'todo');
- preencher: [r, g, b] pinta a máscara com cor lisa em vez de inpaint (fundo liso que vai receber texto novo);
- proteger: retângulos (ex.: borda preta do quadro) pintados com cor neutra SÓ durante o inpaint,
  para a tinta da borda não escorrer para dentro; 'cor_protecao' padrão = mediana clara em volta.
"tarjas": [{"centro": [x, y], "tam": [w, h], "angulo": 0}] desenha tarjas pretas (censura) depois da limpeza.
Cada item é refeito em sequência, sobre o resultado do anterior; só os pixels da máscara mudam.
Grava também <pasta>/evidence/letreiros_mascara.jpg (máscara em vermelho) para conferência."""
import json
import math
import sys
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw

PROD = Path(__file__).resolve().parents[1]


def poligono(it):
    cx, cy = it['centro']; w, h = it['tam']; a = math.radians(it.get('angulo', 0))
    ux, uy = math.cos(a), -math.sin(a)          # direção da linha do texto (y cresce para baixo)
    vx, vy = math.sin(a), math.cos(a)           # perpendicular, para baixo do texto
    return [(cx + sx * w / 2 * ux + sy * h / 2 * vx, cy + sx * w / 2 * uy + sy * h / 2 * vy)
            for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]


def kernel(d):
    return np.ones((2 * d + 1, 2 * d + 1), np.uint8)


def mascara(it, lum, forma):
    m = Image.new('L', (forma[1], forma[0]), 0)
    ImageDraw.Draw(m).polygon(poligono(it), fill=255)
    m = np.asarray(m) > 0
    lim = None
    if it.get('limite'):
        x0, y0, x1, y1 = it['limite']; lim = np.zeros_like(m); lim[y0:y1, x0:x1] = True; m &= lim
    if it.get('modo', 'escuro') == 'escuro':
        d = it.get('dilata', 3)
        esc = (lum < it.get('limiar', 150)) & m
        if it.get('limiar_claro'):                       # texto vazado: contorno preto + miolo/halo branco
            esc |= (lum > it['limiar_claro']) & m
        esc = cv2.dilate(esc.astype('uint8'), kernel(d)).astype(bool)
        m = esc & cv2.dilate(m.astype('uint8'), kernel(d)).astype(bool)
        if lim is not None: m &= lim
    return m


def main():
    pasta = Path(sys.argv[1]).resolve()
    spec = json.loads((pasta / 'material' / 'letreiros.json').read_text(encoding='utf-8'))
    img = np.asarray(Image.open(pasta / spec['entrada']).convert('RGB')).copy()
    orig = img.copy()
    lum = img.astype(int).mean(axis=2)
    total = np.zeros(img.shape[:2], bool)
    for it in spec['itens']:
        m = mascara(it, lum, img.shape)
        total |= m
        modo = it.get('modo', 'escuro')
        raio = it.get('raio', 3 if modo == 'escuro' else 7)
        trab = img.copy()
        prot = np.zeros_like(m)
        for x0, y0, x1, y1 in it.get('proteger', []):
            prot[y0:y1, x0:x1] = True
        prot &= ~m
        if prot.any():
            cor = it.get('cor_protecao')
            if cor is None:
                anel = cv2.dilate(m.astype('uint8'), kernel(raio + 6)).astype(bool) & ~m & ~prot & (lum >= 120)
                cor = np.median(img[anel], axis=0) if anel.any() else np.array([255, 255, 255])
            trab[prot] = np.array(cor, dtype='uint8')
        if it.get('preencher'):
            img[m] = np.array(it['preencher'], dtype='uint8')
            print(f"{it['nome']:12s} {int(m.sum()):6d} px  cor lisa {it['preencher']}")
            continue
        res = cv2.inpaint(trab, m.astype('uint8') * 255, raio, cv2.INPAINT_TELEA)
        img[m] = res[m]
        print(f"{it['nome']:12s} {int(m.sum()):6d} px  raio {raio}" + ('  (borda protegida)' if prot.any() else ''))
    if spec.get('tarjas'):
        cam = Image.fromarray(img); dr = ImageDraw.Draw(cam)
        for t in spec['tarjas']:
            dr.polygon(poligono(t), fill=tuple(t.get('cor', (0, 0, 0))))
            print('tarja', t['centro'], t['tam'])
        img = np.asarray(cam).copy()
    Image.fromarray(img).save(pasta / spec['saida'])
    dbg = orig.copy(); dbg[total] = (0.4 * dbg[total] + 0.6 * np.array([255, 0, 0])).astype('uint8')
    (pasta / 'evidence').mkdir(exist_ok=True)
    Image.fromarray(dbg).save(pasta / 'evidence' / 'letreiros_mascara.jpg', quality=85)
    print('letreiros limpos ->', spec['saida'])


if __name__ == '__main__':
    main()
