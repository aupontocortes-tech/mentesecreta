#!/usr/bin/env python3
"""Entrega um roteiro aprovado ao editor: os 4 arquivos vão para naruto/roteirista/AAAA-MM-DD_nome/ e aparecem no app (aba Roteiros).

Uso (dentro do repositório mentesecreta, só depois que o Thiago disser que está tudo pronto):
  python3 naruto/roteirista/enviar.py --nome akatsuki-ataca-konoha --formato short \
      --voz V.txt --editor E.md --legenda L.txt --partes P.txt
  Correção de um roteiro já entregue: o mesmo comando com --corrigir.
  Editor avisando que pegou: python3 naruto/roteirista/enviar.py --recebido PASTA --producao ID_DO_VIDEO
"""
import argparse, datetime, json, pathlib, re, subprocess, sys

BASE = pathlib.Path(__file__).resolve().parent
RAIZ = BASE.parent.parent
NOMES = {"voz": "1-voz.txt", "editor": "2-editor.md", "legenda": "3-legenda.txt", "partes": "4-voz-em-partes.txt"}
BRASILIA = datetime.timezone(datetime.timedelta(hours=-3))


def git(*a):
    subprocess.run(["git", "-C", str(RAIZ), *a], check=True)


def publicar(pasta, mensagem, enviar=True):
    git("add", str(pasta))
    git("commit", "-qm", mensagem, "--", str(pasta))
    if not enviar:
        return
    for _ in range(4):  # os robôs também gravam neste repositório
        git("pull", "-q", "--rebase")
        if subprocess.run(["git", "-C", str(RAIZ), "push", "-q", "origin", "HEAD:main"]).returncode == 0:
            return
    sys.exit("Não consegui enviar: o push foi recusado 4 vezes.")


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--nome")
    p.add_argument("--formato", choices=["short", "longo"])
    p.add_argument("--titulo", help="se não vier, é lido da linha 'Título FINAL' do arquivo do editor")
    for k in NOMES:
        p.add_argument("--" + k, type=pathlib.Path)
    p.add_argument("--corrigir", action="store_true")
    p.add_argument("--recebido", metavar="PASTA")
    p.add_argument("--producao", default="")
    p.add_argument("--sem-push", action="store_true", help="só para teste")
    a = p.parse_args()
    agora = datetime.datetime.now(BRASILIA)

    if a.recebido:
        pasta = BASE / pathlib.Path(a.recebido).name
        meta = json.loads((pasta / "meta.json").read_text("utf-8"))
        meta.update(estado="recebido", recebidoEm=agora.isoformat(timespec="seconds"), producao=a.producao or meta.get("producao", ""))
        (pasta / "meta.json").write_text(json.dumps(meta, ensure_ascii=False, indent=1) + "\n", "utf-8")
        publicar(pasta, f"Roteiro recebido pelo editor: {meta['titulo']}", not a.sem_push)
        print("Marcado como recebido:", pasta.name)
        return

    if not (a.nome and a.formato and all(getattr(a, k) for k in NOMES)):
        p.error("faltam --nome, --formato ou um dos 4 arquivos")
    textos = {k: getattr(a, k).read_text("utf-8").strip() for k in NOMES}
    vazios = [k for k, t in textos.items() if not t]
    if vazios:
        sys.exit("Arquivo vazio: " + ", ".join(vazios))
    titulo = a.titulo
    if not titulo:
        m = re.search(r"^\**T[ií]tulo FINAL:?\**:?\s*(.+)$", textos["editor"], re.M | re.I)
        titulo = m and m.group(1).replace("*", "").strip()
    if not titulo:
        sys.exit("Não achei a linha 'Título FINAL' no arquivo do editor. Use --titulo.")

    slug = re.sub(r"[^a-z0-9]+", "-", a.nome.lower()).strip("-")
    existente = next((d for d in sorted(BASE.iterdir(), reverse=True) if d.is_dir() and d.name[11:] == slug), None)
    if existente and not a.corrigir:
        sys.exit(f"Já foi entregue: {existente.name}. Para trocar os arquivos, use --corrigir.")
    if a.corrigir and not existente:
        sys.exit("Não achei a entrega para corrigir.")
    pasta = existente or BASE / f"{agora:%Y-%m-%d}_{slug}"
    antes = json.loads((pasta / "meta.json").read_text("utf-8")) if existente else {}
    pasta.mkdir(exist_ok=True)
    for k, nome in NOMES.items():
        (pasta / nome).write_text(textos[k] + "\n", "utf-8")
    meta = {"titulo": titulo, "formato": a.formato, "versao": antes.get("versao", 0) + 1, "estado": "novo",
            "enviadoEm": agora.isoformat(timespec="seconds"), "producao": antes.get("producao", "")}
    (pasta / "meta.json").write_text(json.dumps(meta, ensure_ascii=False, indent=1) + "\n", "utf-8")
    publicar(pasta, f"Roteiro {'corrigido' if existente else 'novo'} para o editor: {titulo}", not a.sem_push)
    print("Entregue:", f"naruto/roteirista/{pasta.name}")


if __name__ == "__main__":
    main()
