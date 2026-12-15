"""Muda o horário de um vídeo agendado. Uso: python3 naruto/reagendar.py VIDEO_ID 2026-12-15T13:00:00Z"""
import os,sys,json
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build
from google.auth.transport.requests import Request
vid,quando=sys.argv[1],sys.argv[2]
c=Credentials.from_authorized_user_info(json.loads(os.environ['YT_TOKEN_JSON']))
if not c.valid: c.refresh(Request())
yt=build('youtube','v3',credentials=c)
v=yt.videos().list(part='status',id=vid).execute()['items'][0]
st=v['status'];print('antes',st.get('privacyStatus'),st.get('publishAt'))
st.update(privacyStatus='private',publishAt=quando)
r=yt.videos().update(part='status',body={'id':vid,'status':{k:st[k] for k in ('privacyStatus','publishAt','selfDeclaredMadeForKids','embeddable','license','publicStatsViewable','containsSyntheticMedia') if k in st}}).execute()
print('depois',r['status'].get('privacyStatus'),r['status'].get('publishAt'))
