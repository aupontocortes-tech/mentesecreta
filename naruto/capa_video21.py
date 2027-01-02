# Capa do vídeo 20 no padrão aprovado (19/12), montada com as cenas. Uso: capa_video20.py SAIDA.jpg
import json,sys
from PIL import Image,ImageDraw,ImageFont,ImageFilter,ImageEnhance
d=json.load(open('naruto/producao/21_itachi-era-traidor-ou-salvador.json'))
I={x['n']:Image.open(x['imgs'][0].split('/main/')[-1]).convert('RGB') for x in d['storyboard'] if x['n'] in (2,22)}
def recorte(im,box,w,h):
    return ImageEnhance.Color(im.crop([int(v) for v in box]).resize((w,h),Image.LANCZOS)).enhance(1.15)
a=I[22];W0,H0=a.size
c=recorte(a,(0,0,W0,H0),1080,1920).filter(ImageFilter.GaussianBlur(25))
top=recorte(a,(0,H0*.08,W0,H0*.08+W0*1150/1080),1080,1150)
m=Image.new('L',top.size,255)
for y in range(110): ImageDraw.Draw(m).line([(0,y),(1080,y)],fill=int(255*y/110))
c.paste(top,(0,290),m)
b=I[2];W1,H1=b.size
w=H1*1080/770;x0=min(max(W1*.57-w/2,0),W1-w)
low=recorte(b,(x0,0,x0+w,H1),1080,770)
full=Image.new('RGB',(1080,1920));full.paste(low,(0,1180))
mk=Image.new('L',(1080,1920),0);ImageDraw.Draw(mk).polygon([(0,1360),(1080,1210),(1080,1920),(0,1920)],fill=255)
c.paste(full,(0,0),mk)
ImageDraw.Draw(c).line([(0,1360),(1080,1210)],fill=(0,230,255),width=16)
sh=Image.new('L',(1080,1920),0);ImageDraw.Draw(sh).rectangle([0,0,1080,470],fill=180)
c=Image.composite(Image.new('RGB',c.size),c,sh.filter(ImageFilter.GaussianBlur(90)))
FP='/usr/share/fonts/truetype/google-fonts/ofl/anton/Anton-Regular.ttf'
def texto(txt,y,larg,grad):
    f=ImageFont.truetype(FP,100);f=ImageFont.truetype(FP,int(100*larg/f.getlength(txt)))
    L=Image.new('RGBA',(1400,520));dd=ImageDraw.Draw(L)
    dd.text((700,260),txt,font=f,anchor='mm',fill=(0,0,0),stroke_width=18,stroke_fill=(0,0,0))
    glow=L.split()[3].filter(ImageFilter.GaussianBlur(16))
    G=Image.new('RGBA',L.size,(255,140,0,0));G.putalpha(glow.point(lambda v:int(v*.8)))
    mk=Image.new('L',L.size,0);ImageDraw.Draw(mk).text((700,260),txt,font=f,anchor='mm',fill=255)
    g=Image.new('RGB',L.size,(255,255,255))
    if grad:
        gd=ImageDraw.Draw(g)
        for yy in range(520):
            u=min(max((yy-170)/180,0),1);gd.line([(0,yy),(1400,yy)],fill=(255,int(232-112*u),int(30-30*u)))
    L.paste(g,(0,0),mk);G.alpha_composite(L)
    G=G.transform(G.size,Image.AFFINE,(1,0.18,-47,0,1,0),Image.BICUBIC)
    c.paste(G,(540-700,y-260),G)
texto('PLANO OU',150,780,False)
texto('SORTE?',440,720,True)
dr=ImageDraw.Draw(c);dr.rectangle([0,0,1080,18],fill=(255,130,0));dr.rectangle([0,1902,1080,1920],fill=(255,130,0))
c.save(sys.argv[1],quality=93)
