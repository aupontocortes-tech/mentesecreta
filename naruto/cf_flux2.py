# Gera as IMAGENS que faltam com o FLUX.2 da Cloudflare (Workers AI), usando referências:
# imagem 0 = cenário da cena; imagens 1-3 = referências do Madara/Boruto. Grátis dentro do limite diário.
# uso: python naruto/cf_flux2.py <id_producao> [n,n,...]   (sem lista = todos os espaços de imagem vazios)
import json,os,re,sys,time,base64,subprocess,urllib.request
ID=sys.argv[1];P=f'naruto/producao/{ID}.json';D=f'naruto/uploads/{ID}'
RAW=f'https://raw.githubusercontent.com/aupontocortes-tech/mentesecreta/main/{D}/'
MOD=os.environ.get('CF_MOD','@cf/black-forest-labs/flux-2-klein-9b')
tok=os.environ['CF_API_TOKEN'];tok=max(tok.replace('Bearer',' ').replace('"',' ').split(),key=len)
conta=re.search(r'[0-9a-f]{32}',os.environ['CF_ACCOUNT_ID']).group(0)
URL=f'https://api.cloudflare.com/client/v4/accounts/{conta}/ai/run/{MOD}'
d=json.load(open(P,encoding='utf-8'));SB=d['storyboard']
NS=[int(x) for x in sys.argv[2].split(',')] if len(sys.argv)>2 and sys.argv[2] else [c['n'] for c in SB if c['tipo']=='imagem' and not c.get('imgs') and c['cena']>0]
os.makedirs('/tmp/ref',exist_ok=True);os.makedirs(D,exist_ok=True)
def mini(src,nome):   # a Cloudflare pede referências menores que 512x512
    f=f'/tmp/ref/{nome}.png'
    if not os.path.exists(f):
        loc=src if os.path.exists(src) else None
        if not loc: urllib.request.urlretrieve(src,f+'.in');loc=f+'.in'
        subprocess.run(['convert',loc+'[0]','-resize','508x508>',f],check=True)
    return f
REFM=[f'{D}/ref_madara_1.jpg',f'{D}/ref_madara_3.jpg'];REFB=[f'{D}/ref_boruto_oficial.jpg',f'{D}/ref_boruto_2.jpg']
ok=[];bad={}
for n in NS:
    c=next(x for x in SB if x['n']==n);a=c.get('aparece','')
    refs=([('cenario',c['cenario'])] if c.get('cenario') else [])+([('m1',REFM[0]),('m2',REFM[1])] if 'Madara' in a else [])+([('b1',REFB[0]),('b2',REFB[1])] if 'Boruto' in a else [])
    refs=refs[:4]
    guia=('Image 1 is the exact background location to use.'+(' The other images show how the characters must look (same face, hair, clothes, eyes); do not copy their poses or backgrounds.' if len(refs)>1 else '')) if refs else ''
    if c.get('refs'):
        refs=[(f'r{n}_{i}',u) for i,u in enumerate(c['refs'][:4])]
        guia='The reference images show how the characters must look (same face, hair color, eyes, glasses). Do not copy their poses or backgrounds.'
    W_,H_=('720','1280') if d.get('formato')=='short' else ('1280','720')
    cmd=['curl','-s','--max-time','170',URL,'-H',f'Authorization: Bearer {tok}','-F','prompt='+guia+' '+(c.get('prompt_flux') or c['prompt'])[:2500],'-F',f'width={W_}','-F',f'height={H_}']
    for i,(k,src) in enumerate(refs): cmd+=['-F',f'input_image_{i}=@{mini(src,k if k!="cenario" else "cen"+str(n))}']
    out=subprocess.run(cmd,capture_output=True,text=True).stdout
    try: j=json.loads(out);img=j['result']['image']
    except Exception: bad[n]=out[:200];print('FALHOU',n,out[:300],flush=True);
    else:
        f=f'{D}/flux_n{n:02d}_{int(time.time())}.jpg';open('/tmp/o.png','wb').write(base64.b64decode(img))
        subprocess.run(['convert','/tmp/o.png','-quality','90',f],check=True)
        c.setdefault('imgs',[]).append(RAW+os.path.basename(f));c['img']=c['imgs'][0];c['faltaOk']=True;c['status']='🤖 gerada (FLUX.2): confira'
        json.dump(d,open(P,'w',encoding='utf-8'),ensure_ascii=False,indent=1);ok.append(n);print('OK',n,flush=True)
    if bad.get(n) and ('limit' in bad[n].lower() or 'neuron' in bad[n].lower() or '4006' in bad[n]): print('LIMITE DO DIA');break
d.setdefault('log',[]).append({'txt':f'FLUX.2: {len(ok)} imagens geradas'+(f'; falharam {sorted(bad)}' if bad else ''),'ok':not bad})
json.dump(d,open(P,'w',encoding='utf-8'),ensure_ascii=False,indent=1);print('RESUMO',len(ok),'falhas',list(bad))
