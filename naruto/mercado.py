"""Compara o mercado de vídeos de Naruto/Boruto em português (BR) e inglês (EUA) nos últimos 30 dias."""
import os, json, datetime, re
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build
from google.auth.transport.requests import Request
c = Credentials.from_authorized_user_info(json.loads(os.environ['YT_TOKEN_JSON']))
if not c.valid: c.refresh(Request())
yt = build('youtube', 'v3', credentials=c)
desde = (datetime.datetime.utcnow() - datetime.timedelta(days=30)).strftime('%Y-%m-%dT%H:%M:%SZ')
def dur(s):
    m = re.match(r'PT(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?', s or '') or None
    return sum(int(x or 0) * k for x, k in zip(m.groups(), (3600, 60, 1))) if m else 0
out = {}
for q in ['naruto', 'boruto']:
    for lang, reg in [('pt', 'BR'), ('en', 'US')]:
        ids = []; tok = None
        for _ in range(2):
            r = yt.search().list(part='id', q=q, type='video', relevanceLanguage=lang, regionCode=reg, publishedAfter=desde, order='viewCount', maxResults=50, pageToken=tok).execute()
            ids += [i['id']['videoId'] for i in r['items']]; tok = r.get('nextPageToken')
            if not tok: break
        vids = []
        for k in range(0, len(ids), 50):
            for v in yt.videos().list(part='snippet,statistics,contentDetails', id=','.join(ids[k:k+50])).execute()['items']:
                vids.append({'titulo': v['snippet']['title'], 'canal': v['snippet']['channelTitle'], 'canalId': v['snippet']['channelId'], 'lang': v['snippet'].get('defaultAudioLanguage') or v['snippet'].get('defaultLanguage', ''),
                             'views': int(v['statistics'].get('viewCount', 0)), 'seg': dur(v['contentDetails']['duration']), 'data': v['snippet']['publishedAt'][:10]})
        out[f'{q}_{lang}'] = vids
os.makedirs('naruto/stats', exist_ok=True)
json.dump(out, open('naruto/stats/mercado.json', 'w'), ensure_ascii=False, indent=0)
print({k: len(v) for k, v in out.items()})
