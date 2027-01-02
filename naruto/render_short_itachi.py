# Short 21 (Itachi). Uso: render_short_itachi.py PASTA_AUDIO SAIDA.mp4   (QUADROS=1,5 p/ conferir; INFO=1 p/ tempos)
import json,sys,os,subprocess,random,math
src=open('naruto/render_short_manga.py',encoding='utf-8').read()
def bloco(a,b): return src[src.index(a):src.index(b)]
ID='21_itachi-era-traidor-ou-salvador';AUD,OUT=sys.argv[1:3]
import glob,re,wave
import numpy as np, cv2
from PIL import Image,ImageDraw,ImageFont
d=json.load(open(f'naruto/producao/{ID}.json'));sb=[x for x in d['storyboard'] if not x['trecho'].startswith('CAPA')]
W,H,FPS,SR=1080,1920,30,44100;TOPO,ALT=192,1536
T='/tmp/rs21';os.makedirs(T,exist_ok=True);rnd=random.Random(21)
exec(bloco('# ---------- voz','# ---------- imagens'))
S={s['n']:i for i,s in enumerate(sb)}
loc=lambda u:u.split('/main/')[-1]
IM={s['n']:[loc(u) for u in s.get('imgs',[])]+[loc(u) for u in s.get('fimSeq',[])] for s in sb}
CACHE={}
def img(p):
    if p not in CACHE: CACHE[p]=np.array(Image.open(p).convert('RGB'))
    return CACHE[p]
