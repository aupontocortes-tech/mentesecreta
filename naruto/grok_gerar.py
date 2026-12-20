# Gera vídeos/imagens das cenas com a API do Grok (xAI) e coloca direto no app.
# uso: python naruto/grok_gerar.py <id_producao> <n,n,...>   (n = número do espaço no app)
# Vídeos: pede todos de uma vez (o Grok gera em paralelo) e salva cada um assim que fica pronto.
import json,os,sys,time,urllib.request,subprocess,re
K=os.environ['XAI_KEY'];ID=sys.argv[1];NS=[int(x) for x in sys.argv[2].split(',') if x.strip()]
MOD_V=os.environ.get('MOD_V','grok-imagine-video-1.5');RES=os.environ.get('RES','720p')
P=f'naruto/producao/{ID}.json';D=f'naruto/uploads/{ID}'
RAW=f'https://raw.githubusercontent.com/aupontocortes-tech/mentesecreta/main/{D}/'
def req(m,url,body=None):
    r=urllib.request.Request(url,method=m,data=json.dumps(body).encode() if body else None,headers={'Authorization':'Bearer '+K,'Content-Type':'application/json','User-Agent':'mentesecreta'})
    try: return json.load(urllib.request.urlopen(r,timeout=120))
    except urllib.error.HTTPError as e: return {'erro':e.code,'msg':e.read().decode()[:400]}
    except Exception as e: return {'erro':0,'msg':str(e)[:200]}
d=json.load(open(P,encoding='utf-8'));res={}
def salvar(c,f):
    c.setdefault('imgs',[]);c['imgs'].append(RAW+os.path.basename(f));c['img']=c['imgs'][0];c['faltaOk']=True;c['status']='🤖 gerado pelo Grok: confira'
    json.dump(d,open(P,'w',encoding='utf-8'),ensure_ascii=False,indent=1)
cena=lambda n:next(x for x in d['storyboard'] if x['n']==n)
REFM=[RAW+f for f in ('ref_madara_1.jpg','ref_madara_2.jpg','ref_madara_3.jpg')];REFB=[RAW+f for f in ('ref_boruto_oficial.jpg','ref_boruto_1.jpg','ref_boruto_2.jpg')]
def refs(c):
    L0=[RAW+x for x in c.get('refs',[])]
    a=c.get('aparece','');L=L0+(REFM if 'Madara' in a else [])+(REFB if 'Boruto' in a else [])
    return [{'url':u} for u in L[:6]]
NS=[n for n in NS if not cena(n).get('imgs')]   # o que já tem imagem/vídeo no app não é gerado de novo
def pedir(n):
    c=cena(n);dur=int(os.environ.get('DUR','5'))
    if c.get('audio'):   # vídeo de fala: dura o tamanho do áudio + 1 s
        try: o=subprocess.run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',c['audio']],capture_output=True,text=True,timeout=60).stdout.strip()
        except Exception: o=''
        dur=min(15,max(2,int(float(o)+1.5))) if re.match(r'^[0-9.]+$',o or '') else 4
    return req('POST','https://api.x.ai/v1/videos/generations',dict({'model':MOD_V,'prompt':c['prompt'][:4000],'image':{'url':c['cenario']},'duration':dur,'resolution':RES,'generate_audio':False},**({'reference_images':refs(c)} if refs(c) else {})))
def cenario_txt(n):   # vídeo sem imagem inicial: gera o cenário primeiro (texto -> imagem)
    c=cena(n)
    if c.get('cenario') or not c.get('prompt_cenario'): return
    r=req('POST','https://api.x.ai/v1/images/generations',{'model':os.environ.get('MOD_I','grok-imagine-image-2.0'),'prompt':c['prompt_cenario'][:4000],'aspect_ratio':'16:9','n':1})
    u=((r.get('data') or [{}])[0]).get('url')
    if not u: print('FALHOU cenario',n,str(r)[:300],flush=True);return
    f=f'{D}/grok_cen{n:02d}_{int(time.time())}.jpg';subprocess.run(['curl','-sL','-A','Mozilla/5.0','-o',f+'.t',u]);subprocess.run(['convert',f+'.t','-quality','90',f]);os.remove(f+'.t')
    subprocess.run(['git','add',f]);subprocess.run(['git','-c','user.name=bot','-c','user.email=bot@x','commit','-qm','cenario grok']);subprocess.run(['git','pull','-q','--rebase']);subprocess.run(['git','push','-q'])
    time.sleep(8);c['cenario']=RAW+os.path.basename(f);print('cenario ok',n,flush=True)
