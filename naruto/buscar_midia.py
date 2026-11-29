"""Busca mídia livre (Pixabay, NASA, Wikimedia) e baixa para naruto/midia/<pasta>/.
Uso: python naruto/buscar_midia.py "termo em inglês" pasta [fotos|videos] [n]"""
import os, sys, json, urllib.request, urllib.parse
q, pasta = sys.argv[1], sys.argv[2]
tipo = sys.argv[3] if len(sys.argv) > 3 else "fotos"
n = int(sys.argv[4]) if len(sys.argv) > 4 else 5
key = os.environ["PIXABAY_KEY"]
out = f"naruto/midia/{pasta}"; os.makedirs(out, exist_ok=True)
def get(u): return json.load(urllib.request.urlopen(u, timeout=30))
def baixa(u, nome):
    urllib.request.urlretrieve(u, f"{out}/{nome}")
creditos = []
if tipo == "videos":
    d = get(f"https://pixabay.com/api/videos/?key={key}&q={urllib.parse.quote(q)}&per_page={n}")
    for h in d["hits"]:
        v = h["videos"].get("medium") or h["videos"]["small"]
        baixa(v["url"], f"pixabay_{h['id']}.mp4"); creditos.append(h["pageURL"])
else:
    d = get(f"https://pixabay.com/api/?key={key}&q={urllib.parse.quote(q)}&per_page={n}&image_type=photo&orientation=horizontal")
    for h in d["hits"]:
        baixa(h["largeImageURL"], f"pixabay_{h['id']}.jpg"); creditos.append(h["pageURL"])
open(f"{out}/CREDITOS.txt", "a").write("\n".join(creditos) + "\n")
print(len(creditos), "arquivos em", out)
