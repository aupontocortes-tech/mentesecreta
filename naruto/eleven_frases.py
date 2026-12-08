# Frases avulsas (ganchos/CTA de Shorts) com a voz oficial (Lucas).
import os,sys,json,re,base64,time,urllib.request
K=os.environ['K'];VOZ='7lu3ze7orhWaNeSPowWx';D=sys.argv[1]
PRON=[('Pain','Pêin'),('Kyuubi','Kiúbi'),('Gedō','Guedô'),('Myoboku','Miôboku'),('Shinra Tensei','Xínra Tensêi'),('Rinne Tensei','Rínê Tensêi')]
def pron(t):
    for a,b in PRON: t=re.sub(r'\b'+a+r'\b',b,t)
    return t
for it in json.load(open(f'{D}/frases.json')):
    out=f"{D}/{it['id']}.json"
    if os.path.exists(out): continue
    body={'text':pron(it['t']),'model_id':'eleven_multilingual_v2','language_code':'pt','voice_settings':{'stability':0.4,'similarity_boost':0.8,'style':0.35,'use_speaker_boost':True}}
    for k in range(5):
        try:
            r=urllib.request.Request(f'https://api.elevenlabs.io/v1/text-to-speech/{VOZ}/with-timestamps?output_format=mp3_44100_128',data=json.dumps(body).encode(),headers={'xi-api-key':K,'Content-Type':'application/json'})
            j=json.load(urllib.request.urlopen(r,timeout=120));break
        except Exception as e: print('erro',e);time.sleep(5)
    else: sys.exit('falhou')
    open(f"{D}/{it['id']}.mp3",'wb').write(base64.b64decode(j['audio_base64']))
    json.dump({'t':it['t'],'al':j.get('alignment')},open(out,'w'),ensure_ascii=False);print(it['id'])
