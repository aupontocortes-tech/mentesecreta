# Regras de edição — Análise Shinobi (Naruto)

Vale principalmente para os vídeos longos do Naruto. Em outros canais e nos Shorts, só se couber e com o OK do Thiago.

## Estilo aprovado (vídeo "pai ausente")
- Horizontal 16:9, telas divididas de mangá (2 a 4 painéis diagonais), imagens escolhidas no app.
- Imagem inteira (não cortar o que importa); a sobra vira fundo desfocado.
- Nenhuma imagem repetida no vídeo.
- Legenda embaixo: branca, com a palavra falada em amarelo.
- Voz Antonio pt-BR, com pronúncia brasileira dos nomes (Hokage = "Okágue").
- Música "Volatile Reaction" (Kevin MacLeod) bem baixa; crédito na descrição.
- Abertura de 7 a 10 s: frase-gancho forte e quadros trocando a cada frase. Nunca imagem parada. Sem onomatopeia.
- Quando ele pede para corrigir uma parte, mudar só aquela parte.

## Ritmo visual (aulas)
- Algo muda na tela a cada 3 a 5 s: corte, zoom suave, texto entrando, leve movimento.
- Trecho de 20 s com uma imagem só: pelo menos 4 variações (zoom em detalhes, corte, texto).
- Uma imagem pode virar 2 ou 3 planos com zoom em pontos diferentes (aberto → detalhe → outro detalhe).
- Zoom suave, nunca brusco.

## Texto na tela
- Só para números, nomes, datas e frases de impacto. Não repete a narração inteira.
- Curto: 3 a 5 palavras por vez, grande e no meio da tela.
- Mesma fonte e mesma animação de entrada em todo o canal.

## Cortes e transições
- 80% cortes secos.
- Transição só na troca de bloco, na mudança de assunto ou na virada da história.
- Ter uma transição "assinatura" do canal, sempre a mesma nos momentos importantes.

## Sound design (poucos e bem colocados)
- Woosh em cortes ou movimentos importantes.
- Impacto (batida grave) em revelações.
- Riser (som que cresce) antes de uma revelação.
- Ambiente sutil de fundo quando fizer sentido.
- Menos é mais: 2 a 5 efeitos por vídeo, soando natural.

## Material
- Evitar imagens e clipes genéricos que todo mundo usa.
- IA só para preencher lacunas, sempre editada e com a cor do canal.
- IA NUNCA desenha personagem (o Thiago reprovou: os personagens saem ruins). IA só para cenário e objeto (lago, chuva, livro, floresta, vila). Personagem = imagem real do anime/mangá.
- Imagem com personagem que não existe pronta: o Thiago gera no GPT. Por isso o `prompt` de cada caixa amarela é escrito para o GPT, em português, com o nome dos personagens, estilo do anime Naruto Shippuden, 16:9, sem texto.
- DESCRIÇÃO DE TODA CAIXA AMARELA no app tem que ser detalhada para o Thiago achar a imagem certa: quem aparece (com aparência: cabelo, roupa), onde, o que está fazendo, expressão, luz/clima, episódio. Busca em inglês bem específica. Se for texto de edição, dizer 'Texto (feito na edição)' e qual imagem de fundo. Nunca descrição curta tipo 'Naruto calmo'.
- COMO ACHAR IMAGENS (o que funcionou no vídeo 06: de 90 para 285 de 327 cenas):
  1. Wikis de Naruto em 8 idiomas: naruto.fandom.com + /pt-br /es /fr /it /de /pl /ru. Usar a API (api.php): `generator=search` no namespace 6 (arquivos) com nomes de personagens, técnicas e lugares (Jiraiya/Jiraya, Nagato, Pain, Hinata, Minato, Sennin/Sage, Shinra, Amegakure…) e `generator=images` nas páginas dos personagens/arcos. Script: naruto/ferramentas/busca_imagens_pool4.py.
  2. Filtrar: só horizontal (largura ≥ 1,25 × altura, ≥ 480 px), tirar personagens de outros arcos/Boruto, jogos, rascunhos, logos; tirar imagens repetidas (hash da miniatura) e as que já estão no vídeo. Script: busca_imagens_th4.py.
  3. Montar folhas de miniaturas numeradas (120 por folha), OLHAR todas e escolher cena por cena. Nunca escolher pelo nome do arquivo.
  4. Baixar em tamanho cheio (path-prefix do idioma na URL), salvar em uploads/<projeto>/wiki_NNN.jpg, marcar ⚠️ para o Thiago conferir.
  - Bing Imagens dá pouco resultado útil (retratos repetidos). Download de vídeos do anime é bloqueado e arrisca Content ID.
  - Cena de texto (título, código, palavra) = frase de impacto feita na edição, não imagem.

