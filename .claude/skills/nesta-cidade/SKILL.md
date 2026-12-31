---
name: nesta-cidade
description: Use quando o usuário pedir um vídeo "In this town..." / "Nesta cidade..." estilo Roblox narrado em inglês, a partir de um tema ou de um roteiro pronto, dentro de um projeto town-story-engine.
---

# In this town

Do tema ao vídeo vertical 1080x1920 em inglês. Esta skill cuida da história, da direção e da conferência; o motor do projeto (town-story-engine) cuida da animação e da voz. Para instalar o motor, use a skill `setup`. Para os valores válidos de `plan.json` (cenários, ações, câmera), leia `bounce/STORY_PIPELINE.md`, o texto no topo de `bounce/tools/plan_story.py` e `examples/demo/plan.json`. Nunca invente nomes de cenário ou ação.

Fale com o usuário em português; roteiro, narração e legendas são sempre em inglês. Se ele der só o tema (em qualquer idioma), escreva o roteiro em inglês, mostre a tradução e siga. Se colar um roteiro em inglês, use palavra por palavra; se vier em outro idioma, traduza e mostre o resultado.

## 1. Voz

Em `settings.json`: `"provider": "edge"` e `"edge_voice": "en-US-AndrewNeural"` (padrão do motor). Se o serviço da Microsoft estiver bloqueado, use `"provider": "kokoro"`. Não use voz paga sem o usuário pedir.

## 2. Roteiro

Antes de escrever, leia `historico.md` (nesta pasta) e não repita regra, conflito, tipo de virada, cenário nem protagonista dos últimos vídeos.

Duração em teste: alterne entre **curto** (20 a 30 s, 55 a 80 palavras) e **longo** (45 a 60 s, 120 a 160 palavras), a não ser que o usuário peça uma. No curto, encurte a escalada para uma ou duas tentativas e ajuste os tempos da tabela na mesma proporção. Os tempos abaixo são do longo.

| Parte | Tempo | O que fazer |
|---|---|---|
| Gancho | 0 a 2 s | O primeiro quadro já mostra a consequência acontecendo (alguém encolhendo, voando, sumindo). A primeira fala é "In this town," mais a regra em uma frase. Nada de apresentar cenário ou nomes antes. |
| Regra | até 12 s | Uma regra só, com a punição, dita em frases curtas. |
| Protagonista | até 20 s | Alguém com um desejo ou problema ligado à regra. |
| Escalada | até 45 s | Três tentativas de driblar a regra, cada uma pior que a anterior. |
| Virada | até 55 s | A regra se volta contra quem a criou, ou revela um sentido novo. |
| Final | últimos 3 s | Uma imagem que responde ao gancho e faz querer rever. |

Frases de até 12 palavras, em inglês simples e falado. Cada frase mostra algo que se pode ver. Sem explicação de moral.

## 3. Elenco e direção

- Liste o elenco com `python make_video.py cast`. Prefira os personagens prontos; 2 a 4 papéis com nome.
- Cada papel tem um visual e um traço fáceis de reconhecer. A reação no rosto ou no corpo muda a cada fala importante.
- Personagem, rosto ou acessório novo: só quando a história depender dele (veja `CHARACTERS.md`). Se exigir a chave do Roblox, pergunte antes.
- Câmera: alterne plano aberto para mostrar a situação e fechado para a reação. Nenhum plano passa de 3 segundos.

## 4. Produção

```
python make_video.py new <nome> --text "<roteiro>"
# monte bounce/clips/<nome>/plan.json
python make_video.py voice <nome> --target <segundos>   # 25 no curto, 55 no longo
python make_video.py check <nome>      # repita até 0 problemas
python make_video.py preview <nome>    # 540x960
python make_video.py final <nome>      # 1080x1920, de 5 a 30 min com placa de vídeo
```

Na nuvem, sem placa de vídeo, a renderização é bem mais lenta: rode em segundo plano e avise o usuário. Se a voz falhar uma vez e deixar um arquivo vazio, rode `voice` de novo com `--redo`.

## 5. Sincronia: conferir antes de confiar

Depois de `voice`, abra `timings.json` e confira: todas as palavras presentes, tempos crescentes e sem buracos longos ou palavras amontoadas no fim. Se estiver errado, corrija o alinhamento antes de renderizar e conte ao usuário o que mudou.

## 6. Acabamento e entrega

1. Abra todos os `sheet_NN.jpg`: corte de cabeça, personagem de costas, corpos atravessados, legenda cobrindo rosto, trechos parados. Corrija, rode `check` e `preview` de novo.
2. Nivele o volume sem reencodar a imagem:
   ```
   ffmpeg -i bounce/clips/<nome>/out.mp4 -c:v copy -af loudnorm=I=-14:TP=-1.5:LRA=11 -c:a aac -b:a 192k bounce/clips/<nome>/<nome>.mp4
   ```
3. Entregue o arquivo ao usuário (anexe-o). Diga que você não consegue ouvir o áudio e peça que ele ouça a voz e a sincronia.

## 7. Textos da postagem

Entregue junto com o vídeo, em inglês:

- **Título do YouTube** próprio da história, com `#Shorts`. Nunca a data ou o nome do arquivo.
- **Legenda** escrita para este vídeo, sem repetir o modelo anterior: mude a frase, a chamada e as hashtags que dependem do tema.
- **Pergunta** para comentar, ligada à regra, que o usuário pode fixar.
- **Crédito da música**, se a licença exigir.

Depois acrescente uma linha em `historico.md` (data, regra, virada, cenário, duração, título) e pergunte ao usuário se pode salvar no GitHub.

## Monetização no YouTube

A política de "conteúdo inautêntico" vale para o canal inteiro. Antes de entregar, confira:

- **Não é molde repetido:** compare com os vídeos anteriores. Regra, conflito, virada, cenário, protagonista e título precisam mudar de verdade, não só uma palavra. Abertura "In this town" igual é permitida se o resto for diferente.
- **História própria:** nada de roteiro, clipe ou áudio copiado de outro canal.
- **Coerente:** uma história com começo, meio e fim; sem cenas soltas só para chocar.
- **Música:** só com licença que permita uso comercial, com o crédito exigido na descrição.
- **Público infantil:** se o vídeo mirar crianças, avise o usuário para marcar como "conteúdo para crianças" e evite incentivar mau comportamento.
- **Sem engajamento falso:** nada de views, inscritos ou comentários comprados ou trocados.

Se algum item falhar, corrija antes de entregar. Cumprir a lista não garante aprovação: o canal ainda passa por análise. Requisitos em dezembro de 2026: 1.000 inscritos e 10 milhões de views qualificadas em Shorts em 90 dias, ou 4.000 horas em vídeos longos em 12 meses (Shorts não contam). As regras mudam em 1º de fevereiro de 2027; confira https://support.google.com/youtube/answer/72851 antes de citar números.

## Cuidados

- Música: só a gerada pelo motor ou um arquivo que o usuário tenha direito de usar.
- Os personagens incluem itens do Roblox; não os apresente como criação própria.
- Se um passo falhar, mostre o erro; não entregue um vídeo sem conferir como se estivesse pronto.
