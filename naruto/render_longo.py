# IMPORTANTE: antes de mexer neste montador, leia naruto/LEIA_ANTES_DE_RENDERIZAR.md (regras obrigatórias do estilo).
# Renderiza vídeo longo: imagens do storyboard com movimento + narração de audio_XX/c. Uso: render_longo.py ID PASTA_AUDIO SAIDA.mp4
import json,sys,os,subprocess,glob,re
ID,AUD,OUT=sys.argv[1:4]
d=json.load(open(f'naruto/producao/{ID}.json'));sb=d['storyboard']
W=json.load(open(f'{AUD}/words.json'));words=W['words'];total=W['total']
# tempo inicial de cada cena pela contagem de palavras
t=[];k=0
for s in sb: t.append(words[k][1]);k+=len(s['trecho'].split())
t.append(total)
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
    A=f'/tmp/r/{tag}A.jpg';B=f'/tmp/r/{tag}B.jpg';pagina(par,A,1);pagina(par,B,2)
    da=round(per*0.45,2);db=round(per-da,2)
    z="min(1.0+0.0006*on,1.12)" if zin else "max(1.12-0.0006*on,1.0)"
    fc=(f"[0:v]scale=1920:1080,fps=25,format=yuv420p[a];[1:v]scale=1920:1080,fps=25,format=yuv420p[b];"
        f"[a][b]xfade=transition=wipeleft:duration=0.25:offset={da}[x];"
        f"[x]scale=2400:1350,zoompan=z='{z}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s=1920x1080:fps=25[z];"
        f"color=white:s=1920x1080:r=25:d={per+0.3},format=rgba,colorchannelmixer=aa=0.55,fade=out:st=0:d=0.15:alpha=1,fade=in:st={da}:d=0.05:alpha=1,fade=out:st={da+0.05}:d=0.2:alpha=1[w];"
        f"[z][w]overlay=shortest=1,format=yuv420p[o]")
    subprocess.run(['ffmpeg','-loglevel','error','-y','-loop','1','-framerate','25','-t',str(da+0.3),'-i',A,'-loop','1','-framerate','25','-t',str(db+0.3),'-i',B,
        '-filter_complex',fc,'-map','[o]','-t',str(per),'-c:v','libx264','-preset','veryfast','-crf','24',out],check=True)
FOC=[(0.5,0.5),(0.3,0.4),(0.7,0.5),(0.5,0.3),(0.4,0.65),(0.65,0.35)]
clips=[];i=0
def clip(src,fr,foco,zin,out):
    fx,fy=foco
    z="min(1.0+0.0008*on,1.22)" if zin else "max(1.22-0.0008*on,1.0)"
    vf=f"scale=2400:1350:force_original_aspect_ratio=increase,crop=2400:1350,zoompan=z='{z}':x='(iw-iw/zoom)*{fx}':y='(ih-ih/zoom)*{fy}':d={fr}:s=1920x1080:fps=25,format=yuv420p"
    subprocess.run(['ffmpeg','-loglevel','error','-y','-loop','1','-framerate','25','-i',src,'-vf',vf,'-frames:v',str(fr),'-c:v','libx264','-preset','veryfast','-crf','27',out],check=True)
