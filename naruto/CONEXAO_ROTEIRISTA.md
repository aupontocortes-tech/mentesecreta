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

## Bloco de ideias (standby)

Ideias de próximos vídeos vão para o Bloco de ideias do app, **só quando o Thiago pedir**:

`python3 naruto/roteirista/ideia.py --canal ms --titulo "E se ...?" --texto "resumo, ordem das cenas, capa, requisitos"`

- `--listar` mostra o que já está lá (para não repetir).
- O script só acrescenta. Não editar o ramo `dados-ideias` na mão.
- Ideia no bloco NÃO é roteiro aprovado: não entregar em `naruto/roteirista/`, não produzir e não publicar.
- Precisa de acesso ao repositório `aupontocortes-tech/vicecitydiario` (se a sessão não tiver, adicionar).

## REGRA: procurar furos ANTES de produzir (pedido do Thiago, 26/12/2026)

Todo roteiro (dele ou do roteirista), antes de gerar imagem, voz ou vídeo: conferir contra a história do anime e a lógica da própria narração, e mostrar os furos ao Thiago. Ver em especial: quem está vivo ou morto na época; quem está em Konoha e quem ficou de fora (e por quê); poderes e fraquezas; quem venceu quem de verdade; personagem forte ignorado; final que contradiz o começo. Só produzir depois da resposta dele.

**Visual do Time 7 (Shadow Rising):** em toda cena da época atual com Naruto, Sasuke ou Sakura, seguir `naruto/refs/VISUAL_SHADOW_RISING.md` nos prompts.

## REGRA: cena fiel à obra (pedido do Thiago, 31/12/2026)

Os fãs percebem erro. Toda cena que aconteceu de verdade no anime ou no mangá tem que ser conferida NA FONTE (episódio, página ou print) antes de escrever o prompt: roupa e acessórios daquele momento, forma do vilão, golpe, quem estava junto, lugar e o que aconteceu.
- Resenha não basta. Sem a fonte, marcar a cena como "não conferida" e pedir o print ou o trecho ao Thiago ANTES de ele gerar.
- Nunca inventar roupa, golpe ou desfecho. Cena simbólica ou inventada: avisar que é inventada.
- Exemplo do erro: Boruto contra Momoshiki (ep. 65) usa a jaqueta laranja antiga do Naruto, Momoshiki está transformado e o Rasengan gigante é feito com o Naruto.
