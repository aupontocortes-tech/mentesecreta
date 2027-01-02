# COMO FAZER UM SHORT CORTANDO O VÍDEO LONGO (Análise Shinobi) — regra (20/12/2026)
Só fazer Short quando ele pedir.
1. Trecho: 40–60 s do próprio longo, com começo, meio e fim. Um dos momentos mais fortes (revelação, virada ou piada). Se o roteiro marcar o trecho, usar esse.
2. Gancho nos 2 primeiros segundos: funciona sozinho, começa direto no fato, texto grande na tela. Se a 1ª frase pedir contexto, reescrever/regravar essa frase.
3. 9:16: clipe ~80% da tela, faixa borrada fina em cima e embaixo. Não cortar demais o personagem.
4. Ritmo: algo muda a cada 4–7 s (corte, zoom ou texto). Nunca imagem parada.
5. Legenda: terço de baixo, máx. 3 palavras, caixa alta, palavra-chave amarela. Nunca vermelho.
6. Final (atualizado 25/12): loop SÓ quando a última frase puxa a primeira naturalmente; senão, terminar com a conclusão ou uma pergunta.
7. Mesma trilha do canal, baixa. Whoosh no corte forte e stinger na revelação: só 2–3 no total. Zoom suave em clipe parado por mais de 4 s.
8. Chamada pro longo: "Vídeo relacionado" no Studio + comentário fixado com o link do vídeo completo.
9. Publicação: ~5 hashtags, horário diferente do longo.
10. Antes de entregar: assistir inteiro, nenhuma palavra cortada, legenda legível no celular.
11. Cada Short com corte e estrutura diferente do anterior.
12. VOZ (aprovado 20/12): o Short cortado do longo usa a PRÓPRIA narração do longo (pedaços em naruto/audio_NN/c, concatenados com as pausas), cortada no trecho. Mesma voz, pronúncia já aprovada, não gasta crédito. Nunca usar áudio de render de teste (o n0.wav antigo só tinha 80 s e o Short saiu mudo). Antes de entregar, medir o volume do áudio do Short e confirmar que NÃO está mudo.
13. Quantidade: qualidade acima de quantidade; escolher só trechos fortes (uns 7–8 por vídeo longo). Cada Short começa/termina em fim de frase e entrega a resposta do gancho antes do fim.
13b. A IMAGEM TEM QUE MOSTRAR O QUE ESTÁ SENDO DITO, principalmente nos primeiros segundos (correção do Thiago, 22/12): se a fala é "o redemoinho se abre", o redemoinho aparece abrindo na tela. Usar o clipe de vídeo da cena quando existir (naruto/uploads/.../grok_*.mp4), nunca trocar por foto parada de outra coisa; conferir nome/personagem de cada imagem contra a frase antes de entregar.
14. REGRA PRINCIPAL — TAMANHO DA LEGENDA (20/12, medido no Short de referência "Onde a história da Sakura vira"): legenda GRANDE. No ASS (PlayRes 1080x1920): fonte Anton, Fontsize 156 (NÃO 92: no ASS o Fontsize é a altura da linha, não do glifo; 92 saía ~1,6x menor que a referência), contorno preto 10, MarginV 400, alinhamento 2 (centro embaixo), margens laterais 30. Resultado: 3 palavras ocupam ~80–87% da largura e o centro do texto fica a ~75% da altura (terço de baixo). Palavra falada em amarelo, resto branco, máx. 3 palavras, caixa alta, uma linha só (se estourar a largura, agrupar menos palavras). Vale para TODO Short de TODOS os canais daqui pra frente. Conferir em um quadro antes de entregar que a legenda tem o tamanho da referência. Os 7 Shorts já feitos do vídeo 09 ficam como estão (ele disse para não refazer).
15. ENTREGA NO APP (20/12): todo Short já sai COM CAPA (padrão 19/12) e, quando o Thiago disser que está tudo certo, vai direto pro app (pasta naruto/shorts/NN com short.mp4 + capa.jpg + meta.json, estado "manual", sem publicar). Se algum Short aprovado estiver sem capa, colocar a capa no app na hora. Nunca esperar ele pedir de novo. Publicar só quando ele pedir.
16. COMO "MANDAR PRO APP" FUNCIONA DE VERDADE (20/12): além de naruto/shorts/NN (short.mp4, capa.jpg, meta.json estado "manual"), copiar short.mp4 e capa.jpg para o repo do app em painel/prev/NN.mp4 e painel/prev/NN.jpg (é de lá que o app mostra a capa e o botão Ver vídeo) e dar push. Sem isso a capa não aparece no app. Fazer SEMPRE junto, sem ele ter que pedir. A capa NÃO fica dentro do vídeo: ela é a miniatura do YouTube, enviada na hora de publicar (publicar_short.py).
17. TEM QUE DAR PARA ENTENDER SOZINHO (correção do Thiago, 25/12): quem não viu o longo precisa entender. Nos primeiros 3 s dizer quem é e o que aconteceu; uma ideia só por Short. Hipótese começa FALANDO "E se..."; NÃO deixar "TEORIA"/"HIPÓTESE" escrito na tela. Se o trecho for confuso, gravar uma frase de abertura nova (avisar o gasto de crédito antes).
18. PROMPTS DE IMAGEM (Thiago, 25/12): sempre bem detalhados, dizendo a ÉPOCA/arco do anime e o episódio, a idade e a roupa dos personagens naquele período, o cenário da época e o que NÃO pode aparecer (ex.: rostos na montanha antes de existirem).
19. PADRÃO DE LETRAS (Thiago, 01/01/2027: "edição é regra"). Antes de entregar QUALQUER Short, comparar um quadro com os Shorts já feitos (painel/prev) e deixar igual: imagem em 1080x1536 a partir de y=192 (80%); título em 2 linhas no topo, Anton, 1ª branca e 2ª ciano, contorno preto, grande (a linha maior com ~65% da largura; PIL 112); legenda Anton 215, contorno 10, MarginV 400, até 3 palavras / 15 letras, palavra falada em amarelo; SEM textos extras no meio da tela, sem faixas coloridas.

## REGRA (Thiago, 01/01/2027) — vale para todo vídeo, longo ou Short
Se ainda há imagem para trocar, NÃO renderizar: esperar as imagens e juntar todos os ajustes num render só. Na dúvida, perguntar antes.

## TÍTULOS (Thiago, 01/01/2027)
Sempre revisar o título antes de fechar: o mais chamativo possível, sem afirmar o que o vídeo não mostra (dúvida vai com interrogação).

## MOVIMENTO NO MOMENTO IMPORTANTE (regra do Thiago, 02/01/2027)
Nos momentos mais importantes de cada vídeo (não só em olho), montar sequência de imagens quase iguais que viram movimento. Escolher as melhores cenas e deixar no app: a imagem 1 (base) pronta quando der e o prompt de cada imagem seguinte (campo "sequencia" do storyboard).
