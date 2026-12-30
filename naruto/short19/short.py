import json,glob,subprocess,re,os,math
from PIL import Image,ImageFilter,ImageDraw,ImageFont,ImageEnhance
os.chdir('/home/claude/mentesecreta');import sys
NOME=sys.argv[1];O='/home/claude/work/'+NOME;os.makedirs(O,exist_ok=True)
CFG=json.load(open(f'naruto/short19/{NOME}.json'));sb=CFG['storyboard'];A='naruto/short19/audio'+NOME[1:]
W=json.load(open(A+'/words.json'));words=W['words'];total=W['total']+1.0
t=[];k=0
for s in sb: t.append(words[k][1]);k+=len(s['trecho'].split())
t[0]=0;t.append(total)
FPS=30;F=ImageFont.truetype('/usr/share/fonts/truetype/google-fonts/ofl/anton/Anton-Regular.ttf',78)
def titulo(im):
    d=ImageDraw.Draw(im)
    for txt,y,c in ((CFG['titulo'],52,(255,255,255)),('NARUTO SHADOW RISING',142,(0,230,255))):
        d.text((540,y),txt,font=F,fill=c,anchor='mm',stroke_width=7,stroke_fill=(0,0,0))
def chamada(im):
    d=ImageDraw.Draw(im);d.rounded_rectangle([90,250,990,520],36,fill=(10,10,14),outline=(255,214,0),width=8)
    G=ImageFont.truetype(F.path,96)
    d.text((540,335),'VÍDEO COMPLETO',font=G,fill=(255,214,0),anchor='mm')
    d.text((500,445),'TOQUE NO LINK ABAIXO',font=ImageFont.truetype(F.path,58),fill=(255,255,255),anchor='mm')
    d.polygon([(825,420),(875,420),(875,450),(900,450),(850,495),(800,450),(825,450)],fill=(255,214,0))
def frames(p):
    if p.endswith('.mp4'):
        d=O+'/clip_'+os.path.basename(p)[:-4];os.makedirs(d,exist_ok=True)
        subprocess.run(['ffmpeg','-v','error','-y','-i',p,'-vf','fps=30',d+'/%04d.jpg'],check=True)
        return [Image.open(x).convert('RGB') for x in sorted(glob.glob(d+'/*.jpg'))]
    return [Image.open(p).convert('RGB')]
