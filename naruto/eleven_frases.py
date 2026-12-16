# Frases avulsas com a voz oficial (Lucas). Cada item pode trazer 'voz' (outra voz) e 'modelo' (ex.: eleven_v3, que aceita tags como [whispers]).
import os,sys,json,re,base64,time,urllib.request
K=os.environ['K'];VOZ='7lu3ze7orhWaNeSPowWx';D=sys.argv[1]
PRON=[('Sakura','Sákura'),('Pain','Pêin'),('Kyuubi','Kiúbi'),('Gedō','Guedô'),('Myoboku','Miôboku'),('Shinra Tensei','Xínra Tensêi'),('Rinne Tensei','Rínê Tensêi')]
def pron(t):
    for a,b in PRON: t=re.sub(r'\b'+a+r'\b',b,t)
    return t
for it in json.load(open(f'{D}/frases.json')):
    out=f"{D}/{it['id']}.json"
    if os.path.exists(out): continue
    mod=it.get('modelo','eleven_multilingual_v2');VZ=it.get('voz',VOZ)
    vs={'stability':it.get('estabilidade',0.5),'similarity_boost':0.8} if mod=='eleven_v3' else {'stability':0.4,'similarity_boost':0.8,'style':0.35,'use_speaker_boost':True}
    body={'text':pron(it['t']),'model_id':mod,'language_code':'pt','voice_settings':vs}
    for k in range(5):
        try:
            r=urllib.request.Request(f'https://api.elevenlabs.io/v1/text-to-speech/{VZ}/with-timestamps?output_format=mp3_44100_128',data=json.dumps(body).encode(),headers={'xi-api-key':K,'Content-Type':'application/json'})
            j=json.load(urllib.request.urlopen(r,timeout=120));break
        except Exception as e:
            print('erro',e,(e.read()[:300] if hasattr(e,'read') else ''))
            if getattr(e,'code',0) in (400,401,404): j=None;break
            time.sleep(5)
    else: j=None
    if j is None: print('PULADA',it['id']);continue
    open(f"{D}/{it['id']}.mp3",'wb').write(base64.b64decode(j['audio_base64']))
    json.dump({'t':it['t'],'al':j.get('alignment')},open(out,'w'),ensure_ascii=False);print(it['id'])
