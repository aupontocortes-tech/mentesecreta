import json,subprocess,urllib.parse,time
from concurrent.futures import ThreadPoolExecutor
def q(api,p):
    p['format']='json'
    try: return json.loads(subprocess.run(['curl','-s',api+'?'+urllib.parse.urlencode(p)],capture_output=True,timeout=60).stdout)
    except: return {}
L=['','pt-br/','es/','fr/','it/','de/','pl/','ru/']
KW='Jiraiya Jiraya Nagato Pain Konan Yahiko Fukasaku Shima Kakashi Sakumo Hinata Minato Kushina Shikamaru Tsunade Shizune Choji Chōji Sennin Sage Kyuubi Kurama Myoboku Myōboku Amegakure Hanzo Deva Tendo Shinra Chibaku Rinne Konoha Iruka Gamabunta Asuma Hidan Rinnegan Akatsuki Icha'.split()
old=set(json.load(open('pool2.json')))|set(v['t'] for v in json.load(open('pool3.json')).values())
pool={}
def job(a):
    l,k=a;api=f'https://naruto.fandom.com/{l}api.php';res=[]
    for off in (0,50):
        d=q(api,{'action':'query','generator':'search','gsrnamespace':'6','gsrsearch':k,'gsrlimit':'50','gsroffset':str(off),'prop':'imageinfo','iiprop':'url|size'})
        for p in d.get('query',{}).get('pages',{}).values():
            ii=(p.get('imageinfo') or [{}])[0]
            if ii.get('width',0)>=480 and ii['width']>=ii.get('height',1)*1.25 and p['title'] not in old:
                res.append((l+p['title'],{'url':ii['url'],'w':ii['width'],'t':p['title']}))
    return res
with ThreadPoolExecutor(12) as ex:
    for r in ex.map(job,[(l,k) for l in L for k in KW]):
        for t,v in r: pool[t]=v
# dedupe by url basename
seen={};out={}
for t,v in pool.items():
    b=v['url'].split('/revision')[0].split('/')[-1].lower()
    if b in seen: continue
    seen[b]=1;out[t]=v
print(len(pool),len(out));json.dump(out,open('pool4.json','w'),ensure_ascii=False)
