# IMPORTANTE: antes de mexer neste montador, leia naruto/LEIA_ANTES_DE_RENDERIZAR.md (regras obrigatórias do estilo).
# Renderiza vídeo longo: imagens do storyboard com movimento + narração de audio_XX/c. Uso: render_longo.py ID PASTA_AUDIO SAIDA.mp4
import json,sys,os,subprocess,glob,re
ID,AUD,OUT=sys.argv[1:4]
d=json.load(open(f'naruto/producao/{ID}.json'));sb=d['storyboard']
sb=[x for x in sb if not x['trecho'].startswith('CAPA')]   # capa não entra no vídeo
_AT=d.get('marcacoes',{}).get('atos')
if _AT:   # blocos (atos) definidos nas marcações: whoosh e cor só nas viradas
    _b=0
    for _s in sb:
        if _s['n'] in _AT: _b+=1
        _s['cena']=_b
sys.path.insert(0,'naruto')
W=json.load(open(f'{AUD}/words.json'));words=W['words'];total=W['total']
# tempo inicial de cada cena pela contagem de palavras
t=[];k=0
for s in sb: t.append(words[k][1]);k+=len(s['trecho'].split())
t.append(total)
_min=d.get('marcacoes',{}).get('abertura_min',0)   # segura o clipe de abertura, invadindo a cena 2
if _min and t[1]<_min: t[1]=min(_min,t[2]-0.8)
os.makedirs('/tmp/r',exist_ok=True)
def local(u):
    m=re.search(r'/main/(naruto/.+)$',u);return m.group(1) if m else u
from PIL import Image
import math
def cover(p,w,h):
    im=Image.open(p).convert('RGB');r=max(w/im.width,h/im.height)
    im=im.resize((int(im.width*r)+1,int(im.height*r)+1));x=(im.width-w)//2;y=(im.height-h)//2
    return im.crop((x,y,x+w,y+h))
