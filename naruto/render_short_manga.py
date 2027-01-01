# Short vertical estilo mangá (quadros que entram e se encaixam). Uso: render_short_manga.py ID PASTA_AUDIO SAIDA.mp4
import json,sys,glob,subprocess,re,os,math,random,wave
import numpy as np, cv2
from PIL import Image
ID,AUD,OUT=sys.argv[1:4]
d=json.load(open(f'naruto/producao/{ID}.json'));sb=[x for x in d['storyboard'] if not x['trecho'].startswith('CAPA')]   # capa não entra no vídeo
W,H,FPS,SR=1080,1920,30,44100
TOPO,ALT=192,1536          # PADRÃO dos Shorts: imagem = 80% da altura
T='/tmp/rs';os.makedirs(T,exist_ok=True)
rnd=random.Random(20)
# ---------- voz e tempo das palavras ----------
def pcm(p,af=None):
    r=subprocess.run(['ffmpeg','-v','error','-i',p]+(['-af',af] if af else [])+['-f','f32le','-ac','1','-ar',str(SR),'-'],capture_output=True,check=True)
    return np.frombuffer(r.stdout,np.float32)
voz=[];words=[];off=0.0
for j in sorted(glob.glob(f'{AUD}/c/*.json')):
    c=json.load(open(j));p=c['pausa'];a=pcm(j[:-4]+'mp3')
    voz.append(np.zeros(int(p*SR),np.float32));off+=int(p*SR)/SR
    ch=c['al']['characters'];st=c['al']['character_start_times_seconds'];en=c['al']['character_end_times_seconds']
    cur=None
    for x,s,e in zip(ch,st,en):
        if x.isspace():
            if cur: words.append(cur);cur=None
        elif cur: cur[1]=off+e
        else: cur=[off+s,off+e]
    if cur: words.append(cur)
    voz.append(a);off+=len(a)/SR
voz=np.concatenate(voz)
legs=[w for s in sb for w in s['trecho'].split()]
assert len(legs)==len(words),(len(legs),len(words))
ini=[];k=0
for s in sb: ini.append(words[k][0]);k+=len(s['trecho'].split())
TOTAL=len(voz)/SR+0.5
t=[0.0]+[x-0.08 for x in ini[1:]]+[TOTAL]
# ---------- imagens ----------
CACHE={}
RISCOS=json.load(open('naruto/riscos_20.json'))
def risco(a,x1,y1,x2,y2,w):   # risco na bandana (afinado nas pontas), desenhado 4x e reduzido
    K=4;m=8;bx=int(min(x1,x2))-m;by=int(min(y1,y2))-m;bw=int(abs(x2-x1))+2*m;bh=int(abs(y2-y1))+2*m
    reg=a[by:by+bh,bx:bx+bw];g=cv2.resize(reg,(reg.shape[1]*K,reg.shape[0]*K),interpolation=cv2.INTER_CUBIC)
    p=np.array([(x1-bx)*K,(y1-by)*K]);q=np.array([(x2-bx)*K,(y2-by)*K]);u=(q-p)/np.linalg.norm(q-p);n=np.array([-u[1],u[0]]);h=w*K/2
    def poly(off,esc):
        P=[p,p+(q-p)*.22+n*h*esc,p+(q-p)*.65+n*h*esc*.8,q,p+(q-p)*.65-n*h*esc*.6,p+(q-p)*.22-n*h*esc]
        return np.int32([v+n*off for v in P])
    local=reg.reshape(-1,3).mean(0);claro=tuple(float(min(255,c*1.45+25)) for c in local)
    cv2.fillPoly(g,[poly(h*1.1,.5)],claro,cv2.LINE_AA)
    cv2.fillPoly(g,[poly(0,1.0)],(34,28,40),cv2.LINE_AA)
    a[by:by+bh,bx:bx+bw]=cv2.resize(g,(reg.shape[1],reg.shape[0]),interpolation=cv2.INTER_AREA)
    return a
def img(path):
    if path not in CACHE:
        a=np.array(Image.open(path).convert('RGB'))
        for r in RISCOS.get(path,[]): a=risco(a,*r)
        CACHE[path]=a
    return CACHE[path]