LIM=float(os.environ.get('LIMITE','0'))
for n,s in enumerate(sb):
    if LIM and t[n]>LIM: break
    imgs=[local(u) for u in (s.get('imgs') or [])]
    imgs=[p for p in imgs if os.path.exists(p)]
    dur=t[n+1]-t[n]
    if n==0: dur+=t[0]
    if not imgs: Image.new('RGB',(1920,1080),(0,0,0)).save('/tmp/r/blk.jpg');imgs=['/tmp/r/blk.jpg']
    if n%2==0:
        nseg=max(len(imgs),math.ceil(dur/3.0));per=dur/nseg
        for j in range(nseg):
            out=f'/tmp/r/{i:04d}.mp4';clip(imgs[j%len(imgs)],max(int(round(per*25)),8),FOC[i%len(FOC)],(i%2)==0,out);clips.append(out);i+=1
        continue
    pares=[imgs[q:q+2] if len(imgs[q:q+2])==2 else [imgs[q-1],imgs[q]] if q>0 else [imgs[q],imgs[q]] for q in range(0,len(imgs),2)]
    npg=max(len(pares),math.ceil(dur/6.0));per=dur/npg
    for j in range(npg):
        par=pares[j%len(pares)]
        if j>=len(pares): par=par[::-1]
        out=f'/tmp/r/{i:04d}.mp4';clip_pagina(par,per,(i%2)==0,out,f'p{i}');clips.append(out);i+=1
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
        b=min(b,a+1.2) if q==len(idx)-1 else b
        txt=' '.join((('{\\c&H00E6FF&}'+re.sub(r"[{}]","",nw[k]).upper()+'{\\c&HFFFFFF&}') if k==wi else re.sub(r"[{}]","",nw[k]).upper()) for k in idx)
        ev.append(f"Dialogue: 0,{ts(a)},{ts(b)},C,,0,0,0,,{txt}")
open('/tmp/r/c.ass','w').write("[Script Info]\nScriptType: v4.00+\nPlayResX: 1920\nPlayResY: 1080\n[V4+ Styles]\nFormat: Name,Fontname,Fontsize,PrimaryColour,SecondaryColour,OutlineColour,BackColour,Bold,Italic,Underline,StrikeOut,ScaleX,ScaleY,Spacing,Angle,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,MarginV,Encoding\nStyle: C,Anton,84,&H00FFFFFF,&H00FFFFFF,&H00000000,&H00000000,0,0,0,0,100,100,0,0,1,6,2,2,60,60,110,1\n[Events]\nFormat: Layer,Start,End,Style,MarginL,MarginR,MarginV,Effect,Text\n".replace("Layer,Start,End,Style,MarginL","Layer,Start,End,Style,Name,MarginL")+"\n".join(ev)+"\n")
os.makedirs(os.path.dirname(OUT),exist_ok=True)
TR=[t[n] for n in range(1,len(sb)) if sb[n]['cena']!=sb[n-1]['cena'] and t[n]<(LIM or 1e9)]
WH='naruto/musica/whoosh.wav'
if TR and os.path.exists(WH):
    ins=['-i','/tmp/r/narr.wav'];fl=[]
    for k,T in enumerate(TR):
        ins+=['-i',WH];fl.append(f'[{k+1}:a]adelay={int(max(T-0.35,0)*1000)},volume=0.5[w{k}]')
    fc=';'.join(fl)+';[0:a]'+''.join(f'[w{k}]' for k in range(len(TR)))+f'amix=inputs={len(TR)+1}:duration=first:normalize=0[o]'
    subprocess.run(['ffmpeg','-loglevel','error','-y']+ins+['-filter_complex',fc,'-map','[o]','/tmp/r/narr3.wav'],check=True);os.replace('/tmp/r/narr3.wav','/tmp/r/narr.wav')
MUS='naruto/musica/trilha_09.mp3'
if os.path.exists(MUS):
    subprocess.run(['ffmpeg','-loglevel','error','-y','-stream_loop','-1','-i',MUS,'-i','/tmp/r/narr.wav','-filter_complex','[0:a]volume=0.10,aresample=44100,aformat=channel_layouts=mono[m];[1:a]aformat=channel_layouts=mono[v];[m][v]amix=inputs=2:duration=shortest:normalize=0[o]','-map','[o]','-t',str(total),'/tmp/r/narr2.wav'],check=True)
    os.replace('/tmp/r/narr2.wav','/tmp/r/narr.wav')
subprocess.run(['ffmpeg','-loglevel','error','-y','-i','/tmp/r/mudo.mp4','-i','/tmp/r/narr.wav','-vf',(f"drawbox=x=0:y=0:w=iw:h=ih:color=white@0.7:t=fill:enable='{'+'.join(f'between(t,{T:.2f},{T+0.12:.2f})' for T in TR)}'," if TR else '')+'ass=/tmp/r/c.ass','-c:v','libx264','-preset','veryfast','-crf','24','-c:a','aac','-b:a','160k','-shortest',OUT],check=True)
print('ok',OUT,total)
