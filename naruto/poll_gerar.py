# Gera imagens das cenas pelo Pollinations (grátis, sem conta), com cenário + referências por URL.
# uso: python naruto/poll_gerar.py <id_producao> [n,n,...]
import json,os,sys,time,urllib.parse,urllib.request,subprocess
ID=sys.argv[1];P=f'naruto/producao/{ID}.json';D=f'naruto/uploads/{ID}'
RAW=f'https://raw.githubusercontent.com/aupontocortes-tech/mentesecreta/main/{D}/'
MODS=os.environ.get('MODS','nanobanana,seedream,kontext,gptimage').split(',')
d=json.load(open(P,encoding='utf-8'));SB=d['storyboard']
NS=[int(x) for x in sys.argv[2].split(',')] if len(sys.argv)>2 and sys.argv[2] else [c['n'] for c in SB if c['tipo']=='imagem' and not c.get('imgs') and c['cena']>0]
REFM=[RAW+'ref_madara_1.jpg',RAW+'ref_madara_3.jpg'];REFB=[RAW+'ref_boruto_oficial.jpg',RAW+'ref_boruto_2.jpg']
ok=[];bad={}
for n in NS:
    c=next(x for x in SB if x['n']==n);a=c.get('aparece','')
    refs=[c['cenario']]+(REFM if 'Madara' in a else [])+(REFB if 'Boruto' in a else [])
    pr='Image 1 is the background location. The other images show exactly how the characters look. '+c['prompt'][:1500]
    feito=False
    for m in MODS*4:   # o grátis aceita 1 imagem a cada 45 s por IP: tenta de novo esperando
        q={'model':m,'width':1280,'height':720,'nologo':'true','seed':n,'image':','.join(refs[:4])}
        url='https://image.pollinations.ai/prompt/'+urllib.parse.quote(pr)+'?'+urllib.parse.urlencode(q)
        try:
            dados=urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'mentesecreta/1.0'}),timeout=240).read()
            if len(dados)<20000: raise ValueError('resposta pequena: '+dados[:200].decode('utf8','ignore'))
            f=f'{D}/poll_n{n:02d}_{m}_{int(time.time())}.jpg';open('/tmp/p.bin','wb').write(dados)
            subprocess.run(['convert','/tmp/p.bin[0]','-quality','90',f],check=True)
            c.setdefault('imgs',[]).append(RAW+os.path.basename(f));c['img']=c['imgs'][0];c['faltaOk']=True;c['status']=f'🤖 gerada ({m}): confira'
            json.dump(d,open(P,'w',encoding='utf-8'),ensure_ascii=False,indent=1);ok.append(n);print('OK',n,m,flush=True);feito=True;time.sleep(46);break
        except Exception as e:
            msg=str(e);
            if hasattr(e,'read'):
                try: msg+=' '+e.read()[:200].decode('utf8','ignore')
                except Exception: pass
            print('tentativa',n,m,'->',msg[:250],flush=True);time.sleep(50 if ('402' in msg or '503' in msg) else 5)
    if not feito: bad[n]='falhou em todos'
d.setdefault('log',[]).append({'txt':f'Pollinations: {len(ok)} imagens'+(f'; falharam {sorted(bad)}' if bad else ''),'ok':not bad})
json.dump(d,open(P,'w',encoding='utf-8'),ensure_ascii=False,indent=1);print('RESUMO',len(ok),'falhas',list(bad))
