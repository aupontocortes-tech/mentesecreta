# Limites técnicos e feedbacks diretos do Thiago

## Limites do ambiente onde o roteirista rodou (nuvem do Claude)
Podem não valer para o seu ambiente, mas explicam por que algumas coisas foram feitas de certo jeito.
- A nuvem só acessava **GitHub e PyPI**. Ficaram bloqueados: NPS, Pexels, Wikimedia, Edge TTS e HuggingFace. Por isso as licenças dos bancos não puderam ser abertas e conferidas.
- Imagens e clipes só vinham de **arquivos que o Thiago mandava** (ou do computador dele, quando conectado).
- A nuvem **não consegue baixar arquivos pelo navegador/computador do Thiago** (permissão negada): ele precisa baixar os clipes e mandar no chat.
- O acesso ao YouTube Studio funcionou pelo Chrome dele (Claude in Chrome). Banner foi montado em canvas dentro do próprio Studio (lá o fetch de Wikimedia/Google Fonts funcionava) e injetado no campo de arquivo.
- Vozes grátis baixáveis na nuvem: Kokoro e Piper pt_BR (modelos CC0 via GitHub k2-fsa/sherpa-onnx, releases tts-models). Expressividade inferior à pt-BR-AntonioNeural.
- Não foi possível ouvir áudio de vídeos de outros canais (voz e trilha dos concorrentes não foram avaliadas).
- Áudios das aulas foram transcritos automaticamente (podem ter erros; ex.: "Unixio" = "um nicho", "altilares" = "outliers"). Dois áudios de thumbnail ("tambineio cores.mp3", "regra dos terços.mp3") não foram transcritos; valeu o que estava nos prints.

## Pipeline de vídeo (Shorts)
- Havia um pipeline em Python (render3.py / render4.py + JSON de cortes + narr.py) que monta Short com clipes (`src "clip:caminho"`), legenda, título e barra de progresso no estilo do Nunca Visto. Fica no projeto original, em shorts/pica-v3/.
- Na v3 do pica, usamos **trechos em movimento do vídeo original com as letras apagadas**.

## Feedbacks diretos do Thiago (siga sempre)
1. **Voz robótica é reprovada.** A narração precisa soar natural; o melhor é ele gerar a voz na ferramenta dele a partir do texto que você entrega.
2. **Imagem sempre em tela cheia** (9:16 no Short), legenda por cima. A versão com imagem num quadro no meio "ficou horrível".
3. **Conferir os frames antes de entregar** (montar uma folha de quadros e olhar).
4. **Vídeo (movimento) funciona melhor que imagem parada.**
5. **Humor leve** às vezes retém mais gente: usar quando combinar com o tema.
6. **Dinamismo** (cortes rápidos, fato novo a cada poucos segundos) foi aprovado.
7. **Nunca vermelho** em capa, letras, selos.
8. **Não inventar estilo novo** num canal que já tem estilo; só tirar o que fere as regras.
9. **Não quer postar menos** no Nunca Visto: ~3 Shorts/dia, variando formato.
10. Design "profissional": foto real + uma fonte; desenho genérico é reprovado.
11. Ele **revisa todo texto** antes de usar; entregue como rascunho e marque onde entra o toque dele.
12. Pediu roteiro **"mais chamativo" que o original** quando partiu de um vídeo de referência (cachalote): mais ganchos, mesmo nº de palavras, fatos corrigidos.
13. Ele manda material aos poucos (aulas em áudio, prints): toda regra nova deve ser anotada e passar a valer para os próximos roteiros.
