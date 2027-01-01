# LEIA ANTES DE RENDERIZAR QUALQUER VÍDEO LONGO (regra, não sugestão)

Vale para todo vídeo do Análise Shinobi. Antes de montar: reler este arquivo e o REGRAS_EDICAO.md. Depois de montar: conferir cada item abaixo. Se faltar um, o vídeo NÃO sai.

1. MISTURA (aprovada 20/12/2026, referência: vídeo MADARA VS BORUTO): cenas alternam NORMAL (imagem em tela cheia com zoom, troca a cada ~3 s) e MANGÁ (2 imagens na diagonal com linha branca: a 1ª ENTRA na esquerda com o lado direito escuro/borrado, depois a 2ª ENTRA com flash e se ENCAIXA). Nunca 3 ou 4 quadros. Feito em naruto/render_longo.py.
2. Cada imagem INTEIRA, sem cortar partes importantes. Sobra preenchida com fundo desfocado.
3. Nada parado: zoom/movimento leve em toda tela. Troca de imagem a cada ~3 s no máximo. Sem repetir imagem.
4. Legenda embaixo, Anton caixa alta, branca, palavra falada em amarelo, contorno preto, até 3 palavras.
5. Frase de impacto grande na tela nos momentos fortes (além da legenda). Sem onomatopeia.
6. Passagem de cena (flash branco rápido + whoosh baixo) em toda troca de parte do roteiro, sem atrapalhar a voz. Se o personagem faz movimento, a câmera acompanha.
6b. Trilha "Volatile Reaction" (Kevin MacLeod) bem baixa, durante o vídeo todo, mais efeitos (whoosh em cortes importantes, impacto em revelações). Nunca silêncio total.
7. Poucas transições, só nas viradas de parte. Abertura (7–10 s) dinâmica, várias imagens trocando.
8. Só imagens coloridas, nenhuma de mangá preto e branco. IA nunca desenha personagem.
9. Nomes com a grafia fonética do roteirista na voz; legenda com a grafia normal.
10. Antes do vídeo inteiro: mostrar um TRECHO de teste de ~40 s. Antes de renderizar: imagens aprovadas por ele no app.
11. Correção pedida = mudar só aquela parte.
12. Créditos de música na descrição.
13. Se ele pedir algo que foge destas regras, AVISAR ANTES de fazer o vídeo: dizer qual regra o pedido quebra e perguntar. Nunca seguir direto.

## ATUALIZAÇÃO 20/12/2026 (aprovada por ele; vale para TODOS os vídeos longos; NUNCA perder)
Feedback do roteirista aprovado. O Claude mesmo marca as cenas lendo o roteiro (não espera marcação):
14. ~70% do vídeo em TELA CHEIA. Quadrinho (2 imagens entrando e encaixando) só com função: comparação, antes/depois, listas (ex.: as 3 coisas, as 3 cartas), revelação.
15. Revelação: RISER subindo antes, meio segundo de silêncio da trilha, STINGER (batida) na revelação + frase de impacto grande no centro.
16. WHOOSH + flash só na troca de assunto/bloco. No máximo 1 efeito por vez.
17. Humor/palavrão leve: zoom rápido no rosto.
18. Abertura fixa: 3 primeiros segundos com o mesmo som e o corte diagonal (assinatura).
19. Tela final de 20 s: vídeo sugerido + inscreva-se, trilha continuando.
20. Nada parado: cena com 1 imagem pega imagens da cena vizinha (troca a cada ~3 s).
21. Cor levemente diferente por bloco (frio na tensão, quente no humor). Legenda: nomes/números maiores; sem legenda nas pausas.
22. Antes do vídeo inteiro: trecho de ~1 min pra ele aprovar.
Tudo isso está implementado em naruto/render_longo.py. Ao mexer no montador, não remover nada disto.

## PADRÃO OFICIAL (aprovado 20/12/2026, trecho v8 do vídeo 09) — "agora você acertou"
Este é o padrão de edição de TODOS os vídeos longos daqui pra frente: regras 1–22 acima, como estão em naruto/render_longo.py (commit "render: marcações...").
23. Quando a cena tiver VÍDEO (clipe) em vez de imagem: usar o clipe no mesmo padrão (tela cheia ou quadrinho entrando/encaixando), câmera acompanhando o movimento do personagem, mesma legenda, mesmos efeitos e trilha. Clipe com fala do personagem entra junto com a voz.

## REGRA (Thiago, 01/01/2027) — vale para todo vídeo, longo ou Short
Se ainda há imagem para trocar, NÃO renderizar: esperar as imagens e juntar todos os ajustes num render só. Na dúvida, perguntar antes.
