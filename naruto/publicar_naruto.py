"""Publica um vídeo longo do canal Análise Shinobi (mesmo canal do antigo Mente Secreta).
Uso: python3 naruto/publicar_naruto.py NN_slug
Espera: naruto/videos/NN_slug/video.mp4, meta.json (titulo, descricao, tags), capa.jpg
Chave: Secret YT_TOKEN_JSON. Grava naruto/publicados/NN_slug.json com o video_id."""
import os, sys, json, shutil
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload
from google.auth.transport.requests import Request

N = sys.argv[1]
if not N.replace('_', '').replace('-', '').isalnum(): sys.exit('nome inválido')
D = os.path.join('naruto', 'videos', N)
mp4, meta, capa = os.path.join(D, 'video.mp4'), os.path.join(D, 'meta.json'), os.path.join(D, 'capa.jpg')
for f in (mp4, meta):
    if not os.path.exists(f): sys.exit('ERRO: falta ' + f)

c = Credentials.from_authorized_user_info(json.loads(os.environ['YT_TOKEN_JSON']))
if not c.valid: c.refresh(Request())
yt = build('youtube', 'v3', credentials=c)
me = yt.channels().list(part='snippet', mine=True).execute()['items'][0]
ESPERADO = os.environ.get('MS_CHANNEL_ID', '').strip() or 'UCyR9GXiWtZCoHhvhrJZoUzQ'
if me['id'] != ESPERADO: sys.exit('ERRO: a chave não é do canal Análise Shinobi (' + me['snippet']['title'] + ')')

r = json.load(open(meta, encoding='utf-8'))
if not r.get('titulo') or not r.get('descricao'): sys.exit('ERRO: meta.json sem titulo/descricao')
body = {'snippet': {'title': r['titulo'][:100], 'description': r['descricao'][:4900], 'tags': r.get('tags', []),
                    'categoryId': '24', 'defaultLanguage': 'pt-BR', 'defaultAudioLanguage': 'pt-BR'},
        'status': {'privacyStatus': 'public', 'selfDeclaredMadeForKids': False, 'containsSyntheticMedia': bool(r.get('sintetico'))}}
if r.get('publicarEm'): body['status'].update(privacyStatus='private', publishAt=r['publicarEm'])
v = yt.videos().insert(part='snippet,status', body=body, media_body=MediaFileUpload(mp4, chunksize=-1, resumable=True)).execute()
print('VIDEO_ID=' + v['id'])
if os.path.exists(capa):
    try:
        yt.thumbnails().set(videoId=v['id'], media_body=MediaFileUpload(capa, mimetype='image/jpeg')).execute(); print('capa ok')
    except Exception as e:
        print('AVISO: capa não enviada:', str(e)[:200])
os.makedirs(os.path.join('naruto', 'publicados'), exist_ok=True)
json.dump({'titulo': r['titulo'], 'video_id': v['id'], 'link': 'https://youtu.be/' + v['id'], 'estado': 'agendado' if r.get('publicarEm') else 'publicado', 'publicarEm': r.get('publicarEm', '')},
          open(os.path.join('naruto', 'publicados', N + '.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
shutil.rmtree(D)
