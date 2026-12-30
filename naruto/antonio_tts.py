# Narração grátis (pt-BR-AntonioNeural, +8%) no formato do render_longo.py. Uso: antonio_tts.py ID PASTA
import json,sys,os,re,asyncio,difflib,edge_tts
ID,OUT=sys.argv[1:3]
sb=[s for s in json.load(open(ID if '/' in ID else f'naruto/producao/{ID}.json'))['storyboard'] if not s['trecho'].startswith('CAPA')]
base='naruto/roteirista/2026-12-29_clone-de-hashirama/'
# grafia falada: aprende com o texto do roteirista (legenda x voz)
a=open(base+'3-legenda.txt').read().split();b=open(base+'1-voz.txt').read().split();FON={}
limpa=lambda w:re.sub(r'[^\wÀ-ÿ]','',w)
for op,i1,i2,j1,j2 in difflib.SequenceMatcher(None,a,b,autojunk=False).get_opcodes():
    if op!='replace': continue
    A=[limpa(x) for x in a[i1:i2]];B=[limpa(x) for x in b[j1:j2]]
    if len(A)==len(B):
        for x,y in zip(A,B): FON[x]=y
    elif len(A)==1: FON[A[0]]=' '.join(B)
FON.setdefault('Kakashi','Cacáchi')
def falar(w):
    k=limpa(w)
    return w.replace(k,FON[k]) if k and k in FON else w
# blocos = frases inteiras (junta cenas até terminar a pontuação, ~40 palavras)
blocos=[];cur=[]
for s in sb:
    cur+=s['trecho'].split()
    if cur[-1].endswith(('.','?','!')) and len(cur)>=25: blocos.append(cur);cur=[]
if cur: blocos.append(cur)
norm=lambda w:limpa(w).lower()
os.makedirs(OUT+'/c',exist_ok=True)
def dur(p):
    import subprocess
    return float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',p]))
async def main():
    words=[];T=0.0
    for n,bl in enumerate(blocos):
        P=[];dono=[]
        for i,w in enumerate(bl):
            for x in falar(w).split(): P.append(x);dono.append(i)
        mp3=f'{OUT}/c/{n:02d}.mp3';B=[]
        for tent in range(8):   # o serviço da voz às vezes derruba a conexão
            B=[]
            try:
                com=edge_tts.Communicate(' '.join(P),'pt-BR-AntonioNeural',rate='+8%',boundary='WordBoundary')
                with open(mp3,'wb') as f:
                    async for ch in com.stream():
                        if ch['type']=='audio': f.write(ch['data'])
                        elif ch['type']=='WordBoundary': B.append((norm(ch['text']),ch['offset']/1e7))
                break
            except Exception as e:
                print('tentativa',tent+1,'bloco',n,type(e).__name__)
                if tent==7: raise
                await asyncio.sleep(5*(tent+1))
        ini=[None]*len(bl)
        sm=difflib.SequenceMatcher(None,[norm(x) for x in P],[x[0] for x in B],autojunk=False)
        for i1,j1,size in sm.get_matching_blocks():
            for k in range(size):
                d=dono[i1+k];t=B[j1+k][1]
                if ini[d] is None or t<ini[d]: ini[d]=t
        D=dur(mp3)
        for i in range(len(bl)):
            if ini[i] is None:
                j=next((q for q in range(i+1,len(bl)) if ini[q] is not None),None)
                ant=ini[i-1] if i else 0.0;prox=ini[j] if j is not None else D
                ini[i]=ant+(prox-ant)/((j if j is not None else len(bl))-i+1)
        pausa=0.35 if n else 0.0
        json.dump({'pausa':pausa},open(f'{OUT}/c/{n:02d}.json','w'))
        T+=pausa
        words+=[[w,round(T+ini[i],3)] for i,w in enumerate(bl)]
        T+=D
    json.dump({'words':words,'total':round(T,3)},open(OUT+'/words.json','w'),ensure_ascii=False)
    print(len(blocos),'blocos',round(T,1),'s',FON)
asyncio.run(main())
