# Gera vídeos/imagens das cenas com a API do Grok (xAI) e coloca direto no app.
# uso: python naruto/grok_gerar.py <id_producao> <n,n,...>   (n = número do espaço no app)
import json,os,sys,time,urllib.request,subprocess
K=os.environ['XAI_KEY'];ID=sys.argv[1];NS=[int(x) for x in sys.argv[2].split(',') if x.strip()]
MOD_V=os.environ.get('MOD_V','grok-imagine-video-1.5-lite');RES=os.environ.get('RES','720p')
P=f'naruto/producao/{ID}.json';D=f'naruto/uploads/{ID}'
RAW=f'https://raw.githubusercontent.com/aupontocortes-tech/mentesecreta/main/{D}/'
def req(m,url,body=None):
    r=urllib.request.Request(url,method=m,data=json.dumps(body).encode() if body else None,headers={'Authorization':'Bearer '+K,'Content-Type':'application/json','User-Agent':'mentesecreta'})
    try: return json.load(urllib.request.urlopen(r,timeout=120))
    except urllib.error.HTTPError as e: return {'erro':e.code,'msg':e.read().decode()[:400]}
d=json.load(open(P,encoding='utf-8'));res=[]
for n in NS:
    c=next(x for x in d['storyboard'] if x['n']==n)
    if c['tipo']=='video':
        dur=int(os.environ.get('DUR','5'))
        if c.get('audio'):   # vídeo de fala: dura o tamanho do áudio + 1 s
            o=subprocess.run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',c['audio']],capture_output=True,text=True).stdout.strip()
            dur=min(15,max(2,int(float(o)+1.5))) if o else 4
        body={'model':MOD_V,'prompt':c['prompt'][:4000],'image':{'url':c['cenario']},'duration':dur,'resolution':RES,'generate_audio':False}
        r=req('POST','https://api.x.ai/v1/videos/generations',body)
        if 'request_id' not in r: print('FALHOU',n,r);res.append((n,'erro: '+str(r)[:200]));continue
        rid=r['request_id'];t0=time.time()
        while time.time()-t0<900:
            time.sleep(8);s=req('GET',f'https://api.x.ai/v1/videos/{rid}')
            if s.get('status')!='pending' and 'erro' not in s: break
        if s.get('status')!='done': print('FALHOU',n,s);res.append((n,'erro: '+str(s)[:200]));continue
        f=f'{D}/grok_n{n:02d}_{int(time.time())}.mp4'
        urllib.request.urlretrieve(s['video']['url'],f)
    else:
        body={'model':os.environ.get('MOD_I','grok-imagine-image'),'prompt':c['prompt'][:4000],'n':1}
        r=req('POST','https://api.x.ai/v1/images/generations',body)
        u=((r.get('data') or [{}])[0]).get('url')
        if not u: print('FALHOU',n,r);res.append((n,'erro: '+str(r)[:200]));continue
        f=f'{D}/grok_n{n:02d}_{int(time.time())}.jpg';urllib.request.urlretrieve(u,f+'.t')
        subprocess.run(['convert',f+'.t','-quality','88',f]);os.remove(f+'.t')
    c.setdefault('imgs',[]);c['imgs'].append(RAW+os.path.basename(f));c['img']=c['imgs'][0];c['faltaOk']=True;c['status']='🤖 gerado pelo Grok: confira'
    print('OK',n,f,os.path.getsize(f));res.append((n,'ok'))
d.setdefault('log',[]).append({'txt':'Grok: '+', '.join(f'espaço {n} {s}' for n,s in res),'ok':all(s=='ok' for _,s in res)})
json.dump(d,open(P,'w',encoding='utf-8'),ensure_ascii=False,indent=1)