from PIL import ImageFilter,ImageDraw
def fit(p,w,h):
    im=Image.open(p).convert('RGB')
    bg=cover(p,w,h).filter(ImageFilter.GaussianBlur(18))
    r=min(w/im.width,h/im.height);iw,ih=max(int(im.width*r),1),max(int(im.height*r),1)
    bg.paste(im.resize((iw,ih)),((w-iw)//2,(h-ih)//2));return bg
def cover_top(p,w,h):
    im=Image.open(p).convert('RGB');r=max(w/im.width,h/im.height)
    im=im.resize((int(im.width*r)+1,int(im.height*r)+1));x=(im.width-w)//2;y=int((im.height-h)*0.3)
    return im.crop((x,y,x+w,y+h))
def pagina(ps,out,fase=2):
    W,H=1920,1080;M=1100;S=150
    L=[(0,0),(M+S//2,0),(M-S//2,H),(0,H)];R=[(M+S//2,0),(W,0),(W,H),(M-S//2,H)]
    pg=cover(ps[-1],W,H).filter(ImageFilter.GaussianBlur(25)).point(lambda v:int(v*0.45))
    for p,poly in ([(ps[0],L)]+([(ps[1],R)] if fase==2 and len(ps)>1 else [])):
        xs=[q[0] for q in poly];x0,x1=min(xs),max(xs)
        tile=fit(p,x1-x0,H);m=Image.new('L',(W,H),0);ImageDraw.Draw(m).polygon(poly,fill=255)
        full=Image.new('RGB',(W,H));full.paste(tile,(x0,0));pg.paste(full,(0,0),m)
    d=ImageDraw.Draw(pg);d.line([(M+S//2,0),(M-S//2,H)],fill=(240,240,240),width=6)
    d.rectangle([0,0,W-1,H-1],outline=(240,240,240),width=4)
    pg.save(out,quality=92)
def clip_pagina(par,per,zin,out,tag):
    CB=globals()['CB']
    A=f'/tmp/r/{tag}A.jpg';B=f'/tmp/r/{tag}B.jpg';pagina(par,A,1);pagina(par,B,2)
    da=round(per*0.45,2);db=round(per-da,2)
    z="min(1.0+0.0006*on,1.12)" if zin else "max(1.12-0.0006*on,1.0)"
    fc=(f"[0:v]scale=1920:1080,fps=25,format=yuv420p[a];[1:v]scale=1920:1080,fps=25,format=yuv420p[b];"
        f"[a][b]xfade=transition=wipeleft:duration=0.25:offset={da}[x];"
        f"[x]scale=2400:1350,zoompan=z='{z}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s=1920x1080:fps=25[z];"
        f"color=white:s=1920x1080:r=25:d={per+0.3},format=rgba,colorchannelmixer=aa=0.55,fade=out:st=0:d=0.15:alpha=1,fade=in:st={da}:d=0.05:alpha=1,fade=out:st={da+0.05}:d=0.2:alpha=1[w];"
        f"[z][w]overlay=shortest=1,{CB},format=yuv420p[o]")
    subprocess.run(['ffmpeg','-loglevel','error','-y','-loop','1','-framerate','25','-t',str(da+0.3),'-i',A,'-loop','1','-framerate','25','-t',str(db+0.3),'-i',B,
        '-filter_complex',fc,'-map','[o]','-t',str(per),'-c:v','libx264','-preset','veryfast','-crf','24',out],check=True)
FOC=[(0.5,0.5),(0.3,0.4),(0.7,0.5),(0.5,0.3),(0.4,0.65),(0.65,0.35)]
clips=[];i=0;NOMES_EV=[]
def clip(src,fr,foco,zin,out,rate=0.0008,zmax=1.22):
    CB=globals()['CB']
    fx,fy=foco
    z=f"min(1.0+{rate}*on,{zmax})" if zin else f"max({zmax}-{rate}*on,1.0)"
    vf=f"scale=2400:1350:force_original_aspect_ratio=increase,crop=2400:1350,zoompan=z='{z}':x='(iw-iw/zoom)*{fx}':y='(ih-ih/zoom)*{fy}':d={fr}:s=1920x1080:fps=25,{CB},format=yuv420p"
    subprocess.run(['ffmpeg','-loglevel','error','-y','-loop','1','-framerate','25','-i',src,'-vf',vf,'-frames:v',str(fr),'-c:v','libx264','-preset','veryfast','-crf','27',out],check=True)
LIM=float(os.environ.get('LIMITE','0'))
MARC=d.get('marcacoes',{})
QUADRO=set(MARC.get('quadro',[]));HUMOR=set(MARC.get('humor',[]));REV={int(k):v for k,v in MARC.get('revelacao',{}).items()}
CORES=['colorbalance=bs=0.06:bm=0.03','colorbalance=rs=0.05:rm=0.02','colorbalance=bs=0.03,eq=saturation=1.08']
ci=[];c_=0
for n,s_ in enumerate(sb):
    if n and s_['cena']!=sb[n-1]['cena']: c_+=1
    ci.append(c_)
CB=''
for n,s in enumerate(sb):
    if LIM and t[n]>LIM: break
    imgs=[local(u) for u in (s.get('imgs') or [])]
    imgs=[p for p in imgs if os.path.exists(p)]
    dur=t[n+1]-t[n]
    if n==0: dur+=t[0]
    num=s['n'];CB=CORES[ci[n]%len(CORES)]
    if str(num) in MARC.get('nomes',{}) and len(imgs)>=len(MARC['nomes'][str(num)]):   # lista de personagens: 1 imagem por nome, no instante em que o nome é dito
        NM=MARC['nomes'][str(num)];k0=sum(len(x['trecho'].split()) for x in sb[:n]);tw=sb[n]['trecho'].split();ts_=[]
        for key,rot in NM:
            j=next((q for q,w_ in enumerate(tw) if re.sub(r'[^\wÀ-ÿ]','',w_).lower().startswith(key)),None)
            ts_.append(words[k0+j][1] if j is not None else None)
        ts_=[x if x is not None else (ts_[q-1] or t[n])+1.2 for q,x in enumerate(ts_)]
        st=[t[n]]+ts_[1:]+[t[n+1]]
        for q,(key,rot) in enumerate(NM):
            a,b=st[q],st[q+1];out=f'/tmp/r/{i:04d}.mp4'
            clip(imgs[q],max(int(round((b-a)*25)),8),(0.5,0.3),(q%2)==0,out,0.0008,1.12);clips.append(out);i+=1
            NOMES_EV.append((ts_[q],b,rot))
        continue
    if str(num) in MARC.get('bandeja',{}):   # ícones no canto sobre imagens (em vez de tela de infográfico parada)
        import grafico_v10 as G
        ac,fio=MARC['bandeja'][str(num)];G.bandeja(ac,fio,f'/tmp/r/tray{num}.png')
        bg=[local(u) for u in (sb[n-1].get('imgs') or [])[::-1]+(sb[n+1].get('imgs') or []) if os.path.exists(local(u))] if n+1<len(sb) else [local(u) for u in (sb[n-1].get('imgs') or []) if os.path.exists(local(u))]
        nseg=max(2,math.ceil(dur/2.5));per=dur/nseg
        for j in range(nseg):
            o0=f'/tmp/r/{i:04d}a.mp4';out=f'/tmp/r/{i:04d}.mp4'
            clip(bg[j%len(bg)],max(int(round(per*25)),8),FOC[(i+j)%len(FOC)],(j%2)==0,o0,0.0012,1.25)
            subprocess.run(['ffmpeg','-loglevel','error','-y','-i',o0,'-i',f'/tmp/r/tray{num}.png','-filter_complex','overlay=1200:36,format=yuv420p','-c:v','libx264','-preset','veryfast','-crf','24',out],check=True)
            clips.append(out);i+=1
        continue
    if not imgs and num==59:   # FIM falso: cena anterior quase toda, tela FIM só no final (0,6 s)
        import grafico_v10 as G
        G.fazer(59,'/tmp/r/g59.jpg');prev=[local(u) for u in (sb[n-1].get('imgs') or []) if os.path.exists(local(u))]
        o1=f'/tmp/r/{i:04d}.mp4';clip(prev[-1],max(int(round((dur-0.6)*25)),8),(0.5,0.4),True,o1);clips.append(o1);i+=1
        o2=f'/tmp/r/{i:04d}.mp4';clip('/tmp/r/g59.jpg',15,(0.5,0.5),True,o2,0.0,1.0);clips.append(o2);i+=1
        continue
    if not imgs:
        import grafico_v10 as G
        if num==12:   # relógio volta a andar: ponteiro dos segundos em 3 posições
            imgs=[]
            for q,sg in enumerate((12,27,42)): G.relogio(None,sg).save(f'/tmp/r/g12_{q}.jpg',quality=94);imgs.append(f'/tmp/r/g12_{q}.jpg')
        elif G.fazer(num,f'/tmp/r/g{num}.jpg'): imgs=[f'/tmp/r/g{num}.jpg']
    if not imgs: Image.new('RGB',(1920,1080),(0,0,0)).save('/tmp/r/blk.jpg');imgs=['/tmp/r/blk.jpg']
    if imgs[0].endswith('.mp4'):   # clipe de vídeo (Grok): tela cheia, segura o último quadro se a cena for mais longa
        out=f'/tmp/r/{i:04d}.mp4'
        subprocess.run(['ffmpeg','-loglevel','error','-y','-i',imgs[0],'-vf',f"scale=1920:1080:force_original_aspect_ratio=decrease,pad=1920:1080:(ow-iw)/2:(oh-ih)/2,fps=25,tpad=stop_mode=clone:stop_duration={dur:.2f},{CB},format=yuv420p",'-t',f'{dur:.3f}','-an','-c:v','libx264','-preset','veryfast','-crf','24',out],check=True)
        clips.append(out);i+=1;continue
    if num in HUMOR:
        nseg=max(len(imgs),math.ceil(dur/3.0));per=dur/nseg
        for j in range(nseg):
            out=f'/tmp/r/{i:04d}.mp4'
            if j==0: clip(imgs[0],max(int(round(per*25)),8),(0.5,0.35),True,out,0.012,1.45)
            else: clip(imgs[j%len(imgs)],max(int(round(per*25)),8),FOC[i%len(FOC)],(i%2)==0,out)
            clips.append(out);i+=1
        continue
    if num not in QUADRO or len(imgs)<2:
        nseg=max(len(imgs),math.ceil(dur/MARC.get('rapido',{}).get(str(num),3.0)));per=dur/nseg;um=len(imgs)==1
        for j in range(nseg):
            out=f'/tmp/r/{i:04d}.mp4'
            clip(imgs[j%len(imgs)],max(int(round(per*25)),8),FOC[(i+j)%len(FOC)],(j%2)==0,out,0.0016 if um else 0.0008,1.38 if um else 1.22)
            clips.append(out);i+=1
        continue
    pares=[imgs[q:q+2] if len(imgs[q:q+2])==2 else [imgs[q-1],imgs[q]] if q>0 else [imgs[q],imgs[q]] for q in range(0,len(imgs),2)]
    npg=max(len(pares),math.ceil(dur/6.0));per=dur/npg
    for j in range(npg):
        par=pares[j%len(pares)]
        if j>=len(pares): par=par[::-1]
        out=f'/tmp/r/{i:04d}.mp4';clip_pagina(par,per,(i%2)==0,out,f'p{i}');clips.append(out);i+=1
# tela final 20 s
ult=[local(u) for u in (sb[-1].get('imgs') or []) if os.path.exists(local(u))]
from PIL import ImageFont
fb=cover(ult[0],1920,1080).filter(ImageFilter.GaussianBlur(22)).point(lambda v:int(v*0.4)) if ult else Image.new('RGB',(1920,1080),(15,15,20))
d=ImageDraw.Draw(fb)
try: F=ImageFont.truetype(os.path.expanduser('~/.fonts/Anton.ttf'),90);F2=ImageFont.truetype(os.path.expanduser('~/.fonts/Anton.ttf'),60)
except Exception:
    import glob as g_;ff=[x for x in g_.glob('/usr/share/fonts/**/*Anton*',recursive=True)];F=ImageFont.truetype(ff[0],90) if ff else ImageFont.load_default();F2=ImageFont.truetype(ff[0],60) if ff else F
d.text((960,130),"ASSISTA TAMBÉM",font=F,fill=(255,214,0),anchor='mm',stroke_width=5,stroke_fill=(0,0,0))
d.rectangle([140,280,1100,820],outline=(255,255,255),width=6)
d.ellipse([1300,330,1760,790],outline=(255,255,255),width=6)
d.text((1530,880),"INSCREVA-SE",font=F2,fill=(255,255,255),anchor='mm',stroke_width=4,stroke_fill=(0,0,0))
fb.save('/tmp/r/final.jpg',quality=92)
out=f'/tmp/r/{i:04d}.mp4';clip('/tmp/r/final.jpg',500,(0.5,0.5),True,out,0.0002,1.1);clips.append(out);i+=1
open('/tmp/r/l.txt','w').write(''.join(f"file '{c}'\n" for c in clips))
subprocess.run(['ffmpeg','-loglevel','error','-y','-f','concat','-safe','0','-i','/tmp/r/l.txt','-c','copy','/tmp/r/mudo.mp4'],check=True)
# áudio
ins=[];fl=[];lab=[];k=0
for j in sorted(glob.glob(f'{AUD}/c/*.json')):
    p=json.load(open(j))['pausa']
    if p>0: ins+=['-f','lavfi','-t',str(p),'-i','anullsrc=r=44100:cl=mono'];lab.append(f'[{k}:a]');k+=1
    ins+=['-i',j[:-5]+'.mp3'];fl.append(f'[{k}:a]aresample=44100,aformat=channel_layouts=mono[x{k}]');lab.append(f'[x{k}]');k+=1
open('/tmp/r/fc.txt','w').write(';'.join(fl)+';'+''.join(lab)+f'concat=n={len(lab)}:v=0:a=1[o]')
subprocess.run(['ffmpeg','-loglevel','error','-y']+ins+['-filter_complex_script','/tmp/r/fc.txt','-map','[o]','/tmp/r/narr.wav'],check=True)

# legenda: Anton caixa alta, branca, palavra falada em amarelo, até 3 palavras
nw=[w for s_ in sb for w in s_['trecho'].split()]
def ts(x):
    h=int(x//3600);m=int(x%3600//60);return f"{h}:{m:02d}:{x%60:05.2f}"
ev=[]
for g in range(0,len(nw),3):
    idx=list(range(g,min(g+3,len(nw))))
    for q,wi in enumerate(idx):
        a=words[wi][1];b=words[idx[q+1]][1] if q+1<len(idx) else (words[idx[-1]+1][1] if idx[-1]+1<len(words) else total)
        b=min(b,a+0.9) if q==len(idx)-1 else min(b,a+1.0)
        txt=' '.join(((('{\\fs104\\c&H00E6FF&}' if (nw[k][:1].isupper() and k>0 and not nw[k-1].endswith(('.','?','!'))) or any(ch.isdigit() for ch in nw[k]) else '{\\c&H00E6FF&}')+re.sub(r"[{}]","",nw[k]).upper()+'{\\fs84\\c&HFFFFFF&}') if k==wi else re.sub(r"[{}]","",nw[k]).upper()) for k in idx)
        ev.append(f"Dialogue: 0,{ts(a)},{ts(b)},C,,0,0,0,,{txt}")
open('/tmp/r/c.ass','w').write("[Script Info]\nScriptType: v4.00+\nPlayResX: 1920\nPlayResY: 1080\n[V4+ Styles]\nFormat: Name,Fontname,Fontsize,PrimaryColour,SecondaryColour,OutlineColour,BackColour,Bold,Italic,Underline,StrikeOut,ScaleX,ScaleY,Spacing,Angle,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,MarginV,Encoding\nStyle: C,Anton,84,&H00FFFFFF,&H00FFFFFF,&H00000000,&H00000000,0,0,0,0,100,100,0,0,1,6,2,2,60,60,110,1\n[Events]\nFormat: Layer,Start,End,Style,MarginL,MarginR,MarginV,Effect,Text\n".replace("Layer,Start,End,Style,MarginL","Layer,Start,End,Style,Name,MarginL")+"\n".join(ev)+"\n")
os.makedirs(os.path.dirname(OUT),exist_ok=True)
END=(min(LIM,total) if LIM else total)
# usar o fim real da última cena renderizada
END=sum(0 for _ in [0]) or END
LAST=max(n for n in range(len(sb)) if not LIM or t[n]<=LIM);END=t[LAST+1]
TRV=[t[n-1] for n in range(1,len(sb)+1) if sb[n-1]['n'] in REV and t[n-1]<END]
TR=[t[n] for n in range(1,len(sb)) if sb[n]['cena']!=sb[n-1]['cena'] and t[n]<END and all(abs(t[n]-T)>2.0 for T in TRV)]
SFX=[('naruto/musica/stinger.wav',0.0,0.8)]+[('naruto/musica/whoosh.wav',max(T-0.35,0),0.5) for T in TR]
SFX+=[('naruto/musica/riser.wav',max(T-1.3,0),0.45) for T in TRV]+[('naruto/musica/stinger.wav',T,0.8) for T in TRV]
SFX=[x for x in SFX if os.path.exists(x[0])]
TOT=END+20
subprocess.run(['ffmpeg','-loglevel','error','-y','-i','/tmp/r/narr.wav','-af',f'atrim=0:{END},apad,atrim=0:{TOT}','/tmp/r/n0.wav'],check=True)
import fx as FX
RFX=FX.intervalos(sb,t,MARC.get('fx',{}),END);SFX+=FX.sons(RFX)
ins=['-i','/tmp/r/n0.wav'];fl=[]
for k,(fx_,T,vol) in enumerate(SFX):
    ins+=['-i',fx_];fl.append(f'[{k+1}:a]aformat=channel_layouts=mono,adelay={int(T*1000)},volume={vol}[e{k}]')
cortes='+'.join(f'between(t,{T-0.55:.2f},{T:.2f})' for T in TR+TRV) or '0'
MUS='naruto/musica/trilha_09.mp3';mi=len(SFX)+1
ins+=['-stream_loop','-1','-i',MUS]
fl.append(f"[{mi}:a]aformat=channel_layouts=mono,volume=0.10,volume=enable='{cortes}':volume=0,afade=t=out:st={TOT-3}:d=3[m]")
fc=';'.join(fl)+';[0:a]'+''.join(f'[e{k}]' for k in range(len(SFX)))+f'[m]amix=inputs={len(SFX)+2}:duration=first:normalize=0[o]'
subprocess.run(['ffmpeg','-loglevel','error','-y']+ins+['-filter_complex',fc,'-map','[o]','-t',str(TOT),'/tmp/r/narr.wav'],check=True)
# frases de impacto no centro
TXT=[f"Dialogue: 2,{ts(t[n])},{ts(t[n]+2.8)},T,,0,0,0,,{{\\fad(300,500)}}{MARC['texto'][str(sb[n]['n'])]}" for n in range(len(sb)) if str(sb[n]['n']) in MARC.get('texto',{}) and t[n]<END]
FR=[]
for _n,_L in MARC.get('frases',{}).items():
    _i=next(q for q,x in enumerate(sb) if str(x['n'])==_n)
    if t[_i]>=END: continue
    _k0=sum(len(x['trecho'].split()) for x in sb[:_i]);_tw=sb[_i]['trecho'].split();_pos=[]
    for key,_ in _L:
        _j=next((q for q,w_ in enumerate(_tw) if q not in _pos and re.sub(r'[^\wÀ-ÿ]','',w_).lower()==key),None);_pos.append(_j)
    _tm=[words[_k0+q][1] for q in _pos]+[t[_i+1]]
    for q,(key,txt) in enumerate(_L): FR.append(f"Dialogue: 3,{ts(_tm[q])},{ts(_tm[q+1]-0.05)},E,,0,0,0,,{{\\fad(120,150)\\fscx60\\fscy60\\t(0,160,\\fscx100\\fscy100)}}{txt}")
NM_EV=[f"Dialogue: 2,{ts(a)},{ts(b-0.05)},N,,0,0,0,,{{\\fad(100,120)\\fscx70\\fscy70\\t(0,140,\\fscx100\\fscy100)}}{r}" for a,b,r in NOMES_EV if a<END]
imp=[f"Dialogue: 1,{ts(T)},{ts(T+1.8)},I,,0,0,0,,{{\\fad(80,200)}}{REV[sb[n]['n']].upper()}" for n in range(len(sb)) if sb[n]['n'] in REV and t[n]<END for T in [t[n]]]
ass=open('/tmp/r/c.ass').read().replace("[Events]","Style: E,Anton,118,&H00FFFFFF,&H00FFFFFF,&H00000000,&H64000000,0,0,0,0,100,100,2,0,1,9,3,8,80,80,150,1\nStyle: N,Anton,130,&H0000E6FF,&H00FFFFFF,&H00000000,&H64000000,0,0,0,0,100,100,2,0,1,9,3,8,80,80,70,1\nStyle: T,Anton,58,&H00F0F0F0,&H00FFFFFF,&H00000000,&H64000000,0,0,0,0,100,100,2,0,1,5,2,7,60,60,50,1\nStyle: I,Anton,150,&H0000D7FF,&H00FFFFFF,&H00000000,&H64000000,0,0,0,0,100,100,2,0,1,9,4,5,80,80,80,1\n[Events]")
ass='\n'.join(l for l in ass.split('\n') if not l.startswith('Dialogue') or float(l.split(',')[1].split(':')[1])*60+float(l.split(',')[1].split(':')[2])+3600*int(l.split(',')[1].split(':')[0][-1])<END)
ass+="\n"+"\n".join(imp+TXT+FR+NM_EV)+"\n"
# sem legenda durante a frase de impacto
open('/tmp/r/c.ass','w').write(ass)
fl_t=[0.0]+TR
base='/tmp/r/mudo.mp4'
if MARC.get('fx'): FX.aplicar(base,'/tmp/r/fx.mp4',RFX,TOT);base='/tmp/r/fx.mp4'
flash="drawbox=x=0:y=0:w=iw:h=ih:color=white@0.7:t=fill:enable='"+'+'.join(f'between(t,{T:.2f},{T+0.12:.2f})' for T in fl_t)+"',"
subprocess.run(['ffmpeg','-loglevel','error','-y','-i',base,'-i','/tmp/r/narr.wav','-vf',flash+'ass=/tmp/r/c.ass','-c:v','libx264','-preset','veryfast','-crf','24','-c:a','aac','-b:a','160k','-t',str(TOT),OUT],check=True)
print('ok',OUT,total)