enc=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1080x1920','-r','30','-i','-','-c:v','libx264','-preset','veryfast','-crf','22','-pix_fmt','yuv420p',O+'/mudo.mp4'],stdin=subprocess.PIPE)
nf=0;cuts=[]
for n,s in enumerate(sb):
    imgs=s['imgs'];a,b=t[n],t[n+1];per=(b-a)/len(imgs)
    for j,(p,x0,x1) in enumerate(imgs):
        fr=frames(p);ini=int(round((a+j*per)*FPS));fim=int(round((a+(j+1)*per)*FPS));N=fim-ini
        bg=fr[0].resize((int(fr[0].width*1920/fr[0].height),1920));l=(bg.width-1080)//2
        bg=ImageEnhance.Brightness(bg.crop((l,0,l+1080,1920)).filter(ImageFilter.GaussianBlur(25))).enhance(.45)
        for q in range(N):
            u=q/max(N-1,1);u=u*u*(3-2*u);src=fr[min(q,len(fr)-1)]
            z=1.0+0.09*u if (nf//1+j+n)%2==0 else 1.09-0.09*u
            ch=src.height/z;cw=ch*1080/1536;cx=(x0+(x1-x0)*u)*src.width
            lx=min(max(cx-cw/2,0),src.width-cw);ty=(src.height-ch)*0.3
            fg=src.resize((1080,1536),Image.BICUBIC,box=(lx,ty,lx+cw,ty+ch))
            im=bg.copy();im.paste(fg,(0,192));titulo(im)
            if (nf+q)/FPS>total-4.2: chamada(im)
            enc.stdin.write(im.tobytes())
        nf+=N
enc.stdin.close();enc.wait()
# voz
ins=[];fl=[];lab=[];k=0
for jf in sorted(glob.glob(A+'/c/*.json')):
    p=json.load(open(jf))['pausa']
    if p>0: ins+=['-f','lavfi','-t',str(p),'-i','anullsrc=r=44100:cl=mono'];lab.append(f'[{k}:a]');k+=1
    ins+=['-i',jf[:-5]+'.mp3'];fl.append(f'[{k}:a]aresample=44100,aformat=channel_layouts=mono[x{k}]');lab.append(f'[x{k}]');k+=1
subprocess.run(['ffmpeg','-v','error','-y']+ins+['-filter_complex',';'.join(fl)+';'+''.join(lab)+f'concat=n={len(lab)}:v=0:a=1,apad,atrim=0:{total}[o]','-map','[o]',O+'/voz.wav'],check=True)
sfx=[('naruto/musica/stinger.wav',0.0,.7),('naruto/musica/whoosh.wav',t[3]-.3,.5),('naruto/musica/stinger.wav',t[len(sb)-2],.7)]
ins=['-i',O+'/voz.wav'];fl=[]
for i,(f,T,v) in enumerate(sfx): ins+=['-i',f];fl.append(f'[{i+1}:a]aformat=channel_layouts=mono,adelay={int(T*1000)},volume={v}[e{i}]')
ins+=['-stream_loop','-1','-i','naruto/musica/trilha_09.mp3']
fl.append(f'[4:a]aformat=channel_layouts=mono,volume=0.10,afade=t=out:st={total-1.5}:d=1.5[m]')
subprocess.run(['ffmpeg','-v','error','-y']+ins+['-filter_complex',';'.join(fl)+';[0:a][e0][e1][e2][m]amix=inputs=5:duration=first:normalize=0[o]','-map','[o]','-t',str(total),O+'/mix.wav'],check=True)
# legenda
def ts(x): return f"0:{int(x//60):02d}:{x%60:05.2f}"
nw=[w for w,_ in words];G=[];cur=[]
for i,w in enumerate(nw):
    if cur and (len(cur)==3 or len(' '.join(nw[x] for x in cur+[i]))>15 or nw[cur[-1]].endswith(('.','?','!',':'))): G.append(cur);cur=[]
    cur.append(i)
G.append(cur);ev=[]
for g in G:
    for q,i in enumerate(g):
        a=words[i][1];b=words[i+1][1] if i+1<len(words) else total
        if q==len(g)-1: b=min(b,a+0.9)
        tx=' '.join(('{\\c&H00E6FF&}'+nw[x].upper()+'{\\c&HFFFFFF&}') if x==i else nw[x].upper() for x in g)
        ev.append(f"Dialogue: 0,{ts(a)},{ts(b)},C,,0,0,0,,{tx}")
open(O+'/c.ass','w').write("[Script Info]\nScriptType: v4.00+\nPlayResX: 1080\nPlayResY: 1920\n[V4+ Styles]\nFormat: Name,Fontname,Fontsize,PrimaryColour,SecondaryColour,OutlineColour,BackColour,Bold,Italic,Underline,StrikeOut,ScaleX,ScaleY,Spacing,Angle,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,MarginV,Encoding\nStyle: C,Anton,215,&H00FFFFFF,&H00FFFFFF,&H00000000,&H00000000,0,0,0,0,100,100,0,0,1,10,2,2,30,30,400,1\n[Events]\nFormat: Layer,Start,End,Style,Name,MarginL,MarginR,MarginV,Effect,Text\n"+"\n".join(ev)+"\n")
subprocess.run(['ffmpeg','-v','error','-y','-i',O+'/mudo.mp4','-i',O+'/mix.wav','-vf',f'ass={O}/c.ass','-c:v','libx264','-preset','veryfast','-crf','23','-c:a','aac','-b:a','160k','-movflags','+faststart','-t',str(total),O+'/short.mp4'],check=True)
print(total,[round(x,1) for x in t])
# capa
def corte(p,cx,w,h,cy=.3):
    im=Image.open(p).convert('RGB');r=max(w/im.width,h/im.height);im=im.resize((int(im.width*r)+1,int(im.height*r)+1),Image.LANCZOS)
    x=int(min(max(cx*im.width-w/2,0),im.width-w));y=int((im.height-h)*cy);return im.crop((x,y,x+w,y+h))
U='naruto/uploads/19_prenderam-um-clone-de-hashirama/'
C1,C2,P1,X1,P2,X2=CFG['capa']
c=corte(P1,X1,1080,1920).filter(ImageFilter.GaussianBlur(20))
top=corte(P1,X1,1080,1200);mm=Image.new('L',top.size,255)
for yy in range(120): ImageDraw.Draw(mm).line([(0,yy),(1080,yy)],fill=int(255*yy/120))
c.paste(top,(0,330),mm)
low=corte(P2,X2,1080,700);m=Image.new('L',(1080,1920),0);ImageDraw.Draw(m).polygon([(0,1420),(1080,1260),(1080,1920),(0,1920)],fill=255)
full=Image.new('RGB',(1080,1920));full.paste(low,(0,1220));c.paste(full,(0,0),m)
d=ImageDraw.Draw(c);d.line([(0,1420),(1080,1260)],fill=(0,230,255),width=16)
sh=Image.new('L',(1080,1920),0);ImageDraw.Draw(sh).rectangle([0,0,1080,480],fill=170);c=Image.composite(Image.new('RGB',c.size,(0,0,0)),c,sh.filter(ImageFilter.GaussianBlur(90)))
def texto(txt,y,size,grad):
    global c
    f=ImageFont.truetype('/usr/share/fonts/truetype/google-fonts/ofl/anton/Anton-Regular.ttf',size);L=Image.new('RGBA',(1400,480),(0,0,0,0));dd=ImageDraw.Draw(L)
    dd.text((700,240),txt,font=f,anchor='mm',fill=(0,0,0),stroke_width=18,stroke_fill=(0,0,0))
    mk=Image.new('L',L.size,0);ImageDraw.Draw(mk).text((700,240),txt,font=f,anchor='mm',fill=255)
    g=Image.new('RGB',L.size,(255,255,255))
    if grad:
        gd=ImageDraw.Draw(g)
        for yy in range(480):
            u=min(max((yy-140)/200,0),1);gd.line([(0,yy),(1400,yy)],fill=(255,int(232-112*u),int(30-30*u)))
    L.paste(g,(0,0),mk);L=L.transform(L.size,Image.AFFINE,(1,0.18,-43,0,1,0),Image.BICUBIC)
    c.paste(L,(540-700,y-240),L)
texto(C1,150,180,False);texto(C2,355,240 if len(C2)<7 else 200,True)
d=ImageDraw.Draw(c);d.rectangle([0,0,1080,18],fill=(255,130,0));d.rectangle([0,1902,1080,1920],fill=(255,130,0))
c.save(O+'/capa.jpg',quality=93)
