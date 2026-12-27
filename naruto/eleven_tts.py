# Gera narração por trechos com a voz Lucas (ElevenLabs), com tempos por caractere.
import os,sys,json,re,base64,time,urllib.request
K=os.environ['K'];VOZ=sys.argv[2] if len(sys.argv)>2 else '7lu3ze7orhWaNeSPowWx'
D=sys.argv[1];txt=open(f'{D}/narracao.txt').read()
PRON=[('Sakura','Sákura'),('Pain','Pêin'),('Kyuubi','Kiúbi'),('Gedō','Guedô'),('Myoboku','Miôboku'),('Shinra Tensei','Xínra Tensêi'),('Rinne Tensei','Rínê Tensêi'),('Icha Icha','Ítcha Ítcha'),('Preta','Préta'),('Byakugan','Biacugan'),('Rinnegan','Rinegan'),('Uzuhiko','Uzurríco'),('Susanoo','Sussanôo'),('Momoshiki','Momochíqui'),('Hashirama','Rachirama'),('Two Blue Vortex','Tú Blú Vórtex'),('ninjutsu','ninjútsu')]
def pron(t):
    for a,b in PRON: t=re.sub(r'\b'+a+r'\b',b,t)
    return t
paras=[p.strip() for p in txt.split('\n\n') if p.strip()]
chunks=[]
for pi,p in enumerate(paras):
    for q,t in enumerate(p.split('[PAUSA]')):
        t=t.strip()
        if t: chunks.append({'t':t,'pausa':0.9 if q>0 else (0 if pi==0 else 0.5)})
os.makedirs(f'{D}/c',exist_ok=True)
VEL=float(open(f'{D}/velocidade.txt').read()) if os.path.exists(f'{D}/velocidade.txt') else 1.0  # 0.7 a 1.2
for i,c in enumerate(chunks):
    out=f'{D}/c/{i:03d}.json'
    if os.path.exists(out): continue
    body={'text':pron(c['t']),'model_id':'eleven_multilingual_v2','language_code':'pt',
      'voice_settings':{'stability':0.45,'similarity_boost':0.8,'style':0.25,'use_speaker_boost':True,'speed':VEL},
      'previous_text':pron(chunks[i-1]['t']) if i else None,'next_text':pron(chunks[i+1]['t']) if i+1<len(chunks) else None}
    for k in range(5):
        try:
            r=urllib.request.Request(f'https://api.elevenlabs.io/v1/text-to-speech/{VOZ}/with-timestamps?output_format=mp3_44100_128',data=json.dumps(body).encode(),headers={'xi-api-key':K,'Content-Type':'application/json'})
            j=json.load(urllib.request.urlopen(r,timeout=120));break
        except Exception as e:
            print('erro',i,e,getattr(e,'read',lambda:b'')()[:300]);time.sleep(5)
    else: sys.exit('falhou')
    open(f'{D}/c/{i:03d}.mp3','wb').write(base64.b64decode(j['audio_base64']))
    json.dump({'t':c['t'],'pausa':c['pausa'],'al':j.get('alignment')},open(out,'w'),ensure_ascii=False)
    print(i,len(chunks),flush=True)
print('FIM',len(chunks))
