import json, subprocess, math, random
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H, FPS = 1080, 1920, 30
SRC = '/tmp/w/src/'
FONT = '/tmp/w/fonts/Anton.ttf'
CY = 930            # centro vertical da imagem
BOX = (1080, 1100)  # caixa onde a imagem inteira cabe

# (inicio, fim, arquivo, zoom_ini, zoom_fim, foco_ini, foco_fim, inclina_graus)
SHOTS = [
 (0.00, 4.27, 'cena46_88765_1000627826.jpg', 1.00, 1.35, (0.5,0.5), (0.72,0.40), 0),
 (4.27, 5.77, 'cena45_32489_1000627683.png', 1.00, 1.28, (0.5,0.5), (0.80,0.72), 0),
 (5.77, 7.23, 'cena44_70078_1000627696.png', 1.00, 1.15, (0.5,0.5), (0.45,0.80), 0),
 (7.23, 8.73, 'cena44_4000_1000627697.png',  1.28, 1.00, (0.85,0.45), (0.5,0.5), 0),
 (8.73, 11.40,'anime_101.jpg',               1.00, 1.22, (0.5,0.5), (0.5,0.38), 0),
 (11.40,14.10,'cena49_5929_1000627828.jpg',  1.00, 1.30, (0.5,0.5), (0.30,0.68), 0),
 (14.10,18.00,'cena54_49459_1000627846.jpg', 1.00, 1.18, (0.5,0.5), (0.58,0.60), 0),
 (18.00,20.10,'cena49_36761_1000627837.jpg', 1.28, 1.00, (0.80,0.50), (0.5,0.5), 0),
 (20.10,22.17,'cena49_60965_1000627839.jpg', 1.00, 1.30, (0.5,0.5), (0.80,0.50), 0),
 (22.17,24.23,'cena49_44060_1000627267.jpg', 1.30, 1.00, (0.58,0.45), (0.5,0.5), 0),
 (24.23,25.63,'cena49_28890_1000627842.jpg', 1.00, 1.22, (0.5,0.5), (0.30,0.45), 0),
 (25.63,27.03,'cena50_94733_1000627844.jpg', 1.15, 1.00, (0.5,0.6), (0.5,0.5), -6),
 (27.03,28.43,'cena49_74229_1000627843.jpg', 1.00, 1.28, (0.5,0.5), (0.25,0.62), 0),
]
FLASH = [22.17, 24.23]
SHAKE = [(14.3, 14.8), (15.1, 17.5)]

KEYS = [
 (3.25, 4.30, ['EU USO', 'O PLANETA'], 'boruto'),
 (5.70, 7.10, ['PORTAL'], 'branco'),
 (15.0, 17.6, ['UZUHIKO!'], 'cyan'),
 (21.1, 22.5, ['SÓ ENCOSTA'], 'branco'),
 (22.85, 24.2, ['ROTAÇÃO DO', 'PLANETA'], 'amarelo'),
 (25.95, 27.0, ['O MUNDO', 'INCLINA'], 'amarelo'),
]

def ease(x):
    x = min(max(x, 0), 1); return x * x * (3 - 2 * x)

# ---------- legendas ----------
words = json.load(open('/tmp/w/s48/words.json'))
words = [[a, b, w] for a, b, w in words]
for w in words:
    if w[2].startswith('guji'): w[2] = 'gude,'
# grito do Boruto (não transcrito por causa da música)
words += [[14.30, 14.85, 'Rasengan'], [15.05, 17.55, 'Uzuhikooo!']]
words.sort()
def falante(t):
    return 'boruto' if t < 4.2 or 14.2 <= t < 17.8 else 'narrador'
groups = []; cur = []
for w in words:
    if cur and (len(cur) == 3 or falante(w[0]) != falante(cur[0][0]) or w[0] - cur[-1][1] > 0.6):
        groups.append(cur); cur = []
    cur.append(w)
    if w[2][-1] in ',.!?': groups.append(cur); cur = []
if cur: groups.append(cur)
for i, g in enumerate(groups):
    g_end = groups[i + 1][0][0] if i + 1 < len(groups) else g[-1][1] + 0.3
    g_end = min(g_end, g[-1][1] + 0.6)
    groups[i] = (g[0][0], g_end, g)

fcache = {}
def font(sz):
    if sz not in fcache: fcache[sz] = ImageFont.truetype(FONT, sz)
    return fcache[sz]

def draw_caption(img, t):
    for a, b, g in groups:
        if a <= t < b: break
    else:
        return
    d = ImageDraw.Draw(img)
    f = font(84)
    toks = [w[2].upper().strip(',.') for w in g]
    hi = (110, 225, 255) if falante(a) == 'boruto' else (255, 205, 40)
    sp = 22
    widths = [d.textlength(x, font=f) for x in toks]
    x = (W - (sum(widths) + sp * (len(toks) - 1))) / 2
    y = 1430
    cur_i = max([i for i, w in enumerate(g) if w[0] <= t] or [0])
    for i, ((ws, we, _), tok, wd) in enumerate(zip(g, toks, widths)):
        col = hi if i == cur_i else (255, 255, 255)
        d.text((x, y), tok, font=f, fill=col, stroke_width=8, stroke_fill=(0, 0, 0))
        x += wd + sp

