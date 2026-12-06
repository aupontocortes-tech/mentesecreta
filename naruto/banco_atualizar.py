"""Monta naruto/banco.json (só imagens finais, dos vídeos que o Thiago finalizou): o banco de imagens do canal (só links + etiquetas), a partir das cenas de todos os projetos."""
import json, glob, os, re
NOMES = ['Naruto', 'Boruto', 'Himawari', 'Hinata', 'Kawaki', 'Sarada', 'Sasuke', 'Itachi', 'Kakashi', 'Minato', 'Kushina', 'Kurama', 'Kyuubi',
         'Jiraiya', 'Hiruzen', 'Shikamaru', 'Momoshiki', 'Eida', 'Ada', 'Pain', 'Obito', 'mascarado', 'Mito', 'Shisui', 'Sakura', 'Iruka',
         'Mitsuki', 'Code', 'Isshiki', 'Orochimaru', 'Madara', 'Gaara', 'Tsunade', 'Konohamaru', 'Hokage', 'Konoha']
def tipo(u):
    f = u.rsplit('/', 1)[-1].lower()
    if f.startswith(('manga_', 'cap78_')) or '/man/' in u: return 'mangá'
    if f.startswith('anime_'): return 'anime'
    if f.startswith('ia_') or 'ia' in f.split('_')[:1]: return 'IA'
    if f.startswith('cena'): return 'enviada por você'
    return 'outra'
banco = {}
for p in sorted(glob.glob('naruto/producao/*.json')):
    d = json.load(open(p, encoding='utf-8'))
    # só entra no banco o que foi pro vídeo final: projeto marcado como pronto pelo Thiago (Terminei) ou vídeo feito
    if d.get('videoFeito') is False or not (d.get('prontoParaVideo') or d.get('videoFeito')): continue
    for c in d.get('storyboard', []):
        L = c.get('imgs') or ([c['img']] if c.get('img') else [])
        txt = ' '.join(str(c.get(k, '')) for k in ('trecho', 'midia', 'falta'))
        tags = [n for n in NOMES if re.search(r'\b' + n + r'\b', txt, re.I)]
        desc = (c.get('falta') or c.get('midia') or c.get('trecho') or '')[:140]
        for u in L:
            if not u.startswith('http'): continue
            e = banco.setdefault(u, {'url': u, 'tipo': tipo(u), 'tags': [], 'desc': desc, 'usos': []})
            e['tags'] = sorted(set(e['tags']) | set(tags))
            uso = {'video': d.get('id'), 'titulo': d.get('titulo', ''), 'cena': c.get('n')}
            if uso not in e['usos']: e['usos'].append(uso)
out = sorted(banco.values(), key=lambda e: (e['tags'][:1], e['url']))
json.dump({'total': len(out), 'imagens': out}, open('naruto/banco.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
print('banco:', len(out))
