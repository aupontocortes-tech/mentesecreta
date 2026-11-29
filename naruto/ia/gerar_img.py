"""Gera UMA imagem de IA 1920x1080 para vídeos longos do Nunca Visto (uso raro: só onde não existe foto/vídeo real).
Uso: python3 gerar_img.py "descrição em inglês" saida.jpg [seed]
Ordem: Cloudflare FLUX (Secrets CF_API_TOKEN e CF_ACCOUNT_ID; grátis ~150/dia) -> Pollinations (sem conta, mais lento)."""
import sys, os, re, io, json, time, base64, urllib.parse, urllib.request
from PIL import Image, ImageFilter
ESTILO = ('photorealistic documentary photograph, natural lighting, accurate anatomy, high detail, '
          'cinematic, no text, no watermark, no logo')
if os.environ.get('ESTILO_CARTUM'): ESTILO = 'classic 1940s theatrical cartoon style, bold black outlines, flat vivid colors, expressive character, no text, no watermark, no logo'
if os.environ.get('ESTILO_CUSTOM'): ESTILO = os.environ['ESTILO_CUSTOM']
UA = 'Mozilla/5.0 (NuncaVistoBot/1.0; github.com/aupontocortes-tech)'

def ajustar(im, destino, cortar_marca):
    im = im.convert('RGB')
    if min(im.size) < 300: raise ValueError('imagem pequena')
    if cortar_marca: im = im.crop((0, 0, im.width, int(im.height * .94)))
    im = im.resize((1920, int(1920 * im.height / im.width)), Image.LANCZOS)
    if im.height < 1080:
        im = im.resize((int(1080 * im.width / im.height), 1080), Image.LANCZOS)
    x = (im.width - 1920) // 2; y = (im.height - 1080) // 2
    im = im.crop((x, y, x + 1920, y + 1080)).filter(ImageFilter.UnsharpMask(radius=2, percent=50, threshold=3))
    im.save(destino, quality=94); return True

def cloudflare(texto, destino):
    tok = os.environ.get('CF_API_TOKEN', '')
    tok = max(tok.replace('Authorization:', ' ').replace('Bearer', ' ').replace('"', ' ').split(), key=len, default='')
    m = re.search(r'[0-9a-f]{32}', os.environ.get('CF_ACCOUNT_ID', '')); conta = m.group(0) if m else ''
    if not (tok and conta): return False
    url = f'https://api.cloudflare.com/client/v4/accounts/{conta}/ai/run/@cf/black-forest-labs/flux-1-schnell'
    corpo = json.dumps({'prompt': texto, 'steps': 4}).encode()
    for _ in range(3):
        try:
            req = urllib.request.Request(url, data=corpo, headers={'Authorization': f'Bearer {tok}', 'Content-Type': 'application/json'})
            d = json.loads(urllib.request.urlopen(req, timeout=120).read())
            return ajustar(Image.open(io.BytesIO(base64.b64decode(d['result']['image']))), destino, False)
        except Exception as e:
            print('cloudflare falhou:', e); time.sleep(10)
    return False

def gerar(prompt, destino, seed=1):
    texto = f'{prompt}, {ESTILO}'
    if cloudflare(texto, destino): return 'cloudflare'
    url = 'https://image.pollinations.ai/prompt/' + urllib.parse.quote(texto) + '?' + urllib.parse.urlencode(
        {'width': 1344, 'height': 768, 'seed': seed, 'nologo': 'true'})
    for t in range(8):
        try:
            dados = urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': UA}), timeout=100).read()
            return 'pollinations' if ajustar(Image.open(io.BytesIO(dados)), destino, True) else None
        except Exception as e:
            print('pollinations falhou:', e); time.sleep(47 if '402' in str(e) else 12 + 3 * t)
    return None

if __name__ == '__main__':
    r = gerar(sys.argv[1], sys.argv[2], int(sys.argv[3]) if len(sys.argv) > 3 else 1)
    print(r or 'FALHOU'); sys.exit(0 if r else 1)
