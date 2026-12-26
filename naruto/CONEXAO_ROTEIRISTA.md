# Como o roteirista entrega (Análise Shinobi) — atualizado 26/12/2026

O Thiago não copia e cola mais os arquivos. O roteirista entrega tudo em `naruto/roteirista/AAAA-MM-DD_nome/`:

| Arquivo | Para que serve |
|---|---|
| `1-voz.txt` | Narração com grafia fonética. É SEMPRE esta que vai para a voz. |
| `2-editor.md` | Título, prompt da capa, cenas com episódio, efeitos, trilha, descrição. |
| `3-legenda.txt` | O mesmo texto com os nomes certos, para a legenda. |
| `4-voz-em-partes.txt` | Opcional: a voz dividida em partes. |
| `meta.json` | `estado`: `novo` (ninguém pegou) ou `recebido`; `versao`: sobe quando o roteirista corrige. |

## O que o editor (Claude) faz
1. Quando o Thiago falar em roteiro novo: `git pull` e procurar as pastas com `"estado": "novo"`. O texto já foi aprovado por ele; não reescrever.
2. Criar o vídeo em `naruto/producao/` como sempre, usando esses arquivos.
3. Avisar que pegou (o app mostra isso ao Thiago):
   `python3 naruto/roteirista/enviar.py --recebido PASTA --producao ID_DO_VIDEO`
4. Pasta que já tinha sido recebida e voltou para `novo` com `versao` maior = roteiro corrigido. Conferir o que mudou antes de gerar voz de novo (gasta crédito).

## O que o roteirista faz
Só depois que o Thiago disser que está tudo pronto: `python3 naruto/roteirista/enviar.py --help`.

As regras de edição continuam em LEIA_ANTES_DE_RENDERIZAR.md, REGRAS_EDICAO.md e REGRAS_SHORT_CORTE.md. A narração é o conteúdo principal; clipes do anime curtos (copyright). Ver FORMATO_LONGO.md.