## Shorts
- Gancho falado no começo e título TÊM que bater com o que o Short mostra.
- Títulos chamativos.
- Final direcionando para o vídeo completo, com o link na descrição.

## Cenas sem imagem (app)
- No storyboard, a cena que precisa de imagem gerada/procurada leva `falta` (o que tem que aparecer, em português), `busca` (termos para achar na internet) e, se der, `prompt` (texto para a IA gerar, em inglês). Isso é padrão em todo roteiro novo.
- O app mostra um espaço amarelo "COLE A IMAGEM AQUI" nessa cena, com a descrição, a busca (copiar ou abrir no Google Imagens), o prompt para gerar e o botão de enviar. Cena sem nenhuma imagem também aparece amarela, mesmo sem `falta`. Ao enviar, fica verde.

## Erros que não podem se repetir (vídeo do Minato, 06/12)
- Mesma imagem rodando muito tempo ou repetida: cada imagem fica no máximo ~3 s. Cena longa ganha mais imagens (do banco, da internet ou IA no estilo do anime); só repete a mesma imagem se estiver em movimento de profundidade (zoom/pan contínuo).
- Nada parado: imagem sozinha tem zoom contínuo; quadros encaixados também se movem de leve.
- Fala robótica: a voz é gerada por PARÁGRAFO inteiro (nunca frase cortada no meio), com pausas dramáticas onde o roteiro pede. Legenda e troca de imagem seguem o tempo real de cada palavra.
- Antes de mandar: rodar a checagem automática (checkrep) no vídeo inteiro: nenhum trecho com imagem parada > 2 s nem mesma imagem > 3,6 s (exceto tela final).

## Acertos (referência)
- Vídeo do olho do Boruto: o padrão de qualidade (muitos quadros por cena, telas divididas, transição só nas trocas de parte, frases de impacto, efeitos sonoros, trilha baixa).
- Pai ausente: abertura dinâmica, imagens inteiras sem cortar, sem repetir.

## Narração (regra do Thiago)
- Sempre atenção às PAUSAS e à RESPIRAÇÃO: a narração tem que soar humana, nunca robótica.
- Pausa curta (~0,4 s) entre parágrafos; pausa dramática (~0,9 s) antes de frase de impacto/revelação ([PAUSA] do roteiro).
- Respiro natural depois de frases longas; não emendar frases; não cortar respirações por completo (só encurtar as longas).
- Voz escolhida: Lucas (ElevenLabs), via ELEVENLABS_API_KEY (chave restrita a Texto para fala + Vozes leitura, limite 30.000 créditos/mês).
- Gerar por parágrafo com o contexto do anterior/próximo (previous_text/next_text) para a entonação continuar natural.

- Nada de imagem preto e branco (página de mangá sem cor, página de texto). Só imagem colorida. Conferir saturação antes de montar.

## ACERTO aprovado (vídeo 06, Jiraiya x Pain) — "ficou muito bom": repetir este padrão
- Voz Lucas (ElevenLabs) por trecho com previous/next_text, pausas 0,5 s entre parágrafos e 0,9 s antes de impacto, loudnorm.
- Estilo mangá: páginas de 2-4 quadros (padrão 3,2,4,3,2,3,4), quebra de página na troca de bloco; cada quadro entra quando a fala dele começa (tremida + whoosh).
- Fundo da página = imagem atual desfocada e escurecida em movimento (nada de tela preta); zoom/deslize contínuo em todos os quadros.
- Imagens só coloridas, nenhuma repetida (checagem por hash antes de montar).
- 18 frases de impacto palavra por palavra, chuva em Amegakure, música quase some nas mortes, legenda branca com palavra falada amarela.
- Script: /home/claude/full/build_jm.py (+ tts_j11.py para juntar a voz).

