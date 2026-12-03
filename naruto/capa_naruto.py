"""Troca só a capa de um vídeo já enviado. Uso: python3 naruto/capa_naruto.py NN_slug
Lê o video_id em naruto/publicados/NN_slug.json e a capa em naruto/videos/NN_slug/capa.jpg."""
import os, sys, json
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload
from google.auth.transport.requests import Request
N = sys.argv[1]
if not N.replace('_', '').replace('-', '').isalnum(): sys.exit('nome inválido')
vid = json.load(open(os.path.join('naruto', 'publicados', N + '.json')))['video_id']
capa = os.path.join('naruto', 'videos', N, 'capa.jpg')
c = Credentials.from_authorized_user_info(json.loads(os.environ['YT_TOKEN_JSON']))
if not c.valid: c.refresh(Request())
yt = build('youtube', 'v3', credentials=c)
yt.thumbnails().set(videoId=vid, media_body=MediaFileUpload(capa, mimetype='image/jpeg')).execute()
print('capa ok', vid)
