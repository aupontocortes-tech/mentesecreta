# Gráficos do vídeo 10 (relógio, 3 ícones, calendário, agenda, FIM). Gera PNG 1920x1080 por número de cena.
from PIL import Image,ImageDraw,ImageFont,ImageFilter
import math,glob
FP=(glob.glob('/usr/share/fonts/**/Anton*.ttf',recursive=True)+[None])[0]
def F(s): return ImageFont.truetype(FP,s) if FP else ImageFont.load_default()
CY=(0,225,255);GR=(95,98,110);YE=(255,214,0)
def fundo():
    im=Image.new('RGB',(1920,1080),(8,12,22));d=ImageDraw.Draw(im)
    for y in range(1080): d.line([(0,y),(1920,y)],fill=(8+int(14*y/1080),12+int(18*y/1080),22+int(30*y/1080)))
    v=Image.new('L',(1920,1080),0);ImageDraw.Draw(v).ellipse([-300,-300,2220,1380],fill=255);v=v.filter(ImageFilter.GaussianBlur(220))
    return Image.composite(im,Image.new('RGB',(1920,1080),(0,0,0)),v)
def glow(im,fn,cor=CY,r=14):
    L=Image.new('RGB',im.size,(0,0,0));fn(ImageDraw.Draw(L),cor)
    g=L.filter(ImageFilter.GaussianBlur(r));im.paste(Image.eval(g,lambda v:min(255,int(v*1.6))),(0,0),Image.eval(g.convert('L'),lambda v:min(255,v*3)))
    fn(ImageDraw.Draw(im),cor)
def texto(d,xy,t,s,cor=(255,255,255),sw=8):
    d.text(xy,t,font=F(s),fill=cor,anchor='mm',stroke_width=sw,stroke_fill=(0,0,0))
def relogio(txt=None,seg=None,hora=(3,0)):
    im=fundo();cx,cy,R=960,560,330 if txt else 360
    def corpo(d,c):
        d.ellipse([cx-R,cy-R,cx+R,cy+R],outline=c,width=14)
        for k in range(12):
            a=math.radians(k*30-90);r1=R-20;r2=R-(70 if k%3==0 else 45)
            d.line([(cx+r1*math.cos(a),cy+r1*math.sin(a)),(cx+r2*math.cos(a),cy+r2*math.sin(a))],fill=c,width=14 if k%3==0 else 7)
        h,m=hora;ah=math.radians((h%12+m/60)*30-90);am=math.radians(m*6-90)
        d.line([(cx,cy),(cx+R*0.5*math.cos(ah),cy+R*0.5*math.sin(ah))],fill=c,width=22)
        d.line([(cx,cy),(cx+R*0.78*math.cos(am),cy+R*0.78*math.sin(am))],fill=c,width=14)
        d.ellipse([cx-18,cy-18,cx+18,cy+18],fill=c)
        if seg is not None:
            a=math.radians(seg*6-90);d.line([(cx-R*0.15*math.cos(a),cy-R*0.15*math.sin(a)),(cx+R*0.85*math.cos(a),cy+R*0.85*math.sin(a))],fill=YE,width=6)
    glow(im,corpo,(235,235,240),10)
    if txt: texto(ImageDraw.Draw(im),(960,115),txt,150,YE,10)
    return im
def icone(im,cx,cy,tipo,aceso):
    c=CY if aceso else GR
    def f(d,c):
        d.ellipse([cx-200,cy-200,cx+200,cy+200],outline=c,width=10)
        if tipo=='menino':
            d.ellipse([cx-62,cy-70,cx+62,cy+54],outline=c,width=9)
            pts=[(cx-70,cy-30)];xs=-70
            for k in range(7): pts+= [(cx-70+k*23,cy-118-(22 if k%2==0 else -6)),(cx-58+k*23,cy-60)]
            d.line([(cx-70,cy-40),(cx-60,cy-118),(cx-35,cy-72),(cx-12,cy-128),(cx+12,cy-72),(cx+35,cy-122),(cx+62,cy-66),(cx+72,cy-40)],fill=c,width=9)
            for s in (-1,1):
                for k in range(3): d.line([(cx+s*40,cy-6+k*14),(cx+s*66,cy-14+k*17)],fill=c,width=5)
            d.rounded_rectangle([cx-80,cy+74,cx+80,cy+170],radius=30,outline=c,width=9)
        elif tipo=='capa':
            d.polygon([(cx-80,cy-100),(cx-35,cy-135),(cx+35,cy-135),(cx+80,cy-100),(cx+105,cy+150),(cx-105,cy+150)],outline=c,fill=(10,12,18))
            d.polygon([(cx-80,cy-100),(cx-35,cy-135),(cx-12,cy-40),(cx-40,cy+10)],outline=c)
            d.polygon([(cx+80,cy-100),(cx+35,cy-135),(cx+12,cy-40),(cx+40,cy+10)],outline=c)
            d.ellipse([cx-28,cy-95,cx+28,cy-30],outline=c,width=7)
            for (x,y) in ((cx-62,cy+40),(cx+62,cy+70),(cx-48,cy+110)): d.ellipse([x-17,y-11,x+17,y+11],outline=c,width=5)
        else:
            for (x,y,s) in ((cx-92,cy+10,0.8),(cx+92,cy+10,0.8),(cx,cy-20,1.0)):
                d.ellipse([x-38*s,y-70*s,x+38*s,y-70*s+76*s],outline=c,width=8)
                d.pieslice([x-70*s,y+10*s,x+70*s,y+150*s],180,360,outline=c,width=8)
    if aceso: glow(im,f,c,16)
    else: f(ImageDraw.Draw(im),c)
