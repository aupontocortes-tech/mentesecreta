"""Publica Shorts agendados do Análise Shinobi. Uso: python3 naruto/publicar_short.py [id]   (sem id = só os que já passaram do horário)
Cada short: naruto/shorts/NN/short.mp4 + meta.json (titulo, descricao, tags, publicarEm ISO, estado)."""
import os, sys, json, glob, datetime
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload
from google.auth.transport.requests import Request

alvo = sys.argv[1] if len(sys.argv) > 1 and sys.argv[1] else None
agora = datetime.datetime.now(datetime.timezone.utc)
pend = []
for mf in sorted(glob.glob('naruto/shorts/*/meta.json')):
    d = os.path.dirname(mf); m = json.load(open(mf, encoding='utf-8'))
    if m.get('estado') not in (('agendado', 'manual') if alvo else ('agendado',)): continue   # 'manual' só sai pelo botão do app
    if alvo:
        if os.path.basename(d) != alvo: continue
    elif datetime.datetime.fromisoformat(m['publicarEm']) > agora: continue
    pend.append((d, mf, m))
if not pend: print('nada a publicar'); sys.exit(0)
if not alvo: pend = pend[:1]   # no máximo 1 por rodada
c = Credentials.from_authorized_user_info(json.loads(os.environ['YT_TOKEN_JSON']))
if not c.valid: c.refresh(Request())
yt = build('youtube', 'v3', credentials=c)
me = yt.channels().list(part='snippet', mine=True).execute()['items'][0]
ESPERADO = os.environ.get('MS_CHANNEL_ID', '').strip() or 'UCyR9GXiWtZCoHhvhrJZoUzQ'
if me['id'] != ESPERADO: sys.exit('ERRO: a chave não é do canal Análise Shinobi')
for d, mf, m in pend:
    body = {'snippet': {'title': m['titulo'][:100], 'description': m['descricao'][:4900], 'tags': m.get('tags', []), 'categoryId': '24',
                        'defaultLanguage': 'pt-BR', 'defaultAudioLanguage': 'pt-BR'},
            'status': {'privacyStatus': 'public', 'selfDeclaredMadeForKids': False, 'containsSyntheticMedia': bool(m.get('sintetico'))}}
    v = yt.videos().insert(part='snippet,status', body=body, media_body=MediaFileUpload(os.path.join(d, 'short.mp4'), chunksize=-1, resumable=True)).execute()
    capa = os.path.join(d, 'capa.jpg')
    if os.path.exists(capa):
        try: yt.thumbnails().set(videoId=v['id'], media_body=MediaFileUpload(capa, mimetype='image/jpeg')).execute(); print('capa ok')
        except Exception as e: print('AVISO: capa não enviada:', str(e)[:200])
    m['estado'] = 'publicado'; m['video_id'] = v['id']; m['link'] = 'https://youtube.com/shorts/' + v['id']
    json.dump(m, open(mf, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('PUBLICADO', d, v['id'])
