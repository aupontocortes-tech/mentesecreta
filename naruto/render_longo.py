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
clips=[];i=0
for n,s in enumerate(sb):
    imgs=[local(u) for u in (s.get('imgs') or [])]
    imgs=[p for p in imgs if os.path.exists(p)]
    dur=t[n+1]-t[n]
    if n==0: dur+=t[0]
    if not imgs: imgs=[None]
    per=max(dur/len(imgs),0.4)
    for j,p in enumerate(imgs):
        out=f'/tmp/r/{i:04d}.mp4';fr=max(int(round(per*25)),10)
        if p is None: src=['-f','lavfi','-i','color=c=black:s=1920x1080:r=25']
        else: src=['-loop','1','-framerate','25','-i',p]
        if (i%2)==0: z=f"min(1.0+0.0007*on,1.18)"
        else: z=f"max(1.18-0.0007*on,1.0)"
        vf=f"scale=2400:1350:force_original_aspect_ratio=increase,crop=2400:1350,zoompan=z='{z}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={fr}:s=1920x1080:fps=25,format=yuv420p"
        subprocess.run(['ffmpeg','-loglevel','error','-y']+src+['-vf',vf,'-frames:v',str(fr),'-c:v','libx264','-preset','veryfast','-crf','27',out],check=True)
        clips.append(out);i+=1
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
