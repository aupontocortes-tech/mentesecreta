"""Montagem em painéis de mangá coloridos. Usa narracao.mp3 + tempos.json (voz.py).
Uso (raiz do repo): python3 naruto/producao/<id>/montar.py preview|final [saida.mp4]
     python3 .../montar.py frames pasta t1 t2 ...   (confere quadros)"""
import os, sys, json, re, math, random, subprocess, unicodedata, multiprocessing as mp, urllib.request
from functools import lru_cache
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance, ImageChops
AQUI = os.path.dirname(os.path.abspath(__file__)); ID = os.path.basename(AQUI)
NAR = os.path.abspath(os.path.join(AQUI, '..', '..')); RAIZ = os.path.dirname(NAR)
MODO = sys.argv[1] if len(sys.argv) > 1 else 'preview'
W, H = (1920, 1080) if MODO == 'final' else (1280, 720)
S = W / 1280; FPS = 24
AMA, CIA, LAR, BRA, MAR = (255, 214, 10), (64, 220, 255), (255, 140, 26), (255, 255, 255), (10, 16, 40)
T = json.load(open(os.path.join(AQUI, 'tempos.json')))

# ---------- imagens ----------
def caminho(k):
    assert k.startswith('u'), 'só imagens enviadas pelo Thiago: ' + k
    nome = 'cena01_balanco.jpg' if k == 'u01' else f'cena{k[1:3]}_{k[3:] or "a"}.jpg'
    return f'{NAR}/uploads/{ID}/{nome}'

def sem_vermelho(im):
    a = np.array(im.convert('HSV')).astype(np.int16)
    h, s, v = a[..., 0], a[..., 1], a[..., 2]
    m = ((h < 9) | (h > 238)) & (s > 140) & (v > 70)
    h[m] = 17
    return Image.fromarray(a.astype(np.uint8), 'HSV').convert('RGB')

@lru_cache(maxsize=40)
def img(k):
    if k.endswith('~'):   # fundo desfocado para cartelas de texto
        return escurecer(img(k[:-1]).filter(ImageFilter.GaussianBlur(16 * S)), .55)
    im = Image.open(caminho(k)).convert('RGB')
    if k == 'u10b': im = sem_vermelho(im)
    f = max(1.0, 1500 * S / max(im.size))
    im = im.resize((int(im.width * f), int(im.height * f)), Image.LANCZOS).filter(ImageFilter.UnsharpMask(2, 60, 2))
    return ImageEnhance.Color(im).enhance(1.08)

def recorte(k, w, h, cam, tx=0.0, ty=0.0):
    im = img(k); fx, fy, z = cam
    asp = w / h
    cw, ch = (im.width, im.width / asp) if im.width / im.height < asp else (im.height * asp, im.height)
    cw /= z; ch /= z
    cx = min(max(fx * im.width + tx * cw, cw / 2), im.width - cw / 2)
    cy = min(max(fy * im.height + ty * ch, ch / 2), im.height - ch / 2)
    return im.resize((w, h), Image.BILINEAR, box=(cx - cw / 2, cy - ch / 2, cx + cw / 2, cy + ch / 2))

# ---------- layouts (frações da tela) ----------
L = {
 'F':  [[(0,0),(1,0),(1,1),(0,1)]],
 'D':  [[(0,0),(.55,0),(.45,1),(0,1)], [(.55,0),(1,0),(1,1),(.45,1)]],
 'Dl': [[(0,0),(.68,0),(.60,1),(0,1)], [(.68,0),(1,0),(1,1),(.60,1)]],
 'Dr': [[(0,0),(.40,0),(.32,1),(0,1)], [(.40,0),(1,0),(1,1),(.32,1)]],
 'H':  [[(0,0),(1,0),(1,.43),(0,.57)], [(0,.57),(1,.43),(1,1),(0,1)]],
 'T':  [[(0,0),(.64,0),(.56,1),(0,1)], [(.64,0),(1,0),(1,.45),(.6045,.555)], [(.6045,.555),(1,.45),(1,1),(.56,1)]],
 'C':  [[(0,0),(.37,0),(.29,1),(0,1)], [(.37,0),(.71,0),(.63,1),(.29,1)], [(.71,0),(1,0),(1,1),(.63,1)]],
}
ENT = [(-1, 0), (1, 0), (0, 1)]

@lru_cache(maxsize=64)
def mascara(lay, i):
    p = [(x * W, y * H) for x, y in L[lay][i]]
    x0, y0 = int(min(a for a, b in p)), int(min(b for a, b in p))
    x1, y1 = int(math.ceil(max(a for a, b in p))), int(math.ceil(max(b for a, b in p)))
    ss = 2
    m = Image.new('L', ((x1 - x0) * ss, (y1 - y0) * ss), 0)
    pl = [((a - x0) * ss, (b - y0) * ss) for a, b in p]
    ImageDraw.Draw(m).polygon(pl, fill=255)
    m = m.resize((x1 - x0, y1 - y0), Image.LANCZOS)
    borda = Image.new('RGBA', m.size, (0, 0, 0, 0))
    if lay != 'F':
        b = Image.new('RGBA', ((x1 - x0) * ss, (y1 - y0) * ss), (0, 0, 0, 0)); d = ImageDraw.Draw(b)
        d.line(pl + [pl[0], pl[1]], fill=BRA + (255,), width=int(15 * S * ss), joint='curve')
        d.line(pl + [pl[0], pl[1]], fill=MAR + (255,), width=int(4 * S * ss), joint='curve')
        borda = b.resize(m.size, Image.LANCZOS)
        borda.putalpha(ImageChops.multiply(borda.getchannel('A'), m))
    return (x0, y0, x1 - x0, y1 - y0), m, borda

# ---------- texto ----------
@lru_cache(maxsize=200)
def fonte(n, s): return ImageFont.truetype(f'{RAIZ}/{n}', s)