def janela(p,w,h,z,fx,fy):
    a=img(p) if isinstance(p,str) else p;ih,iw=a.shape[:2];e=max(w/iw,h/ih)*z
    M=np.float32([[e,0,-(iw*e-w)*fx],[0,e,-(ih*e-h)*fy]])
    return cv2.warpAffine(a,M,(w,h),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
BG={}
def fundo(p):
    if p not in BG:
        b=cv2.GaussianBlur(janela(p,W//8,H//8,1.15,.5,.5),(0,0),5);BG[p]=(cv2.resize(b,(W,H))*0.45).astype(np.uint8)
    return BG[p].copy()
ease=lambda x:1-(1-min(max(x,0),1))**3
# foco por cena: (x inicial, x final, y) — nas imagens deitadas a câmera passeia de lado
F={1:(.12,.85,.5),2:(.62,.68,.3),5:(.5,.5,.3),9:(.4,.6,.5),10:(.3,.7,.5),13:(.5,.5,.3),15:(.5,.5,.5),
   20:(.08,.85,.4),21:(.5,.5,.2),23:(.45,.55,.4),26:(.12,.32,.6),27:(.35,.65,.5),32:(.4,.46,.3),33:(.4,.46,.5)}
def cheia(n,p,u,i):
    a,b,fy=F.get(n,(.5,.5,.25));z0,z1=(1.02,1.13) if i%2==0 else (1.14,1.03)
    return janela(p,W,ALT,z0+(z1-z0)*u,a+(b-a)*u,fy)
NOMES=['KAKASHI','GUY','ASUMA','DANZO','JIRAIYA','KURENAI','HIASHI','SHIKAKU','INOICHI','CHOZA','SHIBI','TSUME','ANKO']
FP='/usr/share/fonts/truetype/google-fonts/ofl/anton/Anton-Regular.ttf'
def nome(a,txt,cx,cy,tam):
    f=ImageFont.truetype(FP,tam);im=Image.fromarray(a);ImageDraw.Draw(im).text((cx,cy),txt,font=f,anchor='mm',fill=(255,255,255),stroke_width=max(tam//12,3),stroke_fill=(0,0,0))
    return np.array(im)
QUADRO=None
def quadro_ninjas():
    global QUADRO
    if QUADRO is None:
        can=np.zeros((ALT,W,3),np.uint8);k=0
        for r,q in enumerate((3,3,3,4)):
            cw=W//q;ch=ALT//4
            for c in range(q):
                p=IM[7][k];ih,iw=img(p).shape[:2]
                can[r*ch:(r+1)*ch,c*cw:(c+1)*cw]=janela(p,cw,ch,1.25 if iw>ih else 1.05,.5,.15)
                can=nome(can,NOMES[k],c*cw+cw//2,(r+1)*ch-38,52 if q==3 else 46)
                cv2.rectangle(can,(c*cw,r*ch),((c+1)*cw,(r+1)*ch),(0,230,255),6);k+=1
        QUADRO=can
    return QUADRO
def meia(p,qual):   # cena 14: a imagem tem os dois olhos (em cima e embaixo)
    a=img(p);h=a.shape[0]//2
    return a[:h-14] if qual==0 else a[h+14:]
def area(i,tg):
    s=sb[i];n=s['n'];a0,b=t[i],t[i+1];dur=b-a0;tl=tg-a0;u=tl/dur;L=IM[n]
    if n==7:
        passo=.28
        if tl<6*passo:
            k=int(tl/passo);v=tl/passo-k
            c=janela(L[k],W,ALT,1.16-.08*ease(v*2),.5,.15)
            return nome(c,NOMES[k],W//2,190,150)
        v=(tl-6*passo)/max(dur-6*passo,.1);z=1.12-.12*ease(v*3)
        return janela(quadro_ninjas(),W,ALT,z,.5,.5)
    if n==14:
        k=0 if u<.45 else 1;v=u/.45 if k==0 else (u-.45)/.55
        m_=meia(L[0],k);hh=int(m_.shape[0]*W/m_.shape[1]);z=1.0+.14*v if k==0 else 1.24-.12*ease(v*2)
        c=(janela(m_,W,ALT,1.3,.5,.5)*.25).astype(np.uint8);y0=(ALT-hh)//2
        c[y0:y0+hh]=janela(m_,W,hh,z,.5,.5)
        if k and v<.2: c=cv2.addWeighted(c,1,np.full_like(c,(255,40,40)),.5*(1-v/.2),0)
        return c
    if n==30:
        top=janela(IM[24][0],W,ALT,1.05+.06*u,.5,.25)
        bx=janela(IM[29][2],W,860,1.06+.06*u,.5,.3);low=np.zeros_like(top);low[ALT-860:]=bx
        m=np.zeros((ALT,W),np.uint8);dx=int(W*(1-ease(tl/.35)))
        cv2.fillConvexPoly(m,np.int32([[dx,840],[W+dx,700],[W+dx,ALT],[dx,ALT]]),255)
        c=np.where(m[...,None]>0,low,top);cv2.line(c,(dx,840),(W+dx,700),(0,230,255),14,cv2.LINE_AA)
        return c
    if n in (4,8,18,29):          # movimento: troca de quadro com fusão bem curta
        m=len(L)
        marcas={4:[0,.38,.62],8:[0,.3,.66],18:[0,.34,.64],29:[0,.3,.62]}[n]
        q=max(k for k in range(m) if u>=marcas[k]);ini_=marcas[q];fim=marcas[q+1] if q+1<m else 1
        v=(u-ini_)/(fim-ini_)
        def q_(k,uu):
            if n==29 and k==2: return janela(L[k],W,ALT,1.12-.08*ease(uu),.5,.3)
            if n==8 and k==2: return janela(L[k],W,ALT,1.14-.1*ease(uu),.5,.5)
            fx=.5;fy={4:.2,8:.6,18:.2,29:.5}[n]
            return janela(L[k],W,ALT,1.04+.1*(ini_+uu*(fim-ini_)),fx,fy)
        c=q_(q,v)
        dt=(u-ini_)*dur
        if q and dt<.08: c=cv2.addWeighted(c,dt/.08,q_(q-1,1),1-dt/.08,0)
        if (n==4 and q==2) or (n==29 and q==2): c=cv2.addWeighted(c,1,np.full_like(c,255),max(0,.6*(1-dt/.18)),0)
        return c
    return cheia(n,L[0],u,i)
FT=ImageFont.truetype(FP,112)
TIT={}
def titulo(can,tg):
    fim=tg>=t[S[32]]
    if fim not in TIT:
        im=Image.new('RGBA',(W,300),(0,0,0,0));dd=ImageDraw.Draw(im)
        for tx,y,c in zip(('E PRA VOCÊ?','PLANO OU SORTE?') if fim else ('ITACHI ERA','TRAIDOR OU SALVADOR?'),(68,186),((255,255,255),(0,230,255))):
            f=FT
            while f.getlength(tx)>1030: f=ImageFont.truetype(FP,f.size-2)
            dd.text((540,y),tx,font=f,fill=c,anchor='mm',stroke_width=9,stroke_fill=(0,0,0))
        TIT[fim]=np.array(im)
    o=TIT[fim];a=o[...,3:].astype(np.float32)/255;can=can.copy()
    can[:300]=(can[:300]*(1-a)+o[...,:3]*a).astype(np.uint8)
    return can
exec(bloco('def particulas','FX={14'))
FX={5:'chuva',28:'chuva',9:'po',27:'po',32:'luz',31:'luz'}
FLASH=[t[S[x]] for x in (4,8,22,29)]
TREME=[(t[S[8]]+(t[S[9]]-t[S[8]])*.62,.7,22),(t[S[15]],.6,18),(t[S[27]],.4,12),(t[S[29]],.4,14),(t[S[7]]+1.68,.35,14)]
def quadro(f):
    tg=f/FPS;i=max(k for k in range(len(sb)) if t[k]<=tg);n=sb[i]['n'];tl=tg-t[i]
    a=area(i,tg)
    if n in FX: a=particulas(a,FX[n],tg)
    if n in (6,11,20,23,27) and tl<.22:
        dx=int(W*(1-ease(tl/.22)));c=area(i-1,t[i]-.01).copy();c[:,dx:]=a[:,:W-dx];cv2.line(c,(dx,0),(dx,ALT),(255,255,255),8);a=c
    can=fundo(IM[n][0] if IM[n] else IM[24][0]);can[TOPO:TOPO+ALT]=a
    for t0,du,amp in TREME:
        if t0<=tg<t0+du:
            k=amp*(1-(tg-t0)/du);M=np.float32([[1.04,0,rnd.uniform(-k,k)-W*.02],[0,1.04,rnd.uniform(-k,k)-H*.02]])
            can=cv2.warpAffine(can,M,(W,H),borderMode=cv2.BORDER_REFLECT)
    fl=max([0]+[1-(tg-x)/.18 for x in FLASH if x<=tg<x+.18])
    if fl>0: can=cv2.addWeighted(can,1-fl*.7,np.full_like(can,255),fl*.7,0)
    return titulo(can,tg)
leg=bloco('# ---------- legendas','# ---------- som')
leg=re.sub(r"        mv=720 if.*\n","        mv=0\n",leg)
leg=leg.replace("w[-1] in '.,?!:'","w.strip('\"')[-1] in '.,?!:'").replace(".upper().rstrip('.,:')",".upper().replace('\"','').rstrip('.,:')")
exec(leg)
som=bloco('# ---------- som','mus=np.zeros(N,np.float32)')
exec(som)
tt=lambda n:t[S[n]];dd_=lambda n:t[S[n]+1]-t[S[n]]
mus=np.zeros(N,np.float32)
for a,b in ((0,tt(6)),(tt(16),tt(20)),(tt(30),TOTAL)):
    p=piano(a,b);mus+=p*(0.035/rms(p))
base=trilha*(0.022/rms(trilha))
mus+=base*(trecho_env(tt(6),tt(16),.5)+trecho_env(tt(20),tt(30),.5)*1.15).astype(np.float32)
mus*=(1-.9*trecho_env(tt(26),tt(27),.1)).astype(np.float32)          # piada: trilha para
for x in (tt(29),tt(33)): mus*=(1-.85*trecho_env(x-.4,x+.05,.08)).astype(np.float32)
sfx=np.zeros(N,np.float32)
st_,wh,ri=(pcm(f'naruto/musica/{x}.wav') for x in ('stinger','whoosh','riser'))
for n,v in ((2,.4),(4,.6),(8,.7),(15,.55),(22,.45),(24,.5),(29,.75)): put(sfx,st_,tt(n),v*.5)
for n in (6,11,20,23,27): put(sfx,wh,tt(n)-.25,.22)
for n in (4,29): put(sfx,ri,max(tt(n)-len(ri)/SR,0),.2)
for k in range(6): put(sfx,wh,tt(7)+k*.28,.1)
put(sfx,st_,tt(7)+1.68,.3)
def grave(f,dur,dec):
    x=np.arange(int(dur*SR))/SR;return (np.sin(2*np.pi*f*x)*np.exp(-x*dec)*np.minimum(x/.004,1)).astype(np.float32)
for k in range(3):
    put(sfx,grave(55,.3,14),tt(16)+k*.9,.4);put(sfx,grave(48,.3,16),tt(16)+k*.9+.22,.28)
for k in range(2): put(sfx,grave(55,.3,14),tt(32)+.4+k*1.0,.3);put(sfx,grave(48,.3,16),tt(32)+.62+k*1.0,.2)
put(sfx,grave(70,.5,11),tt(33),.5)
def lav(src_,af):
    r=subprocess.run(['ffmpeg','-v','error','-f','lavfi','-i',src_,'-af',af,'-f','f32le','-ac','1','-ar',str(SR),'-'],capture_output=True,check=True)
    return np.frombuffer(r.stdout,np.float32)
def amb(cor,du,filtro,amp):
    a=lav(f'anoisesrc=d={du:.2f}:c={cor}:a=0.8:r={SR}:seed=7',filtro+f',afade=t=in:d=0.2,afade=t=out:st={max(du-0.3,0):.2f}:d=0.3')
    return a*(amp/(float(np.sqrt(np.mean(a**2)))+1e-9))
for n in (5,28): put(sfx,amb('pink',dd_(n),'highpass=f=900,lowpass=f=7000',.022),tt(n),1)   # chuva
put(sfx,amb('pink',dd_(9),'bandpass=f=420:w=500',.025),tt(9),1)                                # vento
put(sfx,amb('brown',dd_(15),'lowpass=f=160',.08),tt(15),1)                                      # rugido grave
put(sfx,amb('brown',.5,'lowpass=f=400',.07),tt(25),1)                                           # pedra
put(sfx,amb('brown',dd_(26),'lowpass=f=260,tremolo=f=2:d=0.9',.05),tt(26),1)                    # ronco
mix=voz+mus+sfx;mix=np.tanh(mix*1.25)/1.25
with wave.open(f'{T}/a.wav','wb') as w:
    w.setnchannels(1);w.setsampwidth(2);w.setframerate(SR);w.writeframes((np.clip(mix,-1,1)*32767).astype(np.int16).tobytes())
exec(src[src.index('# ---------- vídeo'):])
