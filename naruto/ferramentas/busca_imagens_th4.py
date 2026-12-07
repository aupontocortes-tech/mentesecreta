import json,os,subprocess,re,glob
from concurrent.futures import ThreadPoolExecutor
from PIL import Image
import numpy as np
P=json.load(open('pool4f.json'));K=sorted(P);json.dump(K,open('p4keys.json','w'))
os.makedirs('t4',exist_ok=True)
def dl(i):
    f=f't4/{i}.jpg'
    if os.path.exists(f): return
    u0=P[K[i]]['url'];pp=re.search(r'path-prefix=([\w-]+)',u0)
    u=u0.split('/revision')[0]+'/revision/latest/scale-to-width-down/200'+('?path-prefix='+pp.group(1) if pp else '')
    subprocess.run(['curl','-sL','-o',f+'.t',u],timeout=60)
    subprocess.run(['convert',f+'.t[0]','-resize','180x101^','-gravity','center','-extent','180x101',f],capture_output=True)
    try: os.remove(f+'.t')
    except: pass
with ThreadPoolExecutor(24) as ex: list(ex.map(dl,range(len(K))))
def dh(path):
    a=np.asarray(Image.open(path).convert('L').resize((9,8)),dtype=float);return (a[:,1:]>a[:,:-1]).flatten()
U='/home/claude/mentesecreta/naruto/uploads/06_jiraiya-perdeu-a-luta-mas-venceu-o-pain/'
used=[dh(f) for f in glob.glob(U+'*.jpg')]
keep=[];hs=[]
for i in range(len(K)):
    f=f't4/{i}.jpg'
    if not os.path.exists(f): continue
    a=np.asarray(Image.open(f).convert('L'))
    if a.std()<18: continue
    h=dh(f)
    if any((h!=u).sum()<=8 for u in used) or any((h!=u).sum()<=6 for u in hs): continue
    hs.append(h);keep.append(i)
json.dump(keep,open('p4keep.json','w'));print(len(K),len(keep))