def icones(acesos=(),fio=False,titulo=None):
    im=fundo();xs=(430,960,1490);ty=('menino','capa','grupo');cy=560
    if fio:
        def fi(d,c): d.line([(xs[0]+200,cy),(xs[1]-200,cy)],fill=c,width=10);d.line([(xs[1]+200,cy),(xs[2]-200,cy)],fill=c,width=10)
        glow(im,fi,CY,12)
    for i in range(3): icone(im,xs[i],cy,ty[i],i in acesos)
    if titulo: texto(ImageDraw.Draw(im),(960,130),titulo,110,(255,255,255),8)
    return im
def calendario():
    im=fundo();d=ImageDraw.Draw(im);x0,y0,w,h=360,250,1200,640
    d.rounded_rectangle([x0,y0,x0+w,y0+h],radius=24,fill=(235,235,240),outline=(255,255,255),width=6)
    d.rectangle([x0,y0,x0+w,y0+110],fill=(40,50,80))
    texto(d,(960,y0+55),'4 ANOS',90,YE,6)
    cw=w//7;ch=(h-110)//5
    for r in range(5):
        for c in range(7):
            n=r*7+c+1;xx=x0+c*cw;yy=y0+110+r*ch
            d.rectangle([xx,yy,xx+cw,yy+ch],outline=(160,160,170),width=2)
            d.text((xx+cw//2,yy+ch//2),str(n) if n<=31 else '',font=F(54),fill=(60,60,70),anchor='mm')
            if n<=22: d.line([(xx+20,yy+16),(xx+cw-20,yy+ch-16)],fill=CY,width=8);d.line([(xx+cw-20,yy+16),(xx+20,yy+ch-16)],fill=CY,width=8)
    return im
def agenda():
    im=fundo();d=ImageDraw.Draw(im);x0,y0,w,h=520,110,880,860
    d.rounded_rectangle([x0,y0,x0+w,y0+h],radius=30,fill=(226,204,160),outline=(120,86,40),width=10)
    d.rounded_rectangle([x0-40,y0-30,x0+w+40,y0+34],radius=30,fill=(150,104,52));d.rounded_rectangle([x0-40,y0+h-34,x0+w+40,y0+h+30],radius=30,fill=(150,104,52))
    for i in range(9):
        yy=y0+95+i*85;last=i==8
        d.ellipse([x0+70,yy-30,x0+130,yy+30],fill=(255,140,0) if last else (110,80,40),outline=(60,40,20),width=4)
        d.text((x0+100,yy),str(i+1),font=F(44),fill=(255,255,255),anchor='mm')
        d.rounded_rectangle([x0+170,yy-22,x0+w-70,yy+22],radius=10,fill=(255,140,0) if last else (150,120,80))
        if last: d.text((x0+170+(w-240)//2,yy),'NOVE-CAUDAS',font=F(40),fill=(40,20,0),anchor='mm')
    return im
def fim():
    im=Image.new('RGB',(1920,1080),(0,0,0));d=ImageDraw.Draw(im);d.text((960,540),'FIM',font=F(420),fill=(255,255,255),anchor='mm');return im
def fazer(n,out):
    g={1:lambda:relogio('5 SEGUNDOS',None),12:lambda:relogio(None,23),8:lambda:icones((),titulo='3 COISAS ESTRANHAS'),61:lambda:icones((0,2)),44:lambda:icones((2,)),
       89:lambda:icones((0,1,2),True),64:calendario,95:agenda,59:fim}
    if n not in g: return None
    g[n]().save(out,quality=94);return out

def bandeja(acesos,fio,out):
    im=Image.new('RGB',(1560,440),(10,14,26));xs=(260,780,1300);ty=('menino','capa','grupo')
    if fio:
        def fi(d,c): d.line([(xs[0]+200,220),(xs[1]-200,220)],fill=c,width=12);d.line([(xs[1]+200,220),(xs[2]-200,220)],fill=c,width=12)
        glow(im,fi,CY,12)
    for i in range(3): icone(im,xs[i],220,ty[i],i in acesos)
    im=im.resize((680,192),Image.LANCZOS);m=Image.new('L',im.size,0);ImageDraw.Draw(m).rounded_rectangle([0,0,im.width-1,im.height-1],radius=26,fill=215)
    o=im.convert('RGBA');o.putalpha(m);o.save(out)
