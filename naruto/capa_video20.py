# Capa do vídeo 20 no padrão aprovado (19/12), montada com as cenas. Uso: capa_video20.py SAIDA.jpg
import json,sys
from PIL import Image,ImageDraw,ImageFont,ImageFilter,ImageEnhance
d=json.load(open('naruto/producao/20_por-que-boruto-atacou-sarada.json'))
I={s['n']:Image.open(s['imgs'][0].split('/main/')[-1]).convert('RGB') for s in d['storyboard'] if s['n'] in (3,38)}
def recorte(im,box,w,h):
    return ImageEnhance.Color(im.crop([int(v) for v in box]).resize((w,h),Image.LANCZOS)).enhance(1.15)
a=I[38];W0,H0=a.size
c=recorte(a,(0,0,W0,H0),1080,1920).filter(ImageFilter.GaussianBlur(25))
top=recorte(a,(0,H0*.01,W0,H0*.01+W0*1150/1080),1080,1150)          # rosto grande
m=Image.new('L',top.size,255)
for y in range(110): ImageDraw.Draw(m).line([(0,y),(1080,y)],fill=int(255*y/110))
c.paste(top,(0,270),m)
b=I[3];W1,H1=b.size
x0,w=W1*.04,W1*.96
low=recorte(b,(x0,0,x0+w,w*770/1080),1080,770)           # kunai nas costas
full=Image.new('RGB',(1080,1920));full.paste(low,(0,1150))
mk=Image.new('L',(1080,1920),0);ImageDraw.Draw(mk).polygon([(0,1330),(1080,1180),(1080,1920),(0,1920)],fill=255)
c.paste(full,(0,0),mk)
ImageDraw.Draw(c).line([(0,1330),(1080,1180)],fill=(0,230,255),width=16)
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
texto('POR QUE ELE',165,860,False)
texto('FEZ ISSO?',375,930,True)
dr=ImageDraw.Draw(c);dr.rectangle([0,0,1080,18],fill=(255,130,0));dr.rectangle([0,1902,1080,1920],fill=(255,130,0))
c.save(sys.argv[1],quality=93)
