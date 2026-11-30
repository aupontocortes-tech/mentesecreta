"""Narração do vídeo: gera por parágrafo (pt-BR-AntonioNeural +8%), corta pausas longas e grava tempos por palavra.
Uso (da raiz do repo): python3 naruto/producao/<id>/voz.py"""
import asyncio, json, os, re, subprocess, ssl
import numpy as np, edge_tts, edge_tts.communicate as C
AQUI = os.path.dirname(os.path.abspath(__file__)); ID = os.path.basename(AQUI)
CA = os.environ.get('SSL_CERT_FILE') or '/root/.ccr/ca-bundle.crt'
if os.path.exists(CA): C.SSL_CTX.load_verify_locations(CA)
SR = 48000
FON = [('Itachi','Itátchi'),('Sasuke','Sáskê'),('Chidori','tchidôri'),('Rasengan','rassêngan'),('Shisui','Xíssui'),
 ('Kishimoto','Quiximôto'),('Uzumaki','Uzumáqui'),('chunin','tchúnin'),('Rendan','Rêndan'),('Kakashi','Cacáchi'),
 ('Jiraiya','Jiráia'),('Sharingan','Charíngan'),('Hokages','Rocágues'),('Hokage','Rocágue'),('Uchiha','Uchirra'),
 ('ANBU','Ambú'),('Mizuki','Mizúqui'),('Iruka','Irúca'),('Rock Lee','Róqui Li'),('Lee','Li'),('Neji','Nêdji'),
 ('Gaara','Gaára'),('Shippuden','Chipúden'),('jutsu','djútsu')]
def fala(t):
    for a, b in FON: t = re.sub(r'\b%s\b' % a, b, t)
    return t.replace('"', '')

def blocos():
    d = json.load(open(os.path.join(AQUI, '..', ID + '.json')))
    ps = [p.strip() for p in d['roteiro'].split('\n') if p.strip()]
    out = []   # (texto, pausa antes em s)
    for p in ps:
        partes = [p]
        for marca in ['O Naruto. O cara', 'Era nunca parar de tentar']:
            novo = []
            for x in partes:
                i = x.find(marca)
                novo += [x[:i].strip(), x[i:]] if i > 0 else [x]
            partes = novo
        for k, x in enumerate(partes):
            pausa = 0.62 if k == 0 else 0.7
            if x.startswith('Mas espera'): pausa = 1.2   # virada: respiro + 0,5 s de silêncio total
            if x.startswith('E se ele aprendesse'): pausa = 0.85
            out.append((x, pausa))
    return out

async def tts(texto, mp3):
    for t in range(5):
        try:
            com = edge_tts.Communicate(fala(texto), 'pt-BR-AntonioNeural', rate='+8%', pitch='+0Hz',
                                       boundary='WordBoundary', proxy=os.environ.get('HTTPS_PROXY'))
            palavras = []
            with open(mp3, 'wb') as f:
                async for c in com.stream():
                    if c['type'] == 'audio': f.write(c['data'])
                    elif c['type'] == 'WordBoundary':
                        palavras.append([c['offset'] / 1e7, c['duration'] / 1e7, c['text']])
            return palavras
        except Exception as e:
            print('tts falhou', e); await asyncio.sleep(5 * (t + 1))
    raise SystemExit('sem voz')

def pcm(path):
    r = subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-f', 's16le', '-ac', '1', '-ar', str(SR), '-'], capture_output=True, check=True)
    return np.frombuffer(r.stdout, np.int16).astype(np.float32) / 32768

def enxugar(a, palavras, maxpausa=0.56):
    """corta silêncio das pontas e encurta pausas internas longas, ajustando os tempos"""
    h = SR // 100
    n = len(a) // h
    rms = np.sqrt((a[:n * h].reshape(n, h) ** 2).mean(1))
    voz = rms > 0.008
    idx = np.where(voz)[0]
    ini, fim = max(idx[0] - 3, 0), min(idx[-1] + 8, n)
    manter = np.zeros(n, bool); manter[ini:fim] = True
    i = ini
    while i < fim:
        if not voz[i]:
            j = i
            while j < fim and not voz[j]: j += 1
            L = j - i; M = int(maxpausa * 100)
            if L > M: manter[i + M // 2:j - (M - M // 2)] = False
            i = j
        else: i += 1
    acum = np.concatenate([[0], np.cumsum(manter)]) / 100
    novo = a[:n * h].reshape(n, h)[manter].ravel()
    pals = [[float(acum[min(int(o * 100), n)]), d, t] for o, d, t in palavras]
    return novo, pals

async def main():
    trilha, tempos, t = [], [], 0.0
    os.makedirs('/tmp/voz_' + ID, exist_ok=True)
    for k, (texto, pausa) in enumerate(blocos()):
        mp3 = f'/tmp/voz_{ID}/{k:02d}.mp3'
        pals = await tts(texto, mp3)
        a, pals = enxugar(pcm(mp3), pals)
        if k == 0: pausa = 0.15
        trilha.append(np.zeros(int(pausa * SR), np.float32)); t += pausa
        tempos.append({'k': k, 'ini': round(t, 3), 'fim': round(t + len(a) / SR, 3), 'texto': texto,
                       'palavras': [[round(t + o, 3), round(d, 3), w] for o, d, w in pals]})
        trilha.append(a); t += len(a) / SR
        print(k, round(tempos[-1]['ini'], 1), texto[:50], flush=True)
    trilha.append(np.zeros(SR, np.float32))
    x = np.concatenate(trilha)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ac', '1', '-ar', str(SR), '-i', '-',
                    '-c:a', 'libmp3lame', '-b:a', '128k', os.path.join(AQUI, 'narracao.mp3')], input=x.astype(np.float32).tobytes(), check=True)
    json.dump({'dur': len(x) / SR, 'blocos': tempos}, open(os.path.join(AQUI, 'tempos.json'), 'w'), ensure_ascii=False)
    nw = sum(len(b['texto'].split()) for b in tempos)
    print('duração', len(x) / SR, 'palavras', nw, 'ppm', nw / (len(x) / SR) * 60)
asyncio.run(main())
