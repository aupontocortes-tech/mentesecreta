"""Adiciona título/descrição em outro idioma (localizations) a um vídeo. Uso: python3 naruto/localizar.py arquivo.json
JSON: {"video_id": "...", "idioma": "en", "titulo": "...", "descricao": "..."}"""
import os, sys, json
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build
from google.auth.transport.requests import Request
L = json.load(open(sys.argv[1], encoding='utf-8'))
c = Credentials.from_authorized_user_info(json.loads(os.environ['YT_TOKEN_JSON']))
if not c.valid: c.refresh(Request())
yt = build('youtube', 'v3', credentials=c)
v = yt.videos().list(part='snippet,localizations', id=L['video_id']).execute()['items'][0]
sn = v['snippet']; loc = v.get('localizations', {})
if not sn.get('defaultLanguage'): sn['defaultLanguage'] = 'pt-BR'
loc[L['idioma']] = {'title': L['titulo'][:100], 'description': L['descricao'][:5000]}
body = {'id': L['video_id'], 'snippet': {k: sn[k] for k in ('title', 'description', 'categoryId', 'tags', 'defaultLanguage') if k in sn}, 'localizations': loc}
yt.videos().update(part='snippet,localizations', body=body).execute()
print('ok', L['video_id'], L['idioma'])
