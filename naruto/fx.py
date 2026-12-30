# Efeitos de clima e movimento sobre as cenas (marcacoes.fx = {tipo:[cenas]}). Tipos: chuva neve poeira brasa neblina raio tremor
import os,random,math,subprocess
from PIL import Image,ImageDraw,ImageFilter
W,H,N=960,540,50
def _quadros(tipo,d):
    os.makedirs(d,exist_ok=True);r=random.Random(7)
    qt={'chuva':420,'neve':260,'poeira':110,'brasa':80,'neblina':34}[tipo]
    P=[(r.random(),r.random(),r.random(),r.random()) for _ in range(qt)]
    for f in range(N):
        im=Image.new('RGBA',(W,H),(0,0,0,0));g=ImageDraw.Draw(im);u=f/N
        for x,y,a,b in P:
            if tipo=='chuva':
                v=1+int(a*2.99);yy=((y+u*v*2)%1)*(H+80)-40;xx=(x*(W+120)-yy*0.22)%(W+40)-20;L=16+int(b*30)
                g.line([(xx,yy),(xx-L*0.22,yy+L)],fill=(200,220,255,60+int(b*100)),width=1 if b<0.85 else 2)
            elif tipo=='neve':
                yy=((y+u*(1+int(a*1.99)))%1)*H;xx=x*W+math.sin((u+b)*6.283)*14;s=1+b*2.6
                g.ellipse([xx-s,yy-s,xx+s,yy+s],fill=(255,255,255,110+int(a*130)))
            elif tipo=='poeira':
                yy=(y*H-math.sin((u+a)*6.283)*14);xx=x*W+math.cos((u+b)*6.283)*18;s=0.8+b*1.8
                g.ellipse([xx-s,yy-s,xx+s,yy+s],fill=(255,232,190,int((0.5+0.5*math.sin((u+a)*6.283))*150)))
            elif tipo=='brasa':
                yy=((y-u)%1)*H;xx=x*W+math.sin((u*2+b)*6.283)*16;s=1+b*2
                g.ellipse([xx-s*2.2,yy-s*2.2,xx+s*2.2,yy+s*2.2],fill=(255,110,20,50))
                g.ellipse([xx-s,yy-s,xx+s,yy+s],fill=(255,190,80,int(120+120*a)))
            else:
                xx=((x+u)%1)*W;yy=H*(0.55+y*0.5);rx=90+a*130;ry=26+b*30
                for dx in (-W,0,W): g.ellipse([xx+dx-rx,yy-ry,xx+dx+rx,yy+ry],fill=(190,205,230,26))
        if tipo=='neblina': im=im.filter(ImageFilter.GaussianBlur(22))
        im.save(f'{d}/{f:03d}.png')
def intervalos(sb,t,fx,fim):
    R={}
    for tipo,cenas in fx.items():
        R[tipo]=[(t[n],min(t[n+1],fim)) for n,s in enumerate(sb) if s['n'] in cenas and t[n]<fim]
    return R
def _en(iv): return '+'.join(f'between(t,{a:.2f},{b-0.02:.2f})' for a,b in iv)
def aplicar(mudo,saida,R,tot):
    ins=['-i',mudo];fl=[];v='[0:v]';k=1
    if R.get('tremor'):
        e=_en(R['tremor'])
        fl.append(f"{v}scale=1968:1108,crop=1920:1080:x='24+({e})*20*sin(t*47)':y='14+({e})*11*sin(t*61)'[tr]");v='[tr]'
    for tipo in ('neblina','poeira','brasa','neve','chuva'):
        iv=R.get(tipo)
        if not iv: continue
        d=f'/tmp/fx/{tipo}';_quadros(tipo,d)
        ins+=['-stream_loop','-1','-framerate','25','-i',f'{d}/%03d.png']
        extra=''
        if tipo=='chuva': fl.append(f"{v}eq=brightness=-0.05:saturation=0.85:enable='{_en(iv)}'[fr]");v='[fr]'
        fl.append(f"[{k}:v]scale=1920:1080[s{k}];{v}[s{k}]overlay=shortest=0:eof_action=repeat:enable='{_en(iv)}'[o{k}]");v=f'[o{k}]';k+=1
    if R.get('raio'):   # dois clarões rápidos por cena
        e='+'.join(f'between(t,{a+0.5:.2f},{a+0.58:.2f})+between(t,{a+0.70:.2f},{a+0.80:.2f})' for a,b in R['raio'])
        fl.append(f"{v}drawbox=x=0:y=0:w=iw:h=ih:color=0xCFE0FF@0.55:t=fill:enable='{e}'[rz]");v='[rz]'
    fl.append(f'{v}format=yuv420p[fim]')
    subprocess.run(['ffmpeg','-loglevel','error','-y']+ins+['-filter_complex',';'.join(fl),'-map','[fim]','-t',str(tot),'-c:v','libx264','-preset','veryfast','-crf','22',saida],check=True)
def sons(R):   # chuva e trovão sintetizados (sem direito autoral)
    S=[];os.makedirs('/tmp/fx',exist_ok=True)
    def gera(nome,src,af):
        p=f'/tmp/fx/{nome}.wav';subprocess.run(['ffmpeg','-loglevel','error','-y','-f','lavfi','-i',src,'-af',af,'-ac','1','-ar','44100',p],check=True);return p
    juntos=[]
    for a,b in sorted(R.get('chuva',[])):
        if juntos and a-juntos[-1][1]<0.3: juntos[-1][1]=b
        else: juntos.append([a,b])
    for i,(a,b) in enumerate(juntos):
        S.append((gera(f'ch{i}',f'anoisesrc=d={b-a:.2f}:c=pink:a=0.6',f'highpass=f=700,lowpass=f=7000,afade=t=in:d=0.4,afade=t=out:st={max(b-a-0.5,0):.2f}:d=0.5'),a,0.22))
    if R.get('raio'):
        p=gera('trovao','anoisesrc=d=2.2:c=brown:a=0.9','lowpass=f=220,afade=t=in:d=0.04,afade=t=out:st=0.3:d=1.9')
        S+=[(p,a+0.75,0.6) for a,b in R['raio']]
    return S