loc=lambda u:u.split('/main/')[-1]
IM={s['n']:[loc(u) for u in s['imgs']] for s in sb}
FOCO={1:.2,2:.2,6:.25,12:.3,13:.4,17:.15,18:.2,21:.2,22:.4,27:.6,28:.55,48:.5,46:.35,32:1.0,5:.5}
def janela(p,w,h,z,fx,fy):
    """recorte w x h (cobrindo), zoom z, foco fx,fy em 0..1; subpixel"""
    a=img(p);ih,iw=a.shape[:2];e=max(w/iw,h/ih)*z
    ox=(iw*e-w)*fx;oy=(ih*e-h)*fy
    M=np.float32([[e,0,-ox],[0,e,-oy]])
    return cv2.warpAffine(a,M,(w,h),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
BG={}
def fundo(p):
    if p not in BG:
        b=janela(p,W//8,H//8,1.15,.5,.5);b=cv2.GaussianBlur(b,(0,0),5)
        BG[p]=(cv2.resize(b,(W,H))*0.45).astype(np.uint8)
    return BG[p].copy()
ease=lambda x:1-(1-min(max(x,0),1))**3
def cheia(n,p,u,dur,par):
    """imagem em tela cheia com movimento; u = 0..1 dentro do trecho"""
    fy=FOCO.get(n,.25);z0,z1=(1.02,1.14) if par else (1.15,1.03)
    return janela(p,W,ALT,z0+(z1-z0)*u,.5+(0.08 if par else -0.08)*(u-.5),fy)
def poli(canvas,tile,pts,dx,dy):
    m=np.zeros((ALT,W),np.uint8);q=np.int32([[x+dx,y+dy] for x,y in pts])
    cv2.fillConvexPoly(m,q,255,cv2.LINE_AA)
    x0=min(x for x,y in pts);y0=min(y for x,y in pts)
    full=np.zeros((ALT,W,3),np.uint8);X,Y=x0+dx,y0+dy;th,tw=tile.shape[:2]
    sx0,sy0=max(-X,0),max(-Y,0);ex,ey=min(tw,W-X),min(th,ALT-Y)
    if ex>sx0 and ey>sy0: full[Y+sy0:Y+ey,X+sx0:X+ex]=tile[sy0:ey,sx0:ex]
    a=(m.astype(np.float32)/255)[...,None]
    canvas[:]=(canvas*(1-a)+full*a).astype(np.uint8)
    cv2.polylines(canvas,[q],True,(255,255,255),10,cv2.LINE_AA)
    cv2.polylines(canvas,[q],True,(10,10,14),3,cv2.LINE_AA)
CIMA=[(0,0),(W,0),(W,830),(0,690)];BAIXO=[(0,710),(W,850),(W,ALT),(0,ALT)]
def pagina(a,b,tl,tb,u):
    """a entra da esquerda em cima; no instante tb b entra da direita embaixo e encaixa"""
    (na,pa),(nb,pb)=a,b
    can=(janela(pa,W,ALT,1.3,.5,.3)*0.22).astype(np.uint8)
    ta=janela(pa,W,830,1.02+.07*u,.5,FOCO.get(('p',na),.18))
    poli(can,ta,CIMA,int(-W*(1-ease(tl/0.28))),0)
    if tl>=tb:
        t2=janela(pb,W,ALT-710,1.09-.07*u,.5,FOCO.get(('p',nb),.18))
        poli(can,t2,BAIXO,int(W*(1-ease((tl-tb)/0.28))),0)
    return can
FOCO.update({('p',12):.35,('p',13):.5,('p',17):.05,('p',18):.2,('p',21):.15,('p',22):.9,('p',35):.4,('p',47):.15,('p',48):.55,('p',5):.3,('p',6):.25})
S={s['n']:i for i,s in enumerate(sb)}
PAG={}   # cena -> (cenaA,cenaB)
for a,b in ((12,13),(17,18),(21,22),(47,48)): PAG[a]=PAG[b]=(a,b)
FORTE={24,37,38,44}
FLASH=[t[S[n]] for n in (3,24,37,38,44,46)]
TREME=[(t[S[24]],.5,16),(t[S[37]],.4,14),(t[S[38]],.9,24),(t[S[44]],.5,20),(t[S[46]],.35,12),(t[S[7]+1]-.5,.5,14)]
def particulas(a,tipo,tg):
    r=random.Random(3);g=np.zeros_like(a)
    if tipo=='chuva':
        for i in range(140):
            x=r.random()*W;y=(r.random()*ALT+tg*(900+400*r.random()))%ALT
            cv2.line(g,(int(x),int(y)),(int(x-7),int(y+34)),(120,135,170),2,cv2.LINE_AA)
    else:
        cor={'brasa':(60,150,255),'po':(190,165,120),'luz':(210,190,120)}[tipo]
        for i in range(60):
            x=(r.random()*W+math.sin(tg*1.4+i)*18+(tg*220 if tipo=='po' else 0))%W
            y=(r.random()*ALT-tg*(60+120*r.random()))%ALT
            cv2.circle(g,(int(x),int(y)),int(2+r.random()*3),cor,-1,cv2.LINE_AA)
    return cv2.add(a,g)
FX={14:'chuva',38:'brasa',44:'brasa',41:'po',19:'brasa',31:'luz',46:'po'}
def area(i,tg):
    s=sb[i];n=s['n'];a,b=t[i],t[i+1];dur=b-a;tl=tg-a;u=tl/dur
    L=IM[n]
    if n in PAG:
        x,y=PAG[n];ix,iy=S[x],S[y];a0=t[ix];ud=(tg-a0)/(t[iy+1]-a0)
        return pagina((x,IM[x][0]),(y,IM[y][0]),tg-a0,t[iy]-a0,ud)
    if n==35 and len(L)==2:      # os dois quadros do capítulo 78
        return pagina((35,L[1]),(35,L[0]),tl,dur*.45,u)
    if n==29 and len(L)==2:      # plano aberto e depois o close
        wide,close=L[0],L[1]
        return cheia(n,wide,u/.4,dur,True) if u<.4 else cheia(n,close,(u-.4)/.6,dur,False)
    if len(L)>1:                 # sequência em movimento
        m=len(L);q=min(int(u*m),m-1);v=u*m-q
        cur=cheia(n,L[q],v,dur/m,True)
        fade=min(.12,dur/m*.3);tv=v*dur/m
        if q and tv<fade:
            prev=cheia(n,L[q-1],1,dur/m,True);cur=cv2.addWeighted(cur,tv/fade,prev,1-tv/fade,0)
        return cur
    p=L[0]
    if n==5:                     # câmera sobe do Boruto até o Momoshiki
        v=min(max((u-.2)/.6,0),1);return janela(p,W,ALT,1.0,.5,1-v*v*(3-2*v))
    if n in FORTE: return janela(p,W,ALT,1.32-.25*ease(tl/.35)+.05*u,.5,FOCO.get(n,.22))
    if n==4: return janela(p,W,ALT,1.05+.3*ease(u),.5,.12)
    if dur>3.6:                  # segundo enquadramento, mais perto
        if u<.55: return cheia(n,p,u/.55,dur,i%2==0)
        v=(u-.55)/.45;return janela(p,W,ALT,1.28+.06*v,.5,FOCO.get(n,.16))
    return cheia(n,p,u,dur,i%2==0)
from PIL import ImageDraw,ImageFont
FT=ImageFont.truetype('/usr/share/fonts/truetype/google-fonts/ofl/anton/Anton-Regular.ttf',112)
TIT={}
def titulo(can,tg):   # PADRÃO: 2 linhas no topo, 1ª branca e 2ª ciano, contorno preto
    fim=tg>=t[S[49]]
    if fim not in TIT:
        im=Image.new('RGBA',(W,300),(0,0,0,0));dd=ImageDraw.Draw(im)
        for tx,y,c in zip(('E VOCÊ?','ABRAÇARIA?') if fim else ('POR QUE BORUTO','ATACOU SARADA?'),(68,186),((255,255,255),(0,230,255))):
            dd.text((540,y),tx,font=FT,fill=c,anchor='mm',stroke_width=9,stroke_fill=(0,0,0))
        TIT[fim]=np.array(im)
    o=TIT[fim];a=o[...,3:].astype(np.float32)/255;can=can.copy()
    can[:300]=(can[:300]*(1-a)+o[...,:3]*a).astype(np.uint8)
    return can
def quadro(f):
    tg=f/FPS;i=max(k for k in range(len(sb)) if t[k]<=tg);n=sb[i]['n'];tl=tg-t[i]
    a=area(i,tg)
    if n==9: a=(a*np.array([.62,.66,.95])).astype(np.uint8)
    if n==11 : a=cv2.addWeighted(a,1,np.full_like(a,(40,70,110)),max(0,1-tl/.8),0)
    if n in FX: a=particulas(a,FX[n],tg)
    # corte com entrada curta (troca de bloco)
    if n in (5,11,16,23,25,32,41,45,49) and tl<.22:
        dx=int(W*(1-ease(tl/.22)));prev=area(i-1,t[i]-.01)
        c=prev.copy();c[:,dx:]=a[:,:W-dx];cv2.line(c,(dx,0),(dx,ALT),(255,255,255),8);a=c
    can=fundo(IM[n][0]);can[TOPO:TOPO+ALT]=a
    for t0,du,amp in TREME:
        if t0<=tg<t0+du:
            k=amp*(1-(tg-t0)/du);M=np.float32([[1.04,0,rnd.uniform(-k,k)-W*.02],[0,1.04,rnd.uniform(-k,k)-H*.02]])
            can=cv2.warpAffine(can,M,(W,H),borderMode=cv2.BORDER_REFLECT)
    fl=max([0]+[1-(tg-x)/.18 for x in FLASH if x<=tg<x+.18])
    for x,y in PAG.values():
        tb=t[S[y]]
        if tb<=tg<tb+.12: fl=max(fl,.35*(1-(tg-tb)/.12))
    if n==38: can=cv2.addWeighted(can,1,np.full_like(can,(70,0,120)),max(0,1-tl/1.0),0)
    if fl>0: can=cv2.addWeighted(can,1-fl*.75,np.full_like(can,255),fl*.75,0)
    if n==39:                    # corta pro preto antes de encostar
        v=(tg-(t[i+1]-.45))/.3
        if v>0: can=(can*max(0,1-v)).astype(np.uint8)
    return titulo(can,tg)
# ---------- legendas ----------
def ts(x): return f"0:{int(x//60):02d}:{x%60:05.2f}"
Y='{\\c&H00E6FF&}';B='{\\c&HFFFFFF&}'
grupos=[];g=[]
for k,w in enumerate(legs):
    if g and (len(g)==3 or len(' '.join(legs[j] for j in g+[k]))>15): grupos.append(g);g=[]
    g.append(k)
    if w[-1] in '.,?!:': grupos.append(g);g=[]
if g: grupos.append(g)
ev=[]
for gi,g in enumerate(grupos):
    fim=words[grupos[gi+1][0]][0] if gi+1<len(grupos) else TOTAL
    for q,k in enumerate(g):
        a=words[k][0];b=words[g[q+1]][0] if q+1<len(g) else min(fim,words[k][1]+.5)
        txt=' '.join((Y+legs[j].upper().rstrip('.,:')+B) if j==k else legs[j].upper().rstrip('.,:') for j in g)
        mv=720 if t[S[32]]<=a<t[S[33]] else 820 if t[S[5]]<=a<t[S[6]] else 0   # cena 32: rosto embaixo, legenda sobe
        ev.append(f"Dialogue: 1,{ts(a)},{ts(b)},C,,0,0,{mv},,{txt}")
head="""[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 2
[V4+ Styles]
Format: Name,Fontname,Fontsize,PrimaryColour,SecondaryColour,OutlineColour,BackColour,Bold,Italic,Underline,StrikeOut,ScaleX,ScaleY,Spacing,Angle,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,MarginV,Encoding
Style: C,Anton,215,&H00FFFFFF,&H00FFFFFF,&H00000000,&H00000000,0,0,0,0,100,100,0,0,1,10,2,2,30,30,400,1
[Events]
Format: Layer,Start,End,Style,Name,MarginL,MarginR,MarginV,Effect,Text
"""
open(f'{T}/c.ass','w').write(head+'\n'.join(ev)+'\n')
# ---------- som ----------
N=int(TOTAL*SR)
def put(dst,a,at,vol):
    i=max(int(at*SR),0);m=min(len(a),len(dst)-i)
    if m>0: dst[i:i+m]+=a[:m]*vol
def nota(f,dur,v=1.0):
    x=np.arange(int(dur*SR))/SR;s=sum(np.sin(2*np.pi*f*h*x*(1+.0004*h))*g*np.exp(-x*(1.1+h*.9)) for h,g in ((1,1),(2,.42),(3,.18),(4,.08)))
    return (s*np.minimum(x/.006,1)*v).astype(np.float32)
def piano(a,b):
    out=np.zeros(N,np.float32);nf=lambda m:440*2**((m-69)/12)
    acordes=[(45,57,60,64),(41,53,57,60),(48,55,60,64),(43,55,59,62)]
    x=a;k=0
    while x<b:
        ac=acordes[k%4];put(out,nota(nf(ac[0]),3.4),x,.55)
        for j,m in enumerate((ac[1],ac[2],ac[3],ac[2]+12,ac[3],ac[2])): put(out,nota(nf(m+12 if j==3 and False else m),2.2),x+j*.5,.33)
        x+=3.0;k+=1
    e=np.clip((np.arange(N)/SR-a)/.3,0,1)*np.clip((b-np.arange(N)/SR)/.8,0,1)
    for dly,g in ((.11,.28),(.23,.18),(.37,.1)): 
        n=int(dly*SR);out[n:]+=out[:-n]*g
    return (out*e).astype(np.float32)
trilha=pcm('naruto/musica/trilha_09.mp3');trilha=np.tile(trilha,N//len(trilha)+1)[:N]
def trecho_env(a,b,f=.6):
    x=np.arange(N)/SR;return np.clip((x-a)/f,0,1)*np.clip((b-x)/f,0,1)
tt=lambda n:t[S[n]]
rms=lambda a:float(np.sqrt(np.mean(a[np.abs(a)>1e-3]**2)))
voz=voz*(0.14/rms(voz));voz=np.pad(voz,(0,N-len(voz)))[:N]
mus=np.zeros(N,np.float32)
for a,b in ((0,tt(3)),(tt(28),tt(36)),(tt(49)-.3,TOTAL)):
    p=piano(a,b);mus+=p*(0.035/rms(p))
base=trilha*(0.022/rms(trilha))
mus+=base*(trecho_env(tt(3),tt(28),.5)+trecho_env(tt(36),tt(40),.3)*1.35+trecho_env(tt(41),tt(49),.5)*1.35).astype(np.float32)
# silêncio curto da trilha antes das revelações
for x in (tt(37),tt(44)): mus*=(1-.85*trecho_env(x-.4,x+.05,.08)).astype(np.float32)
sfx=np.zeros(N,np.float32)
st_,wh,ri=(pcm(f'naruto/musica/{x}.wav') for x in ('stinger','whoosh','riser'))
for n,v in ((3,.5),(24,.55),(37,.6),(38,.75),(44,.65),(46,.5)): put(sfx,st_,tt(n),v*.5)
for n in (5,11,16,21,25,41,46): put(sfx,wh,tt(n)-.25,.22)
for x,y in PAG.values(): put(sfx,wh,tt(y)-.1,.16)
put(sfx,wh,tt(35)+.6,.16);put(sfx,ri,max(tt(37)-len(ri)/SR,0),.25)
def grave(f,dur,dec):
    x=np.arange(int(dur*SR))/SR;return (np.sin(2*np.pi*f*x)*np.exp(-x*dec)*np.minimum(x/.004,1)).astype(np.float32)
for n,q in ((4,3),(45,3)):
    for k in range(q): put(sfx,grave(55,.3,14),tt(n)+k*.9,.4);put(sfx,grave(48,.3,16),tt(n)+k*.9+.22,.28)
put(sfx,grave(70,.5,11),tt(40)-.42,.6);put(sfx,nota(146.8,3,1),tt(40),.18)
# sons de cena do roteiro do editor (sintetizados, sem direito autoral)
RG=np.random.default_rng(5)
def lav(src,af):
    r=subprocess.run(['ffmpeg','-v','error','-f','lavfi','-i',src,'-af',af,'-f','f32le','-ac','1','-ar',str(SR),'-'],capture_output=True,check=True)
    return np.frombuffer(r.stdout,np.float32)
def amb(cor,d,filtro,amp,vivo=0.0):
    a=lav(f'anoisesrc=d={d:.2f}:c={cor}:a=0.8:r={SR}:seed=7',filtro+f',afade=t=in:d=0.25,afade=t=out:st={max(d-0.35,0):.2f}:d=0.35').copy()
    if vivo: x=np.arange(len(a))/SR;a*=(1-vivo+vivo*np.sin(2*np.pi*.7*x)**2).astype(np.float32)
    return a*(amp/(float(np.sqrt(np.mean(a**2)))+1e-9))
dd=lambda n:t[S[n]+1]-t[S[n]]
put(sfx,amb('brown',dd(3),'lowpass=f=120',.05),tt(3),1)                              # grave baixo na kunai
el=amb('white',min(dd(8),1.6),'highpass=f=2500,lowpass=f=8000',.03);el*=(RG.random(len(el)//400+1).repeat(400)[:len(el)]>.45);put(sfx,el,tt(8),1)   # chiado elétrico
for n in (9,32,41): put(sfx,amb('pink',dd(n),'bandpass=f=420:w=500',.032 if n==41 else .022,.6),tt(n),1)   # vento
put(sfx,amb('pink',dd(14),'highpass=f=900,lowpass=f=7000',.022),tt(14),1)             # chuva
for k in range(3): put(sfx,amb('brown',.16,'lowpass=f=350',.09),tt(16)+.25+k*.48,1)   # passos
put(sfx,amb('white',.5,'highpass=f=3500',.04),tt(16)+1.5,1)                           # katana
put(sfx,amb('white',.35,'bandpass=f=2800:w=2500',.06),tt(35)+.1,1)                    # lâmina cortando o ar
x=np.arange(int(dd(27)*SR))/SR;gr=(np.sin(2*np.pi*4300*x)*(np.sin(2*np.pi*22*x)>0)*(np.sin(2*np.pi*1.6*x)>.2)*.012).astype(np.float32);put(sfx,gr,tt(27),1)   # grilos
x=np.arange(int(.18*SR))/SR;gota=(np.sin(2*np.pi*(600+2600*x)*x)*np.exp(-x*22)).astype(np.float32);put(sfx,gota,tt(42)+.9,.16)   # gota
mix=voz+mus+sfx;mix=np.tanh(mix*1.25)/1.25
with wave.open(f'{T}/a.wav','wb') as w:
    w.setnchannels(1);w.setsampwidth(2);w.setframerate(SR);w.writeframes((np.clip(mix,-1,1)*32767).astype(np.int16).tobytes())
# ---------- vídeo ----------
if os.environ.get('QUADROS'):
    for x in os.environ['QUADROS'].split(','):
        tg=float(x);Image.fromarray(quadro(int(tg*FPS))).save(f'{T}/q{int(tg*10):05d}.png')
        subprocess.run(['ffmpeg','-v','error','-y','-i',f'{T}/q{int(tg*10):05d}.png','-vf',f"setpts=PTS+{tg}/TB,ass={T}/c.ass",'-frames:v','1',f'{T}/q{int(tg*10):05d}.jpg'],check=True)
    sys.exit()
if os.environ.get('INFO'): print(TOTAL,[(s['n'],round(t[i],1)) for i,s in enumerate(sb)]);sys.exit()
os.makedirs(os.path.dirname(OUT) or '.',exist_ok=True)
p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-i',f'{T}/a.wav',
 '-vf',f'ass={T}/c.ass','-c:v','libx264','-preset','medium','-crf','23','-maxrate','3500k','-bufsize','7000k','-pix_fmt','yuv420p','-c:a','aac','-b:a','160k','-af','loudnorm=I=-14:TP=-1.5','-ar','44100','-movflags','+faststart','-shortest',OUT],stdin=subprocess.PIPE)
for f in range(int(TOTAL*FPS)): p.stdin.write(quadro(f).tobytes())
p.stdin.close();assert p.wait()==0
print('ok',OUT,round(TOTAL,1))