## Capa dos Shorts (estilo do canal)
- 1080x1920. Fonte Anton em itálico: linha 1 branca, linha 2 amarelo→laranja, contorno preto grosso e brilho laranja (igual às capas do canal).
- Texto de 2 a 4 palavras no terço de cima, mas abaixo da borda (começa ~190 px): fora da faixa de baixo, onde o YouTube põe título e botões.
- Personagem com rosto grande no meio/baixo; fundo desfocado da mesma imagem; faixas laranja em cima e embaixo.
- Script: /home/claude/full/capa_style.py. A capa vai em naruto/shorts/NN/capa.jpg e o publicar_short.py envia sozinho.

## Personagem na forma certa do roteiro (13/12/2026, pedido do Thiago)
- Toda imagem tem que mostrar o personagem na FORMA/ÉPOCA que o roteiro fala. Ex.: "Madara com o Dez-Caudas" = só Madara Jinchuuriki (cabelo branco, bandana branca com 2 chifres, UM olho aberto com Rinnegan e o outro fechado, SEM terceiro olho, manto branco com gola preta e magatamas, braços pretos); "Boruto atual" = só Boruto do Two Blue Vortex (bandana com risco, cicatriz no olho direito: olho FECHADO, só abre com o Jougan azul-claro quando a cena pede; olho esquerdo azul, NUNCA Sharingan; camisa branca, capa preta com forro rosa, cintos marrons, katana de cabo branco). Boruto criança ou Madara Edo Tensei/cabelo preto NÃO entram.
- Se não existir imagem do anime naquela forma, o espaço fica amarelo com prompt específico (personagem + cenário) para o Thiago gerar. Toda cena tem prompt e cenário, mesmo as que já têm imagem.
- (13/12/2026) Todo prompt diz a COMPOSIÇÃO: tamanho do plano (close/médio/aberto), ângulo da câmera, lado da tela e direção do olhar, e quanto o personagem ocupa. Regra dos 180°: numa luta, cada personagem fica sempre do mesmo lado (ex.: Madara à esquerda olhando pra direita, Boruto à direita olhando pra esquerda). Imagem que vai pro quadro do mangá tem sobra nas bordas.
- (14/12/2026) Poder com visual fixo: quando um poder aparece em várias cenas (ex.: portal Ōtsutsuki do Boruto), o prompt descreve SEMPRE o mesmo visual, palavra por palavra, pra não mudar de uma imagem pra outra.
- (14/12/2026) Vídeo 07: nunca deixar silêncio total (parece que travou). Pausa dramática = música bem baixa + fundo grave/coração/vento. Vídeo do personagem falando entra JUNTO com a voz. Gancho: narração desde o 1º segundo, golpe com zoom, flash e impacto grave sem chiado.

## Shorts derivados do vídeo longo (regra do Thiago, 14/12/2026, modelo "O sorriso do Madara")
- 9:16 tela cheia, 40 a 50 s, reaproveitando cenas e vozes do vídeo longo. Nunca faixa com fundo borrado: sempre zoom no personagem.
- 1º frame já é a ação mais forte (sem vinheta). Gancho falado logo no começo.
- Roteiro em blocos de tempo: cada bloco diz a cena do vídeo longo e uma PALAVRA-CHAVE grande na tela (ex.: E SORRIU / UZUHIKO / CHEGA DE BRINCAR).
- Legenda no terço de baixo, Anton em caixa alta: narrador branco com palavra-chave amarela, Madara roxo, Boruto ciano.
- Loop: a última frase emenda no primeiro frame. Sem tela final.
- Pausa dramática: música corta, mas fica fundo de suspense (nunca silêncio total).
- Marcar como conteúdo sintético. Título curto e chamativo + #Boruto #Madara #Naruto. Comentário fixado chamando pra luta completa no canal.
- Capa 1080x1920 feita com imagens do próprio app (estilo do canal: Anton itálico branco + amarelo-laranja).

