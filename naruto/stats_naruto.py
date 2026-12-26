"""Puxa os números do canal Análise Shinobi e grava em naruto/stats/latest.json."""
import os, json, datetime
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build
from google.auth.transport.requests import Request
c = Credentials.from_authorized_user_info(json.loads(os.environ['YT_TOKEN_JSON']))
if not c.valid: c.refresh(Request())
yt = build('youtube', 'v3', credentials=c)
ch = yt.channels().list(part='snippet,statistics,contentDetails', mine=True).execute()['items'][0]
up = ch['contentDetails']['relatedPlaylists']['uploads']
ids, tok = [], None
while True:
    r = yt.playlistItems().list(part='contentDetails', playlistId=up, maxResults=50, pageToken=tok).execute()
    ids += [i['contentDetails']['videoId'] for i in r['items']]; tok = r.get('nextPageToken')
    if not tok: break
vids = []
for k in range(0, len(ids), 50):
    for v in yt.videos().list(part='snippet,statistics,contentDetails,status', id=','.join(ids[k:k+50])).execute()['items']:
        vids.append({'id': v['id'], 'titulo': v['snippet']['title'], 'publicado': v['snippet']['publishedAt'], 'duracao': v['contentDetails']['duration'],
                     'status': v['status']['privacyStatus'], 'publishAt': v['status'].get('publishAt', ''), **{x: int(v['statistics'].get(x, 0)) for x in ('viewCount', 'likeCount', 'commentCount')}})
out = {'quando': datetime.datetime.utcnow().isoformat() + 'Z', 'canal': ch['snippet']['title'], 'stats': ch['statistics'], 'videos': vids}
try:
    ya = build('youtubeAnalytics', 'v2', credentials=c)
    hoje = datetime.date.today().isoformat()
    a = ya.reports().query(ids='channel==MINE', startDate='2026-11-01', endDate=hoje, metrics='views,estimatedMinutesWatched,averageViewDuration,averageViewPercentage,subscribersGained,likes', dimensions='video', sort='-views', maxResults=50).execute()
    out['analytics'] = {'colunas': [h['name'] for h in a['columnHeaders']], 'linhas': a.get('rows', [])}
    t = ya.reports().query(ids='channel==MINE', startDate='2026-11-01', endDate=hoje, metrics='views', dimensions='insightTrafficSourceType', sort='-views').execute()
    out['trafego'] = t.get('rows', [])
except Exception as e:
    out['analytics_erro'] = str(e)[:300]
try:
    cm = yt.commentThreads().list(part='snippet,replies', allThreadsRelatedToChannelId=ch['id'], maxResults=50, order='time', textFormat='plainText').execute()
    out['comentarios'] = [{'video': i['snippet'].get('videoId'), 'autor': (s := i['snippet']['topLevelComment']['snippet'])['authorDisplayName'], 'texto': s['textDisplay'], 'quando': s['publishedAt'],
                           'respostas': [r['snippet']['textDisplay'] for r in i.get('replies', {}).get('comments', [])]} for i in cm.get('items', [])]
except Exception as e:
    out['comentarios_erro'] = str(e)[:300]
os.makedirs('naruto/stats', exist_ok=True)
json.dump(out, open('naruto/stats/latest.json', 'w'), ensure_ascii=False, indent=1)
print('ok', len(vids))
