---
name: nesta-cidade
description: Use quando o usuário pedir um vídeo "In this town..." / "Nesta cidade..." estilo Roblox narrado em inglês, a partir de um tema ou de um roteiro pronto, dentro de um projeto town-story-engine.
---

# In this town

Do tema ao vídeo vertical 1080x1920 em inglês. Esta skill cuida da história, da direção e da conferência; o motor do projeto (town-story-engine) cuida da animação e da voz. Para instalar o motor, use a skill `setup`. Para os valores válidos de `plan.json` (cenários, ações, câmera), leia `bounce/STORY_PIPELINE.md`, o texto no topo de `bounce/tools/plan_story.py` e `examples/demo/plan.json`. Nunca invente nomes de cenário ou ação.

Fale com o usuário em português; roteiro, narração e legendas são sempre em inglês. Se ele der só o tema (em qualquer idioma), escreva o roteiro em inglês, mostre a tradução e siga. Se colar um roteiro em inglês, use palavra por palavra; se vier em outro idioma, traduza e mostre o resultado.

## 1. Voz

Em `settings.json`: `"provider": "edge"` e `"edge_voice": "en-US-AndrewNeural"` (padrão do motor). Se o serviço da Microsoft estiver bloqueado, use `"provider": "kokoro"`. Não use voz paga sem o usuário pedir.

## 2. Roteiro (45 a 60 segundos, cerca de 120 a 160 palavras)

| Parte | Tempo | O que fazer |
|---|---|---|
| Gancho | 0 a 3 s | Comece com "In this town," e a regra mais estranha. Algo grande se move já no primeiro segundo. |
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
python make_video.py voice <nome> --target 55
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

## Cuidados

- Música: só a gerada pelo motor ou um arquivo que o usuário tenha direito de usar.
- Os personagens incluem itens do Roblox; não os apresente como criação própria.
- Se um passo falhar, mostre o erro; não entregue um vídeo sem conferir como se estivesse pronto.