for n in NS:
    if cena(n)['tipo']=='video': cenario_txt(n)
fila=[n for n in NS if cena(n)['tipo']=='video'];pend={};t0=time.time();sem_saldo=False
while (fila or pend) and time.time()-t0<3000:
    while fila and not sem_saldo:   # pede enquanto o saldo deixar (o Grok limita quantos rodam juntos pelo saldo)
        r=pedir(fila[0])
        if 'request_id' in r: pend[fila.pop(0)]=r['request_id'];print('pedido',list(pend)[-1],flush=True);continue
        if r.get('erro')==429 and pend: break          # espera um terminar
        if r.get('erro') in (402,429): sem_saldo=True;print('SEM SALDO',r.get('msg','')[:200],flush=True);break
        n=fila.pop(0);res[n]='erro '+str(r.get('erro'))+' '+r.get('msg','')[:150];print('FALHOU',n,r,flush=True)
    if not pend: break
    time.sleep(10)
    for n,rid in list(pend.items()):
        s=req('GET',f'https://api.x.ai/v1/videos/{rid}')
        if s.get('status')=='done':
            f=f'{D}/grok_n{n:02d}_{int(time.time())}.mp4'
            try: urllib.request.urlretrieve(s['video']['url'],f);salvar(cena(n),f);res[n]='ok';print('OK',n,flush=True)
            except Exception as e: res[n]='erro download';print('FALHOU',n,e)
            del pend[n]
        elif s.get('status')=='failed': res[n]='erro '+str(s.get('error'))[:150];print('FALHOU',n,s,flush=True);del pend[n]
for n in fila: res[n]='sem saldo no Grok' if sem_saldo else 'não deu tempo'
for n in pend: res[n]='demorou demais'
for n in NS:
    c=cena(n)
    if c['tipo']=='video' or n in res: continue
    # imagem: cenário (1ª, define o 16:9) + referências dos personagens, até 5
    fontes=[{'url':c['cenario'],'type':'image_url'}]+[dict(r,type='image_url') for r in refs(c)][:4]
    base={'model':os.environ.get('MOD_I','grok-imagine-image-2.0'),'prompt':c['prompt'][:4000],'aspect_ratio':'16:9'}
    r={}
    for campo in ('images','image'):
        r=req('POST','https://api.x.ai/v1/images/edits',dict(base,**{campo:fontes}))
        if (r.get('data') or [{}])[0].get('url'): break
        print('tentativa',campo,'->',str(r)[:200],flush=True)
    u=((r.get('data') or [{}])[0]).get('url')
    if not u: res[n]='erro '+str(r)[:150];print('FALHOU',n,r,flush=True);continue
    f=f'{D}/grok_n{n:02d}_{int(time.time())}.jpg';urllib.request.urlretrieve(u,f+'.t')
    subprocess.run(['convert',f+'.t','-quality','88',f]);os.remove(f+'.t');salvar(c,f);res[n]='ok';print('OK',n,flush=True)
ok=[n for n,v in res.items() if v=='ok'];bad={n:v for n,v in res.items() if v!='ok'}
d.setdefault('log',[]).append({'txt':f'Grok: {len(ok)} prontos'+(f'; falharam {sorted(bad)}: '+'; '.join(f'{n} {v}' for n,v in list(bad.items())[:5]) if bad else ''),'ok':not bad})
json.dump(d,open(P,'w',encoding='utf-8'),ensure_ascii=False,indent=1)
print('RESUMO ok',len(ok),'falhas',bad)
