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
def pagina(ps,out):
    W,H,G=1920,1080,16;pg=Image.new('RGB',(W,H),(238,232,218))
    n=len(ps)
    if n==1: R=[(G,G,W-2*G,H-2*G)]
    elif n==2: R=[(G,G,W//2-G-G//2,H-2*G),(W//2+G//2,G,W//2-G-G//2,H-2*G)]
    elif n==3: R=[(G,G,W*6//10-G,H-2*G),(W*6//10+G//2,G,W*4//10-G-G//2,H//2-G-G//2),(W*6//10+G//2,H//2+G//2,W*4//10-G-G//2,H//2-G-G//2)]
    else:
        w2=W//2-G-G//2;h2=H//2-G-G//2
        R=[(G,G,w2,h2),(W//2+G//2,G,w2,h2),(G,H//2+G//2,w2,h2),(W//2+G//2,H//2+G//2,w2,h2)]
    for p,(x,y,w,h) in zip(ps,R):
        pg.paste(Image.new('RGB',(w+12,h+12),(0,0,0)),(x-6,y-6));pg.paste(cover(p,w,h),(x,y))
    pg.save(out,quality=92)
FOC=[(0.5,0.5),(0.3,0.4),(0.7,0.5),(0.5,0.3),(0.4,0.65),(0.65,0.35)]
clips=[];i=0
def clip(src,fr,foco,zin,out):
    fx,fy=foco
    z="min(1.0+0.0008*on,1.22)" if zin else "max(1.22-0.0008*on,1.0)"
    vf=f"scale=2400:1350:force_original_aspect_ratio=increase,crop=2400:1350,zoompan=z='{z}':x='(iw-iw/zoom)*{fx}':y='(ih-ih/zoom)*{fy}':d={fr}:s=1920x1080:fps=25,format=yuv420p"
    subprocess.run(['ffmpeg','-loglevel','error','-y','-loop','1','-framerate','25','-i',src,'-vf',vf,'-frames:v',str(fr),'-c:v','libx264','-preset','veryfast','-crf','27',out],check=True)
for n,s in enumerate(sb):
    imgs=[local(u) for u in (s.get('imgs') or [])]
    imgs=[p for p in imgs if os.path.exists(p)]
    dur=t[n+1]-t[n]
    if n==0: dur+=t[0]
    if not imgs: Image.new('RGB',(1920,1080),(0,0,0)).save('/tmp/r/blk.jpg');imgs=['/tmp/r/blk.jpg']
    srcs=[]
    if s.get('tipo')=='manga' and len(imgs)>=2:
        pgp=f'/tmp/r/pg{n}.jpg';pagina(imgs[:4],pgp);srcs=[pgp]
    else: srcs=imgs
    nseg=max(math.ceil(dur/3.0),len(srcs)) if srcs[0].startswith('/tmp/r/pg') is False else max(math.ceil(dur/3.2),2)
    per=dur/nseg
    for j in range(nseg):
        out=f'/tmp/r/{i:04d}.mp4';fr=max(int(round(per*25)),8)
        clip(srcs[j%len(srcs)],fr,FOC[(i+j)%len(FOC)],(i%2)==0,out);clips.append(out);i+=1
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
os.makedirs(os.path.dirname(OUT),exist_ok=True)
subprocess.run(['ffmpeg','-loglevel','error','-y','-i','/tmp/r/mudo.mp4','-i','/tmp/r/narr.wav','-c:v','copy','-c:a','aac','-b:a','160k','-shortest',OUT],check=True)
print('ok',OUT,total)