def draw_key(img, t):
    for a, b, lines, st in KEYS:
        if a <= t < b: break
    else:
        return
    age = t - a
    sc = 1.0 + 0.35 * max(0, 1 - age / 0.15)
    alpha = min(1, age / 0.08, (b - t) / 0.15)
    layer = Image.new('RGBA', (W, 520), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    f = font(int(132 * sc))
    y = 60
    for i, ln in enumerate(lines):
        if st == 'cyan' or (st == 'boruto' and i == 1): col = (110, 225, 255)
        elif st == 'amarelo' and i == len(lines) - 1: col = (255, 170, 30)
        else: col = (255, 255, 255)
        tw = d.textlength(ln, font=f)
        d.text(((W - tw) / 2, y), ln, font=f, fill=col, stroke_width=10, stroke_fill=(0, 0, 0))
        y += int(150 * sc)
    if alpha < 1:
        a_ = np.array(layer); a_[..., 3] = (a_[..., 3] * alpha).astype(np.uint8); layer = Image.fromarray(a_)
    img.alpha_composite(layer, (0, 150))

# ---------- imagens ----------
prep = {}
def prepare(fn):
    im = Image.open(SRC + fn).convert('RGB')
    iw, ih = im.size
    fit = min(BOX[0] / iw, BOX[1] / ih)
    big = im.resize((int(iw * fit * 1.45), int(ih * fit * 1.45)), Image.LANCZOS)
    # fundo: mesma imagem cobrindo a tela, desfocada e escurecida
    cov = max(W / iw, H / ih) * 1.15
    bg = im.resize((int(iw * cov), int(ih * cov)), Image.LANCZOS).filter(ImageFilter.GaussianBlur(38))
    bg = Image.eval(bg, lambda v: int(v * 0.42))
    return dict(big=np.array(big), fit=fit, iw=iw, ih=ih, bg=np.array(bg))

def frame(t):
    for k, s in enumerate(SHOTS):
        if s[0] <= t < s[1] or k == len(SHOTS) - 1: break
    a, b, fn, z0, z1, f0, f1, tilt = s
    if fn not in prep: prep[fn] = prepare(fn)
    P = prep[fn]
    u = ease((t - a) / (b - a))
    z = z0 + (z1 - z0) * u
    fx = f0[0] + (f1[0] - f0[0]) * u; fy = f0[1] + (f1[1] - f0[1]) * u
    # fundo com zoom lento
    bg = P['bg']; bh, bw = bg.shape[:2]
    bz = 1 + 0.06 * ((t - a) / (b - a))
    M = np.array([[bz, 0, W / 2 - bz * bw / 2], [0, bz, H / 2 - bz * bh / 2]], np.float32)
    out = cv2.warpAffine(bg, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    # imagem inteira + câmera
    w0 = P['iw'] * P['fit']; h0 = P['ih'] * P['fit']
    ws, hs = w0 * z, h0 * z
    x0 = W / 2 - ws / 2 + (0.5 - fx) * (ws - w0)
    y0 = CY - hs / 2 + (0.5 - fy) * (hs - h0)
    if ws > W: x0 = min(0, max(W - ws, x0))
    dx = dy = 0
    for sa, sb in SHAKE:
        if sa <= t < sb:
            rnd = random.Random(int(t * 30)); dx = rnd.uniform(-9, 9); dy = rnd.uniform(-9, 9)
    big = P['big']; s_ = ws / big.shape[1]
    M = np.array([[s_, 0, x0 + dx], [0, s_, y0 + dy]], np.float32)
    if tilt:
        ang = tilt * u
        R = cv2.getRotationMatrix2D((W / 2, CY), ang, 1.0)
        M = (np.vstack([R, [0, 0, 1]]) @ np.vstack([M, [0, 0, 1]]))[:2].astype(np.float32)
    fg = cv2.warpAffine(big, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT)
    mask = cv2.warpAffine(np.full(big.shape[:2], 255, np.uint8), M, (W, H), flags=cv2.INTER_LINEAR)
    # sombra
    sh = cv2.GaussianBlur(mask, (0, 0), 18).astype(np.float32)[..., None] / 255 * 0.6
    out = (out * (1 - sh)).astype(np.uint8)
    m = mask.astype(np.float32)[..., None] / 255
    out = (fg * m + out * (1 - m)).astype(np.uint8)
    for fl in FLASH:
        if fl <= t < fl + 0.22:
            k_ = 0.75 * (1 - (t - fl) / 0.22)
            out = (out * (1 - k_) + 255 * k_).astype(np.uint8)
    img = Image.fromarray(out).convert('RGBA')
    draw_key(img, t)
    draw_caption(img, t)
    return np.array(img.convert('RGB'))

if __name__ == '__main__':
    import sys
    if len(sys.argv) > 1 and sys.argv[1] == 'test':
        for t in map(float, sys.argv[2:]):
            Image.fromarray(frame(t)).save(f'/tmp/w/out/t_{t:05.2f}.jpg', quality=85)
        sys.exit()
    dur = 28.43; n = int(dur * FPS)
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                          '-i', '/tmp/w/s48/audio.m4a', '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '19',
                          '-pix_fmt', 'yuv420p', '-c:a', 'copy', '-shortest', '-movflags', '+faststart', '/tmp/w/out/short.mp4'], stdin=subprocess.PIPE)
    for i in range(n):
        p.stdin.write(frame(i / FPS).tobytes())
    p.stdin.close(); p.wait()
    print('ok')
