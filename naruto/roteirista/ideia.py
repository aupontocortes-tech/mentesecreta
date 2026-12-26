#!/usr/bin/env python3
"""Guarda uma IDEIA no Bloco de ideias do app (ramo dados-ideias do vicecitydiario).
Só ACRESCENTA: nunca apaga nem altera o que já está lá.
Uso: python3 naruto/roteirista/ideia.py --canal ms --titulo "..." --texto "..."  [--listar]
Canais: vcd (Leonida Daily), nv (Nunca Visto), ms (Análise Shinobi), vf (Veil Frequency)."""
import argparse, datetime, json, subprocess, sys, tempfile, time

REPO = 'https://github.com/aupontocortes-tech/vicecitydiario'
p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
p.add_argument('--canal', choices=['vcd', 'nv', 'ms', 'vf'], default='ms')
p.add_argument('--titulo'); p.add_argument('--texto', default=''); p.add_argument('--listar', action='store_true')
a = p.parse_args()
if not a.listar and not (a.titulo or '').strip():
    p.error('falta --titulo')

def git(d, *args):
    return subprocess.run(['git', '-C', d, *args], capture_output=True, text=True)

for tentativa in range(3):
    with tempfile.TemporaryDirectory() as d:
        r = subprocess.run(['git', 'clone', '-q', '--depth', '1', '-b', 'dados-ideias', REPO, d], capture_output=True, text=True)
        if r.returncode:
            sys.exit('Não consegui abrir o bloco (a sessão tem acesso ao repositório vicecitydiario?):\n' + r.stderr)
        arq = f'{d}/ideias.json'
        dados = json.load(open(arq, encoding='utf-8'))
        lista = dados['ideias']
        if a.listar:
            for i in lista: print(i['canal'], '-', i['titulo'])
            sys.exit(0)
        titulo = a.titulo.strip()[:150]
        if any(i['canal'] == a.canal and i['titulo'].lower() == titulo.lower() for i in lista):
            sys.exit('Essa ideia já está no bloco.')
        if len(lista) >= 100:
            sys.exit('O bloco está cheio (100). Avise o Thiago.')
        if len(a.texto) > 6000:
            sys.exit('Texto passou de 6000 caracteres. Encurte.')
        agora = datetime.datetime.now(datetime.timezone.utc)
        lista.insert(0, {'id': str(int(agora.timestamp() * 1000)), 'canal': a.canal, 'titulo': titulo,
                         'texto': a.texto.strip(), 'criado': agora.isoformat(timespec='seconds')})
        json.dump(dados, open(arq, 'w', encoding='utf-8'), ensure_ascii=False)
        git(d, 'add', 'ideias.json')
        c = git(d, 'commit', '-qm', 'Dados: ideias.json')
        if c.returncode: sys.exit(c.stderr)
        # sem --force: se o app gravou no meio do caminho, o envio é recusado e tentamos de novo
        e = git(d, 'push', '-q', 'origin', 'dados-ideias')
        if not e.returncode:
            print('Ideia guardada no bloco.'); sys.exit(0)
        erro = e.stderr
    time.sleep(3)
sys.exit('Não consegui guardar:\n' + erro)