@lru_cache(maxsize=300)
def selo(txt, tam, cor=AMA, fn='Anton.ttf', larg=.94, ang=0, caixa=None):
    s = int(tam * S)
    while True:
        f = fonte(fn, s); c = int(max(3, s * .09))
        bb = ImageDraw.Draw(Image.new('L', (1, 1))).multiline_textbbox((0, 0), txt, font=f, stroke_width=c, align='center', spacing=s * .12)
        if bb[2] - bb[0] <= W * larg or s < 14: break
        s -= 3
    pad = int(s * .3)
    im = Image.new('RGBA', (int(bb[2] - bb[0]) + pad * 2, int(bb[3] - bb[1]) + pad * 2), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    if caixa:
        d.rounded_rectangle([0, 0, im.width - 1, im.height - 1], radius=pad // 2, fill=caixa, outline=BRA + (255,), width=int(4 * S))
    o = (pad - bb[0], pad - bb[1])
    d.multiline_text((o[0] + c, o[1] + c), txt, font=f, fill=(0, 0, 0, 150), stroke_width=c, stroke_fill=(0, 0, 0, 150), align='center', spacing=s * .12)
    d.multiline_text(o, txt, font=f, fill=cor + (255,), stroke_width=c, stroke_fill=MAR + (255,), align='center', spacing=s * .12)
    if ang: im = im.rotate(ang, expand=True, resample=Image.BICUBIC)
    return im

def ease(x): x = min(max(x, 0), 1); return 1 - (1 - x) ** 3

def por(tela, s, x, y, u, pop=True):
    """cola selo centrado em (x,y) fração; u = segundos desde a entrada"""
    if u < 0: return
    if pop and u < .22:
        k = 1 + 1.1 * (1 - ease(u / .22))
        s = s.resize((max(1, int(s.width * k)), max(1, int(s.height * k))), Image.BILINEAR)
    a = min(1, u / .1)
    if a < 1:
        s = s.copy(); s.putalpha(s.getchannel('A').point(lambda v: int(v * a)))
    tela.paste(s, (int(x * W - s.width / 2), int(y * H - s.height / 2)), s)

@lru_cache(maxsize=8)
def linhas(v):
    r = random.Random(v); b = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(b)
    for _ in range(110):
        a = r.uniform(0, 6.283); r0 = r.uniform(.40, .60) * W; w = r.uniform(.002, .011)
        cx, cy = W / 2, H / 2
        d.polygon([(cx + math.cos(a) * r0, cy + math.sin(a) * r0 * .62),
                   (cx + math.cos(a - w) * W, cy + math.sin(a - w) * W), (cx + math.cos(a + w) * W, cy + math.sin(a + w) * W)],
                  fill=(255, 255, 255, r.randint(60, 150)))
    return b

@lru_cache(maxsize=1)
def vinheta():
    y, x = np.mgrid[0:H, 0:W]
    d = np.sqrt(((x - W / 2) / (W / 2)) ** 2 + ((y - H / 2) / (H / 2)) ** 2)
    a = (np.clip(d - .75, 0, 1) * 200).astype(np.uint8)
    v = Image.new('RGBA', (W, H), MAR + (0,)); v.putalpha(Image.fromarray(a)); return v

@lru_cache(maxsize=1)
def ruido():
    r = np.random.RandomState(7)
    n = Image.fromarray((r.rand(23, 40) * 255).astype(np.uint8)).resize((W, H), Image.BICUBIC)
    n2 = Image.fromarray((r.rand(90, 160) * 255).astype(np.uint8)).resize((W, H), Image.BICUBIC)
    g = np.array(n, np.float32) * .75 + np.array(n2, np.float32) * .25
    return (g - g.min()) / (g.max() - g.min())

def queimar(tela, p):
    n = ruido(); a = np.array(tela)
    th = p * 1.15 - .05
    q = n < th; borda = (n >= th) & (n < th + .06)
    a[borda] = (255, 170, 30)
    a[(n >= th + .06) & (n < th + .11)] //= 2
    a[q] = (14, 12, 20)
    return Image.fromarray(a)

def escurecer(tela, v):
    return Image.blend(tela, Image.new('RGB', tela.size, MAR), v)

# ---------- infográficos ----------
def caixa(tela, txt, x, y, u, tam=40, cor=BRA, fundo=MAR + (225,), larg=.9):
    por(tela, selo(txt, tam, cor, 'Anton.ttf', larg, 0, fundo), x, y, u)

def fx_fichas(t, u, d):
    caixa(t, 'ITACHI', .25, .66, u - .1, 74, CIA)
    caixa(t, '7 ANOS  •  1º DA TURMA', .25, .84, u - .6, 40, BRA, larg=.45)
    caixa(t, 'NARUTO', .74, .66, u - 1.3, 74, LAR)
    caixa(t, '12 ANOS  •  ÚLTIMO', .74, .84, u - 1.8, 40, BRA, larg=.45)
    por(t, selo('VS', 120, AMA), .5, .40, u - 2.2)
    return t

def fx_linha(t, u, d, marcos):
    t = escurecer(t, .45)
    por(t, selo('ITACHI UCHIHA', 76, CIA), .5, .17, u)
    dr = ImageDraw.Draw(t); y = int(.58 * H)
    ate = marcos(u)
    fim = .08 + .84 * min(1, max(0, ate))
    dr.rectangle([int(.08 * W), y - int(6 * S), int(fim * W), y + int(6 * S)], fill=AMA)
    for i, (idade, feito, quando) in enumerate(TL):
        x = .14 + .24 * i; v = u - (quando - d[0])
        if v >= 0:
            r = int(20 * S * (1 + max(0, .3 - v) * 3))
            dr.ellipse([x * W - r, y - r, x * W + r, y + r], fill=CIA, outline=BRA, width=int(5 * S))
            por(t, selo(idade, 66, AMA, larg=.22), x, .42, v)
            caixa(t, feito, x, .74, v - .15, 42, larg=.22)
    return t

def fx_setas(t, u, d):
    t = escurecer(t, .55)
    por(t, selo('PERCEBE O PADRÃO?', 70, BRA), .5, .15, u)
    dr = ImageDraw.Draw(t)
    itens = [('GÊNIO', CIA, .17), ('SOZINHO', AMA, .50), ('DECIDE\nSOZINHO', LAR, .83)]
    for i, (s, c, x) in enumerate(itens):
        v = u - (.7 + i * 1.9)
        if i and v > -.5:
            p = ease((v + .5) / .5); x0 = int((x - .235) * W); x1 = int(x0 + .115 * W * p); y = int(.55 * H)
            dr.line([x0, y, x1, y], fill=BRA, width=int(14 * S))
            dr.polygon([(x1 + int(26 * S), y), (x1 - int(4 * S), y - int(24 * S)), (x1 - int(4 * S), y + int(24 * S))], fill=BRA)
        caixa(t, s, x, .55, v, 56, c, larg=.22)
    return t

@lru_cache(maxsize=1)
def boneco():
    im = img('u09')
    return im.crop((int(.66 * im.width), int(.04 * im.height), int(.96 * im.width), int(.81 * im.height)))

def fx_clones(t, u, d):
    t = escurecer(t, .3)
    dur = d[1] - d[0]; p = min(1, u / (dur * .55))
    n = max(1, int(round(100 ** p)))
    base = boneco(); asp = base.height / base.width
    cols = max(1, math.ceil(math.sqrt(n * 3.4))); lin = math.ceil(n / cols)
    cw = min(W * .94 / cols, H * .64 / lin / asp); ch = cw * asp
    b = base.resize((max(3, int(cw * .94)), max(5, int(ch * .96))), Image.BILINEAR)
    for i in range(n):
        r, c = divmod(i, cols); na = min(cols, n - r * cols)
        t.paste(b, (int(W / 2 - na * cw / 2 + c * cw), int(H * .52 - lin * ch / 2 + r * ch)))
    por(t, selo(f'{n} CLONE{"S" if n > 1 else ""}', 70, CIA), .5, .10, 1, False)
    caixa(t, '= 100 TREINOS AO MESMO TEMPO', .5, .91, u - dur * .6, 52, AMA)
    return t

def fx_versus(t, u, d):
    caixa(t, 'QUARTO HOKAGE', .25, .13, u - .2, 48, CIA, larg=.42)
    por(t, selo('ANOS', 130, BRA, larg=.4), .25, .82, u - .8)
    caixa(t, 'NARUTO', .76, .13, u - 1.6, 48, LAR, larg=.42)
    por(t, selo('~1 SEMANA', 120, AMA, larg=.44), .76, .82, u - 2.2)
    return t

def fx_fim(t, u, d):
    t = escurecer(t, .35); dr = ImageDraw.Draw(t)
    por(t, selo('ANÁLISE SHINOBI', 84, AMA), .5, .13, u)
    caixa(t, 'PRÓXIMO "E SE..."', .5, .29, u - .3, 44, CIA)
    if u > .5:
        for x0 in (.07, .56):   # espaço dos elementos da tela final do YouTube
            r = [x0 * W, .42 * H, (x0 + .37) * W, .79 * H]
            dr.rounded_rectangle(r, radius=int(18 * S), outline=BRA, width=int(6 * S))
    return t

TL = []
FX = {'fichas': fx_fichas, 'setas': fx_setas, 'clones': fx_clones, 'versus': fx_versus, 'fim': fx_fim}

# ---------- roteiro de planos ----------
def norm(s): return re.sub(r'[^a-z0-9 ]', '', unicodedata.normalize('NFD', s.lower()).encode('ascii', 'ignore').decode()).split()

def indice():
    out = []
    for b in T['blocos']:
        of = norm(b['texto']); ps = b['palavras']
        for i, w in enumerate(of):
            j = min(len(ps) - 1, round(i * len(ps) / len(of)))
            out.append((w, ps[j][0]))
    return out
IDX = indice()
def quando(frase, desde=0):
    q = norm(frase)
    for i in range(desde, len(IDX) - len(q) + 1):
        if [w for w, _ in IDX[i:i + len(q)]] == q: return IDX[i][1], i
    raise SystemExit('frase não achada: ' + frase)

def P(k, a=(.5, .5, 1.04), b=(.5, .5, 1.2)): return (k, a, b)
def txt(s, x=.5, y=.84, tam=86, cor=AMA, em=.15, ang=0): return dict(s=s, x=x, y=y, tam=tam, cor=cor, em=em, ang=ang)
def ono(s, x, y, em=.25, cor=AMA, tam=150, ang=12): return dict(s=s, x=x, y=y, tam=tam, cor=cor, em=em, ang=ang, ono=True)
def pl(a, lay, ps, *tx, **kw): return dict(a=a, lay=lay, ps=ps, tx=list(tx), **kw)

PL = [
 # 1-4 gancho
 pl('O último da turma', 'Dr', [P('u01', (.45,.62,1.0), (.45,.52,1.08)), P('u01', (.8,.54,2.2), (.82,.52,2.5))], txt('O ÚLTIMO DA TURMA', .66, .86, 72), passo=.2),
 pl('aprendeu em uma semana', 'Dr', [P('u02', (0.5, 0.35, 1.0), (0.5, 0.55, 1.15)), P('u21', (0.6, 0.45, 1.0), (0.62, 0.5, 1.3))], txt('1 SEMANA', .68, .82, 120), ono('VUUSH!', .72, .2, .35, CIA, 110), speed=True),
 pl('o que o Quarto Hokage', 'Dl', [P('u03', (0.5, 0.18, 1.0), (0.5, 0.55, 1.1)), P('u10a', (0.45, 0.4, 1.0), (0.55, 0.4, 1.25))], txt('ANOS', .30, .83, 150, CIA, .9)),
 pl('Então por que todo mundo', 'F', [P('u04', (.5,.5,1.0), (.47,.42,1.55))], txt('"BURRO"?', .76, .83, 100, BRA, .9)),
 # ato 1 - a distância
 pl('E se ele aprendesse', 'D', [P('u04', (0.47, 0.42, 1.5), (0.47, 0.42, 1.7)), P('u07b', (0.42, 0.45, 1.35), (0.42, 0.4, 1.8))], txt('E SE ELE APRENDESSE\nCOMO UM UCHIHA?', .5, .80, 76)),
 pl('Antes de brincar', 'D', [P('u18b~', (0.5, 0.5, 1.04), (0.5, 0.5, 1.2)), P('u04', (0.47, 0.42, 1.3), (0.47, 0.4, 1.5))], fx='fichas'),
 pl('O Itachi termina', 'F', [P('u10a~', (0.5, 0.5, 1.04), (0.5, 0.5, 1.2))], fx='linha'),
 pl('Isso não é um aluno', 'F', [P('u18b~', (0.5, 0.5, 1.04), (0.5, 0.5, 1.2))], txt('PULOU A INFÂNCIA\nINTEIRA', y=.5, tam=120, em=.9)),
 pl('O Sasuke vem', 'D', [P('u07b', (0.42, 0.45, 1.35), (0.42, 0.4, 1.8)), P('u13', (0.3, 0.4, 1.2), (0.4, 0.45, 1.4))], txt('SASUKE', .22, .84, 96, CIA), txt('NOVATO DO ANO', .72, .13, 64, AMA, 1.4)),
 pl('Na prova dos chunin ele olha', 'F', [P('u07b', (0.45, 0.5, 1.1), (0.4, 0.38, 2.0))], txt('SHARINGAN: COPIAR', y=.87, tam=62, cor=CIA, em=1.6), speed=True),
 pl('monta a própria versão', 'D', [P('u07b', (.45,.5,1.05), (.5,.5,1.25)), P('u07a', (.5,.7,1.0), (.5,.75,1.15))], txt('RENDAN DO LEÃO', .5, .86, 78), ono('BAM!', .78, .24, .6), shake=.6),
 pl('O Lee treinou aquilo', 'F', [P('u07a~', (0.5, 0.5, 1.04), (0.5, 0.5, 1.2))], txt('O LEE TREINOU\nA VIDA TODA', y=.5, tam=120, cor=BRA, em=.1)),
 pl('O Sasuke assistiu', 'Dl', [P('u07b', (0.42, 0.4, 1.6), (0.42, 0.36, 2.1)), P('u07a', (0.5, 0.25, 1.1), (0.5, 0.75, 1.25))], txt('O SASUKE ASSISTIU', .36, .85, 70)),
 pl('E o Naruto O Naruto reprova', 'F', [P('u09', (.6,.5,1.0), (.7,.4,1.35))], txt('REPROVADO', .27, .17, 110, AMA, .8, 8), ono('POF!', .2, .75, 1.5, BRA, 110), shake=.8),
 pl('Erra o clone mais simples', 'Dr', [P('u09', (.25,.7,1.7), (.25,.7,2.1)), P('u09', (.68,.45,1.1), (.68,.4,1.4))], txt('O CLONE MAIS SIMPLES', .62, .86, 64, BRA, .5)),
 pl('Dormia na aula', 'D', [P('u10b', (.5,.75,1.0), (.5,.62,1.15)), P('u10a', (.4,.4,1.05), (.6,.45,1.35))], txt('CURRÍCULO COMPLICADO', .5, .87, 64, AMA, 2.4), ono('HA HA!', .26, .2, 1.2, CIA, 90)),
 # experimento
 pl('Então vamos fazer o experimento', 'Dr', [P('u12a', (0.5, 0.2, 1.0), (0.5, 0.5, 1.15)), P('u04', (0.47, 0.45, 1.1), (0.47, 0.4, 1.4))], txt('E SE...', .66, .5, 170, AMA, .5)),
 pl('Mesmo Naruto mesma solidão', 'C', [P('u01', (0.45, 0.6, 1.05), (0.45, 0.55, 1.2)), P('u04', (0.37, 0.45, 1.15), (0.4, 0.4, 1.3)), P('u21', (0.65, 0.5, 1.1), (0.65, 0.45, 1.35))], txt('MESMO NARUTO', .16, .88, 46, BRA, .1), txt('MESMA SOLIDÃO', .49, .88, 46, BRA, .7), txt('MESMA KURAMA', .83, .88, 46, BRA, 1.4), passo=.65),
 pl('A única diferença', 'F', [P('u07b', (0.42, 0.42, 1.5), (0.4, 0.36, 2.3))], txt('VÊ UMA VEZ.\nFAZ.', .76, .6, 92, AMA, 1.5), speed=True),
 # cenas apagadas
 pl('Logo de cara', 'F', [P('u02', (0.5, 0.2, 1.0), (0.5, 0.45, 1.15))], txt('1º DA TURMA', y=.85, cor=CIA)),
 pl('O Iruka nunca precisa', 'F', [P('u12a', (0.5, 0.3, 1.0), (0.5, 0.5, 1.2))], txt('CENA APAGADA', .73, .14, 66, BRA, 1.0, -6), burn=1.0),
 pl('porque não existe aluno', 'D', [P('u09', (0.75, 0.45, 1.1), (0.78, 0.4, 1.3)), P('u12a', (0.5, 0.25, 1.0), (0.5, 0.55, 1.15))], txt('SEM IRUKA. SEM MIZUKI.', y=.86, tam=64, cor=BRA, em=.5), burn=.9),
 pl('Na missão da Terra das Ondas', 'F', [P('u10b', (0.5, 0.8, 1.0), (0.5, 0.55, 1.1))], txt('DE PRIMEIRA', .76, .83, 84, CIA, 1.6), burn=.9),
 pl('Na prova dos chunin o Neji', 'Dl', [P('u12c', (.4,.5,1.0), (.6,.45,1.25)), P('u12b', (.5,.3,1.05), (.5,.55,1.2))], txt('SEM DISCURSO DE DESTINO', .35, .86, 56, BRA, 1.0), ono('TAP!', .5, .18, .5), burn=.9),
 pl('Parece perfeito né', 'F', [P('u02', (0.5, 0.5, 1.2), (0.5, 0.3, 1.0))], txt('PARECE PERFEITO?', y=.85, em=.1)),
 pl('Só que repara numa coisa', 'C', [P('u12a', (0.5, 0.2, 1.0), (0.5, 0.25, 1.2)), P('u12c', (0.25, 0.4, 1.1), (0.28, 0.35, 1.3)), P('u04', (0.45, 0.45, 1.2), (0.47, 0.4, 1.4))], txt('ALGUÉM ACREDITOU NELE', y=.85, tam=80, em=3.6), passo=1.1),
 pl('E é exatamente aí', 'F', [P('u01', (.5,.25,1.0), (.4,.62,1.05))], txt('COMEÇA A DESANDAR', y=.86, cor=LAR, em=.8)),
 # ato 2
 pl('Porque o anime já mostrou', 'D', [P('u07b', (0.42, 0.45, 1.35), (0.42, 0.4, 1.8)), P('u13', (0.35, 0.5, 1.1), (0.28, 0.4, 1.5))], txt('DUAS VEZES', y=.84, tam=120, em=2.8), passo=1.0),
 pl('Começa pelo Sasuke', 'F', [P('u13', (.5,.5,1.0), (.3,.35,1.18))], txt('CHIDORI', .76, .84, 110, CIA, 1.8), ono('ZZAP!', .72, .18, 2.1, CIA, 130), speed=True, shake=2.1),
 pl('Um golpe que leva', 'Dr', [P('u20', (0.5, 0.4, 1.0), (0.5, 0.45, 1.25)), P('u13', (0.6, 0.5, 1.0), (0.4, 0.4, 1.3))], txt('UMA TEMPORADA', .66, .86, 72, AMA, 2.0)),
 pl('E o que ele conclui', 'D', [P('u13', (0.3, 0.45, 1.4), (0.25, 0.4, 1.8)), P('u07b', (0.42, 0.45, 1.2), (0.4, 0.38, 2.0))], txt('RÁPIDO NÃO BASTA', y=.85, em=2.4, cor=BRA), shake=.8),
 pl('Que ele precisa de um atalho', 'Dr', [P('u14', (.5,.35,1.0), (.5,.5,1.08)), P('u14', (.8,.38,1.5), (.79,.36,1.9))], txt('O ATALHO:\nOROCHIMARU', .67, .78, 78, AMA, 1.7)),
 pl('O garoto que aprendia', 'Dl', [P('u07b', (0.42, 0.4, 1.9), (0.45, 0.5, 1.1)), P('u14', (0.5, 0.55, 1.0), (0.5, 0.4, 1.12))], txt('FOI EMBORA SOZINHO', .35, .86, 66, BRA, 1.2)),
 pl('Agora o Itachi', 'F', [P('u18a~', (0.5, 0.5, 1.04), (0.5, 0.5, 1.2))], txt('ITACHI', y=.5, tam=190, cor=CIA)),
 pl('Ele carregou o maior segredo', 'F', [P('u13~', (0.5, 0.5, 1.04), (0.5, 0.5, 1.2))], txt('O MAIOR SEGREDO\nDA VILA', y=.38, tam=104, cor=BRA, em=.3), txt('NEM O IRMÃO SABIA', y=.72, tam=74, em=2.2)),
 pl('Era tão bom', 'F', [P('u18b~', (0.5, 0.5, 1.04), (0.5, 0.5, 1.2))], txt('NUNCA\nPEDIU AJUDA', y=.5, tam=130, em=1.6)),
 pl('Percebe o padrão', 'D', [P('u13', (0.35, 0.45, 1.2), (0.35, 0.4, 1.4)), P('u14', (0.5, 0.3, 1.0), (0.5, 0.35, 1.15))], fx='setas'),
 # virada
 pl('Mas espera', 'F', [P('u12a', (0.5, 0.5, 1.04), (0.5, 0.5, 1.2))], virada=True),
 pl('Porque tem um detalhe', 'F', [P('u22b', (.5,.5,1.35), (.5,.42,1.0))], txt('UM DETALHE', y=.86, em=.4), speed=True),
 pl('O Naruto já é um gênio do aprendizado', 'Dr', [P('u02', (0.5, 0.4, 1.0), (0.5, 0.55, 1.06)), P('u22b', (0.5, 0.45, 1.05), (0.5, 0.38, 1.3))], txt('GÊNIO', .66, .80, 170, AMA, .6), ono('DON!', .82, .2, .65), speed=True, shake=.65),
 pl('Só que de um jeito', 'Dl', [P('u22a', (0.5, 0.45, 1.0), (0.5, 0.45, 1.25)), P('u21', (0.6, 0.4, 1.1), (0.55, 0.45, 1.3))]),
 pl('Lembra daquela noite', 'Dr', [P('u12a', (0.5, 0.55, 1.0), (0.5, 0.3, 1.2)), P('u18a', (0.5, 0.7, 1.1), (0.5, 0.45, 1.25))], txt('O PERGAMINHO PROIBIDO', .65, .86, 58, AMA, .8)),
 pl('Aquele que o Mizuki', 'F', [P('u12a', (0.5, 0.28, 1.35), (0.5, 0.5, 1.05))], txt('A ARMADILHA DO MIZUKI', y=.86, tam=62, cor=BRA)),
 pl('O jutsu que ele aprendeu', 'F', [P('u18b', (.5,.75,1.05), (.5,.35,1.35))], txt('CLONE DAS SOMBRAS', y=.86, tam=92, em=4.2), ono('PUFF!', .8, .2, 4.4, BRA, 120), shake=4.4),
 pl('Uma técnica proibida', 'D', [P('u12a', (.5,.25,1.3), (.5,.22,1.55)), P('u09', (.25,.65,1.4), (.25,.7,1.7))], txt('PROIBIDA', .25, .85, 80, LAR, .1), txt('NEM O BÁSICO', .75, .85, 62, BRA, 1.6)),
 pl('fez centenas', 'F', [P('u18a', (.5,.6,1.5), (.5,.45,1.0))], txt('CENTENAS', y=.84, tam=140, em=.1), speed=True, shake=.15),
 pl('E esse clone tem', 'F', [P('u18a', (0.5, 0.35, 1.05), (0.5, 0.55, 1.3))], txt('UM SEGREDO', y=.85)),
 pl('Quando ele some', 'D', [P('u18b', (0.5, 0.5, 1.35), (0.5, 0.5, 1.05)), P('u21', (0.6, 0.45, 1.0), (0.55, 0.4, 1.25))], txt('TUDO VOLTA', .5, .83, 110, CIA, 2.2), ono('PUF!', .2, .2, .6, BRA, 100)),
 pl('A experiência e o cansaço', 'D', [P('u18a', (.35,.6,1.2), (.4,.5,1.4)), P('u22a', (.5,.45,1.0), (.5,.45,1.25))], txt('EXPERIÊNCIA', .25, .85, 66, CIA, .1), txt('+ CANSAÇO', .74, .85, 66, AMA, 1.0)),
 pl('Foi o Kakashi', 'F', [P('u20', (.5,.55,1.0), (.5,.35,1.4))], txt('KAKASHI PERCEBEU', y=.87, tam=60, cor=BRA, em=.3)),
 pl('Se o Naruto faz cem', 'F', [P('u18b~', (0.5, 0.5, 1.04), (0.5, 0.5, 1.2))], fx='clones'),
 pl('Um treino de semanas', 'D', [P('u20', (0.2, 0.65, 1.7), (0.4, 0.65, 1.7)), P('u20', (0.8, 0.65, 1.7), (0.6, 0.65, 1.5))], txt('SEMANAS VIRAM 1 TARDE', y=.83, tam=86, em=.5), ono('VUUSH!', .8, .18, .2, CIA, 100), speed=True),
 pl('Lembra do Rasengan', 'D', [P('u03', (.5,.35,1.05), (.5,.5,1.2)), P('u21', (.55,.5,1.0), (.6,.4,1.25))], fx='versus'),
 pl('Não era burrice', 'Dl', [P('u21', (0.6, 0.5, 1.05), (0.65, 0.5, 1.35)), P('u02', (0.5, 0.5, 1.0), (0.5, 0.4, 1.1))], txt('NÃO ERA BURRICE', .35, .85, 82, AMA, .1), txt('OUTRO TIPO DE CABEÇA', .35, .14, 62, CIA, 1.4)),
 pl('E no Modo Sábio', 'H', [P('u22a', (.5,.45,1.0), (.5,.45,1.3)), P('u22b', (.5,.45,1.25), (.5,.38,1.05))], txt('MODO SÁBIO', .5, .5, 100, AMA, .5), shake=.5, passo=.9),
 pl('Então o Naruto não aprende devagar', 'F', [P('u20', (0.5, 0.65, 1.5), (0.5, 0.5, 1.0))], txt('APRENDE POR VOLUME', y=.85, em=1.7)),
 pl('Enquanto o Sasuke copia', 'D', [P('u07b', (0.42, 0.4, 1.5), (0.4, 0.36, 2.2)), P('u18b', (0.5, 0.5, 1.35), (0.5, 0.7, 1.1))], txt('OLHOS', .24, .85, 100, CIA, .8), txt('TEIMOSIA x100', .74, .85, 72, LAR, 2.4), passo=1.8),
 pl('E isso só funciona', 'F', [P('u22a', (0.5, 0.5, 1.0), (0.5, 0.45, 1.35))], txt('CHAKRA ABSURDO', y=.87, cor=BRA, em=1.5), txt('UZUMAKI + KURAMA', y=.13, tam=70, em=3.2), shake=1.5),
 pl('Ou seja', 'Dl', [P('u02', (.5,.55,1.1), (.5,.35,1.3)), P('u04', (.47,.4,1.5), (.47,.42,1.2))], txt('NÃO ERA DEFEITO', .36, .85, 74, BRA, .8)),
 pl('Era o motor', 'F', [P('u21', (.5,.5,1.0), (.65,.55,1.4))], txt('ERA O MOTOR', y=.83, tam=130, em=.05), ono('GOOO!', .2, .2, .15, CIA, 110), speed=True, shake=.1),
 pl('Ele nunca conseguiu', 'T', [P('u20', (0.5, 0.5, 1.1), (0.55, 0.55, 1.35)), P('u09', (0.65, 0.45, 1.2), (0.68, 0.4, 1.45)), P('u18a', (0.5, 0.5, 1.1), (0.5, 0.45, 1.35))], txt('UM JEITO SÓ DELE', .32, .86, 66, AMA, 3.2), passo=1.0),
 pl('Beleza mas e se', 'F', [P('u10a', (0.35, 0.4, 1.0), (0.6, 0.4, 1.3))], txt('E TEM RESPOSTA', y=.86, cor=BRA, em=1.2)),
 pl('o próprio Kishimoto respondeu', 'D', [P('u10a', (0.5, 0.4, 1.1), (0.45, 0.4, 1.35)), P('u22b', (0.5, 0.45, 1.05), (0.5, 0.4, 1.25))], txt('O FILHO DO NARUTO', y=.86, em=1.6), txt('A RESPOSTA DO KISHIMOTO', y=.13, tam=62, cor=CIA, em=.1)),
 # ato 3 (tom frio)
 pl('O Boruto é exatamente', 'F', [P('u02~', (0.5, 0.5, 1.04), (0.5, 0.5, 1.2))], txt('BORUTO', y=.46, tam=200, cor=CIA), txt('O "E SE" DE VERDADE', y=.78, tam=72, cor=BRA, em=1.2), frio=True),
 pl('Talentoso Aprende rápido', 'C', [P('u22b', (0.35, 0.45, 1.1), (0.35, 0.4, 1.3)), P('u18a', (0.5, 0.55, 1.1), (0.5, 0.45, 1.35)), P('u21', (0.7, 0.5, 1.1), (0.7, 0.5, 1.35))], txt('TALENTO', .16, .87, 56, AMA, .1), txt('CLONES', .49, .87, 56, AMA, 1.8), txt('RASENGAN', .83, .87, 56, AMA, 3.4), passo=1.7, frio=True),
 pl('Ele tem tudo', 'D', [P('u04', (0.47, 0.42, 1.2), (0.47, 0.4, 1.5)), P('u01', (0.45, 0.6, 1.05), (0.45, 0.5, 1.25))], txt('TUDO QUE O PAI NÃO TEVE', y=.86, tam=70, cor=BRA, em=.4), frio=True),
 pl('E o que ele faz', 'F', [P('u12c~', (0.5, 0.5, 1.04), (0.5, 0.5, 1.2))], txt('A LUVA\nCIENTÍFICA', y=.5, tam=140, em=2.0), ono('CLICK!', .8, .18, 2.4, CIA, 110), shake=2.4, frio=True),
 pl('Ele não queria ficar forte', 'F', [P('u07a~', (0.5, 0.5, 1.04), (0.5, 0.5, 1.2))], txt('NÃO QUERIA FICAR FORTE.', y=.36, tam=76, cor=BRA, em=.2), txt('QUERIA PARECER FORTE', y=.66, tam=96, em=1.8), frio=True),
 pl('E quem desclassifica', 'F', [P('u22b', (0.5, 0.5, 1.0), (0.45, 0.4, 1.3))], txt('DESCLASSIFICADO', y=.85, em=1.4), frio=True, shake=1.4),
 pl('O Naruto O cara', 'Dl', [P('u22b', (0.4, 0.45, 1.05), (0.4, 0.4, 1.3)), P('u04', (0.47, 0.4, 1.4), (0.47, 0.4, 1.7))], txt('O NARUTO.', .33, .84, 110, LAR, .05), ono('DON!', .8, .2, .1), shake=.1),
 pl('o atalho cobra caro', 'Dr', [P('u14', (0.5, 0.4, 1.05), (0.5, 0.35, 1.15)), P('u14', (0.8, 0.38, 1.9), (0.79, 0.36, 1.5))], txt('O ATALHO COBRA CARO', .66, .85, 70)),
 pl('Aí fecha o círculo', 'F', [P('u18a~', (0.5, 0.5, 1.04), (0.5, 0.5, 1.2))], txt('LEMBRA DO ITACHI?', y=.5, tam=130, cor=CIA, em=1.0)),
 pl('Quando ele encontra', 'Dr', [P('u22b', (0.35, 0.45, 1.1), (0.4, 0.4, 1.3)), P('u10a~', (0.5, 0.5, 1.04), (0.5, 0.5, 1.2))], txt('NÃO CARREGUE\nTUDO SOZINHO', .66, .5, 84, AMA, 4.0)),
 pl('E ainda deixa', 'F', [P('u22a~', (0.5, 0.5, 1.04), (0.5, 0.5, 1.2))], txt('O CORVO\nDE SHISUI', y=.5, tam=140, cor=CIA, em=1.4)),
 pl('O maior gênio dos Uchiha', 'F', [P('u01', (0.5, 0.3, 1.0), (0.45, 0.62, 1.1))], txt('APOSTOU NO ÚLTIMO', y=.86, em=1.6)),
 # fechamento
 pl('Então resumindo', 'F', [P('u10a', (0.4, 0.4, 1.0), (0.6, 0.4, 1.25))], txt('MAIS FORTE, MAIS CEDO', y=.84, tam=70, cor=BRA, em=2.5)),
 pl('Mas talvez nunca', 'C', [P('u12a', (0.5, 0.2, 1.05), (0.5, 0.25, 1.2)), P('u04', (0.45, 0.4, 1.2), (0.47, 0.4, 1.4)), P('u07b', (0.45, 0.5, 1.05), (0.45, 0.45, 1.3))], txt('SEM IRUKA', .16, .87, 56, BRA, 2.6), txt('SEM JIRAIYA', .49, .87, 56, BRA, 3.9), txt('SEM SASUKE', .83, .87, 56, BRA, 5.2), passo=1.3),
 pl('O Naruto já era um gênio Só que', 'Dl', [P('u01', (.35,.52,1.15), (.4,.6,1.3)), P('u01', (.5,.45,1.0), (.45,.55,1.08))], txt('NÃO ERA APRENDER RÁPIDO', .36, .86, 62, BRA, 2.0)),
 pl('Era nunca parar de tentar', 'F', [P('u21', (.5,.5,1.35), (.55,.45,1.05))], txt('NUNCA PARAR\nDE TENTAR', y=.72, tam=118, em=.05), speed=True, shake=.1),
 pl('E aí você trocaria', 'D', [P('u22b', (0.35, 0.45, 1.05), (0.35, 0.4, 1.3)), P('u21', (0.65, 0.5, 1.05), (0.65, 0.45, 1.3))], txt('VOCÊ TROCARIA?', y=.82, tam=110)),
 pl('Me conta aí embaixo', 'F', [P('u02', (0.5, 0.45, 1.2), (0.5, 0.25, 1.0))], txt('COMENTA AÍ', y=.8, tam=130)),
 pl('Se você curte pensar', 'F', [P('u01~', (0.5, 0.5, 1.04), (0.5, 0.5, 1.2))], fx='fim'),
]

# ---------- linha do tempo ----------
FIMV = T['blocos'][-1]['fim'] + 4.0
i0 = 0
for p in PL:
    p['t0'], i = quando(p['a'], i0); i0 = i + 1
    p['t0'] = max(0, p['t0'] - .12)
PL[0]['t0'] = 0
VIR = next(p for p in PL if p.get('virada'))
bk = next(b for b in T['blocos'] if b['texto'].startswith('Mas espera'))
VIR['t0'] = bk['ini'] - .55
for a, b in zip(PL, PL[1:]): a['t1'] = b['t0']
PL[-1]['t1'] = FIMV
t_it = [p for p in PL if p['a'] == 'O Itachi termina'][0]
TL.extend([(i, f, quando(q)[0]) for i, f, q in [('7', 'ACADEMIA', 'com sete anos'), ('8', 'SHARINGAN', 'com oito'), ('10', 'CHUNIN', 'com dez'), ('13', 'CAPITÃO ANBU', 'Com treze')]])
FX['linha'] = lambda t, u, d: fx_linha(t, u, d, lambda v: max([.0] + [(.06 + .24 * i) / .84 + .05 for i, m in enumerate(TL) if v + d[0] >= m[2]]))

def quadro(t):
    p = PL[0]
    for q in PL:
        if q['t0'] <= t: p = q
        else: break
    u = t - p['t0']; dur = p['t1'] - p['t0']; prog = min(1, u / max(dur, .1))
    if p.get('virada'):
        te = bk['ini']
        tela = Image.new('RGB', (W, H), (0, 0, 0))
        if t >= te:
            v = t - te
            por(tela, selo('MAS ESPERA.', 150, BRA), .5, .5, v)
            if v < .35: tela = Image.blend(tela, Image.new('RGB', (W, H), BRA), 1 - v / .35)
        return tela
    shake = 0
    for em in ([p['shake']] if 'shake' in p else []):
        v = u - em
        if 0 <= v < .45: shake = (1 - v / .45) * .03
    tx = math.sin(u * 83) * shake; ty = math.cos(u * 67) * shake
    n = len(p['ps']); lay = p['lay']
    tela = Image.new('RGB', (W, H), MAR)
    passo = p.get('passo', .28)
    if n > 1 and u < passo * (n - 1) + .35:
        k, a, b = p['ps'][0]
        tela = escurecer(recorte(k, W // 4, H // 4, a).filter(ImageFilter.GaussianBlur(5)).resize((W, H)), .45)
    for i, (k, a, b) in enumerate(p['ps']):
        v = u - i * passo
        if v < 0: continue
        (x, y, w, h), m, borda = mascara(lay, i)
        e = prog
        cam = tuple(a[j] + (b[j] - a[j]) * e for j in range(3))
        if u < .2: cam = (cam[0], cam[1], cam[2] * (1 + .09 * (1 - ease(u / .2))))
        if dur > 7: cam = (cam[0] + .008 * math.sin(u * .9 + i), cam[1], cam[2])
        bloco = recorte(k, w, h, cam, tx, ty)
        if lay != 'F': bloco.paste(borda, (0, 0), borda)
        dx = dy = 0
        if i and v < .3:
            r = 1 - ease(v / .3); ex, ey = ENT[i % 3]; dx, dy = int(ex * r * w), int(ey * r * h)
        tela.paste(bloco, (x + dx, y + dy), m)
    if p.get('frio'):
        r, g, b_ = tela.split()
        tela = Image.merge('RGB', (r.point(lambda v: int(v * .84)), g.point(lambda v: int(v * .98)), b_.point(lambda v: min(255, int(v * 1.12 + 6)))))
    tela.paste(vinheta(), (0, 0), vinheta())
    if p.get('speed'):
        ln = linhas(int(t * 12) % 4); tela.paste(ln, (0, 0), ln)
    if p.get('fx'): tela = FX[p['fx']](tela, u, (p['t0'], p['t1']))
    for o in p['tx']:
        v = u - min(o['em'], max(0, dur - .9))
        if v < 0: continue
        s = selo(o['s'], o['tam'], o['cor'], 'Anton.ttf', .94 if o['x'] == .5 else min(.94, 2 * min(o['x'], 1 - o['x'])), o['ang'])
        if o.get('ono'):
            if v > 1.4: continue
            por(tela, s, o['x'] + .004 * math.sin(v * 60), o['y'] + .004 * math.cos(v * 47), v)
        else:
            por(tela, s, o['x'], o['y'] + .004 * math.sin(v * 2.2), v)
    if p.get('burn'):
        r = (u - (dur - p['burn'])) / p['burn']
        if r > 0: tela = queimar(tela, r)
    if u < .09 and (p.get('speed') or p.get('shake') is not None):
        tela = Image.blend(tela, Image.new('RGB', (W, H), BRA), .6 * (1 - u / .09))
    if t < .25: tela = Image.blend(Image.new('RGB', (W, H), (0, 0, 0)), tela, .35 + .65 * t / .25)
    return tela

# ---------- áudio ----------
def baixar(nome):
    dest = f'/tmp/musica_{nome.replace(" ", "_")}.mp3'
    if not os.path.exists(dest):
        urllib.request.urlretrieve('https://incompetech.com/music/royalty-free/mp3-royaltyfree/' + nome.replace(' ', '%20') + '.mp3', dest)
    return dest
MUSICAS = ['Volatile Reaction', 'Movement Proposition']

def audio(saida):
    corte = VIR['t0']; volta = bk['palavras'][1][0] + bk['palavras'][1][1] + .15; fala_fim = T['blocos'][-1]['fim']
    a, b = baixar(MUSICAS[0]), baixar(MUSICAS[1])
    d2 = FIMV - volta
    fc = (f'[0:a]loudnorm=I=-15:TP=-1.5:LRA=11,aresample=48000,apad,atrim=0:{FIMV},asplit[v][vk];'
          f'[1:a]aresample=48000,loudnorm=I=-33:TP=-8:LRA=7,aresample=48000,atrim=0:{corte},afade=t=in:d=0.3,afade=t=out:st={corte - .04}:d=0.04[m1];'
          f'[2:a]aresample=48000,loudnorm=I=-32:TP=-8:LRA=7,aresample=48000,atrim=0:{d2},afade=t=in:d=0.15,afade=t=out:st={fala_fim - volta + .6}:d=2.2,adelay={int(volta * 1000)}:all=1[m2];'
          f'[m1][m2]amix=inputs=2:normalize=0:duration=longest[m];'
          f'[m][vk]sidechaincompress=threshold=0.06:ratio=2:attack=20:release=350[md];'
          f'[v][md]amix=inputs=2:normalize=0:duration=first,alimiter=limit=0.95[o]')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', os.path.join(AQUI, 'narracao.mp3'), '-stream_loop', '-1', '-i', a,
                    '-stream_loop', '-1', '-i', b, '-filter_complex', fc, '-map', '[o]', '-ac', '2', '-ar', '48000', '-t', str(FIMV), saida], check=True)

def parte(args):
    k, ini, fim = args
    vb = ['-crf', '21', '-maxrate', '1550k', '-bufsize', '4M'] if MODO == 'final' else ['-crf', '24', '-maxrate', '820k', '-bufsize', '2M']
    out = f'/tmp/parte_{MODO}_{k:02d}.mp4'
    ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                           '-c:v', 'libx264', '-preset', 'medium', '-threads', '2', *vb, '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
    for n in range(ini, fim):
        ff.stdin.write(quadro(n / FPS).tobytes())
    ff.stdin.close(); assert ff.wait() == 0
    print('parte', k, 'ok', flush=True); return out

if __name__ == '__main__':
    if MODO == 'planos':
        for p in PL: print(f"{p['t0']:7.1f} {p['t1'] - p['t0']:5.1f} {p['lay']:3} {p['a']}")
    elif MODO == 'frames':
        os.makedirs(sys.argv[2], exist_ok=True)
        ts = [float(x) for x in sys.argv[3:]] or [p['t0'] + (p['t1'] - p['t0']) * .85 for p in PL]
        for i, t in enumerate(ts): quadro(t).save(f'{sys.argv[2]}/f{i:03d}_{int(t):03d}s.jpg', quality=85)
    else:
        saida = sys.argv[2] if len(sys.argv) > 2 else os.path.join(AQUI, 'preview.mp4')
        os.makedirs(os.path.dirname(os.path.abspath(saida)), exist_ok=True)
        N = int(FIMV * FPS); n = 12
        cortes = [(k, N * k // n, N * (k + 1) // n) for k in range(n)]
        with mp.Pool(2) as pool: partes = pool.map(parte, cortes, chunksize=1)
        lst = f'/tmp/lista_{MODO}.txt'; open(lst, 'w').write(''.join(f"file '{p}'\n" for p in partes))
        audio('/tmp/audio.wav')
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', lst, '-i', '/tmp/audio.wav', '-c:v', 'copy',
                        '-c:a', 'aac', '-b:a', '160k' if MODO == 'final' else '128k', '-shortest', '-movflags', '+faststart', saida], check=True)
        print('pronto', saida, os.path.getsize(saida) / 1e6, 'MB', FIMV, 's')