## Checklist de publicação do vídeo longo (14/12/2026, pedido do Thiago) — já sai pronto do sistema
- Descrição: resumo do "e se", parágrafo com os poderes de cada lado, pergunta pra comentar, CAPÍTULOS com os tempos REAIS do vídeo (começa em 0:00), créditos das músicas, aviso de IA, linha de direitos ("Naruto e Boruto pertencem a Masashi Kishimoto, Mikio Ikemoto, Shueisha e Studio Pierrot. Conteúdo de fã."), hashtags.
- Nomes principais (ex.: Madara, Boruto, Dez-Caudas) falados nos primeiros 30 s.
- Tags, conteúdo sintético = Sim, não é para crianças, capa clara e sem vermelho forte.
- Horário: entre 15h e 17h (Brasília), salvo pedido do Thiago. Short em outro horário/dia, com link do longo.
- Comentário fixado com pergunta (ex.: "Se a luta continuasse por mais 1 minuto, quem caía primeiro?"), tela final (inscrição + vídeo do canal que EXISTE) e playlist "E se... (lutas do mundo ninja)": a chave atual do YouTube só envia vídeo, então isso vai pronto num texto pro Thiago colar no Studio (ou renovar a chave com permissão de edição pra fazer sozinho).

## Enquadramento (Shorts e vídeos longos)
- Tela sempre cheia, sem faixa preta, borda ou fundo borrado.
- Imagem larga cortada em vertical: foco sempre no personagem/ação, nunca em céu ou chão vazio.
- Planos abertos: zoom forte no personagem (z≥2) ou pan (câmera anda de um ponto ao outro da imagem).
- Antes de renderizar, conferir frames em contact sheet e corrigir planos vazios.
- Câmera acompanha a ação: em cada plano, mover o corte pelo caminho do movimento (de quem ataca até quem leva o golpe), mostrando todas as partes da cena. Plano parado só quando o personagem já enche a tela.
- Plano curto demais para acompanhar: trocar por imagem em que o personagem já esteja no enquadramento.
- Código: auto-pan em `short.py` (v07) — todo plano de imagem anda pela largura; `f=((x0,y0),(x1,y1))` define o caminho manual.
- Shorts: imagem ocupa ~87% da altura da tela (1680 de 1920 px), centralizada; só as faixas finas de cima e baixo com fundo borrado escuro. Personagem sempre no enquadramento e câmera acompanhando o movimento. (`IMGH=1680` em short.py)
- Pronúncia (voz): "Sakura" = SA-ku-ra (tônica na 1ª sílaba). Já está no mapa de pronúncia dos scripts de voz (`PRON`), vale para todo áudio novo.
- Todo Short cortado de vídeo longo termina com a chamada falada + texto na tela: "Veja o vídeo completo no canal." (voz em naruto/shorts/cta/voz, reaproveitar, não gerar de novo).
- Cortes de longo: narração contínua, sem silêncio entre cenas, sem som de passagem de cena; trocar imagem seco.

## CAPA DOS SHORTS (padrão aprovado em 19/12/2026)
Vertical 1080x1920. Faixa laranja fina no topo e na base. Título grande no topo (fonte itálica pesada, 2 linhas, até ~3 palavras por linha): 1ª linha branca, 2ª linha em gradiente amarelo/laranja, contorno preto grosso e brilho laranja atrás. Fundo escuro desfocado no topo. Abaixo do título, imagem principal grande (personagem em close, emoção forte) ocupando a maior parte da tela. Na base, 2º quadro menor (outro personagem/ação) separado por uma linha diagonal ciano brilhante. Título é uma pergunta/curiosidade curta (ex.: "POR QUE ELE RIU?"). Nada de vermelho, não cobrir o rosto com o texto.

## Erros do vídeo 09 (19/12/2026) — não repetir
- Nunca liberar prévia sem conferir cena por cena se a imagem bate com o que a voz diz (olhar o vídeo, não 3 frames).
- Nunca escolher imagem por termo de busca genérico ("Naruto naruto", "Akatsuki naruto"): escolher olhando a folha de miniaturas, pelo personagem/lugar que o trecho cita.
- "Menino de 12 anos" = Naruto clássico (roupa laranja, Parte 1). Fala de vila = imagem da vila. Fala de membro = aquele membro.
- Akatsuki: só os membros principais (Pain, Konan, Itachi, Kisame, Deidara, Sasori, Kakuzu, Hidan, Zetsu, Tobi). Nada de grupo com gente desconhecida ou Akatsuki antiga.
- Estilo mangá (padrão vídeo 06) em TODO vídeo longo, não tela cheia solta.
- Storyboard no app SEMPRE com: trecho do texto, imagens da cena e o nome de quem aparece em cada imagem (campo `legendas` + `midia`), para o Thiago conferir antes de renderizar.
