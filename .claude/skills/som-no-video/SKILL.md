---
name: som-no-video
description: Coloca efeitos sonoros num vídeo como um editor profissional, com três ferramentas grátis - o SFX Kit (320 sons CC0 com ficha de encaixe), a API aberta do Openverse (sons com licença comercial, sem chave) e o Earshot (cria sons e escuta o vídeo para conferir tempo e volume). Use quando pedirem som, efeitos sonoros, SFX ou sound design num vídeo, reel ou animação (inclusive projetos HyperFrames), ou para conferir se o som está no tempo e no volume certo.
---

# Som no vídeo: SFX Kit, Openverse e Earshot

Ordem fixa: **SFX Kit primeiro** (não pede crédito), **Openverse** para o que faltar, **Earshot** para criar o que
não existir e, no fim, para **escutar** o resultado. Você não ouve: nunca diga como algo soa sem medir ou escutar
com uma ferramenta.

## Onde estão as ferramentas

- **SFX Kit**: `reels/sfx-kit/` (fora do git). Se faltar, rode `bash scripts/setup-som.sh` na raiz do repositório
  ou `git clone --depth 1 https://github.com/wyzowl/sfx-kit reels/sfx-kit`. Leia `GUIDE.md` (achar, encaixar,
  dosar), `catalogue.md` (uma linha por som) e `sounds.json` (ficha completa).
- **Openverse**: API aberta, sem instalar nada (seção abaixo).
- **Earshot**: `scripts/earshot.sh <comando>` roda o CLI; o servidor MCP `earshot` está em `.mcp.json`. Se não
  estiver instalado, `bash scripts/setup-som.sh`. Nunca `pip install earshot`: esse nome no PyPI é outro programa.
  A skill `earshot` explica cada comando.

## O fluxo (passo 06 do guia)

1. **Liste os momentos que pedem som**: cortes, textos e elementos entrando, cliques, revelações. Menos é mais: só
   os momentos que importam; o resto respira. Em vídeo de motion, 2 a 6 efeitos bastam.
2. **Para cada momento, um som do SFX Kit.** Respeite `avoid_for` ("quando não usar") e encaixe o ponto de
   sincronia: `início = momento na tela − sync.at` (mais 1 quadro: a luz chega antes do som). Alterne 2 ou 3
   variações de um som que se repete. Se o vídeo for HyperFrames, o `references/sound.md` da skill `hyperframes`
   também vale: sem tons, sinos ou "dings" sintetizados; pop quando um número ou selo aterrissa; whoosh num corte.
3. **Se faltar algum som, busque no Openverse** e anote licença e crédito em `creditos.txt`.
4. **Se ainda não existir o som certo, crie com o Earshot**: `scripts/earshot.sh make "WORDS" -o sons/x.wav`
   (palavras em inglês: a coisa primeiro, depois o jeito).
5. **Mixe abaixo da voz, sem estourar**: pico real em −1 dBTP ou menos; com voz, abaixe cada efeito o valor de
   `under_voiceover_db` do SFX Kit onde ele cruza a fala.
6. **Escute o vídeo pronto com o Earshot** e diga se algum som entrou fora do tempo do corte ou alto demais:
   `scripts/earshot.sh timeline video.mp4` (o que acontece quando) e `scripts/earshot.sh measure video.mp4`
   (volume). Corrija e escute de novo. Em HyperFrames, `npx hyperframes audio <video> --json` também mede onde cada
   som bate.

## Openverse: buscar sozinho

```
https://api.openverse.org/v1/audio/?q=TERMO&license_type=commercial&page_size=20
```

- Troque TERMO pelo som que a cena pede, em inglês (whoosh, pop, click).
- Use sempre `license_type=commercial`: só vêm sons liberados para uso comercial.
- Baixe o arquivo do campo `url` do resultado escolhido para a pasta `sons/` do projeto.
- Anote em `creditos.txt` o campo `license` de cada som. Se for `by`, copie também o campo `attribution`: esse som
  precisa de crédito.

Licenças:

| Licença | Pode usar? | Crédito |
| --- | --- | --- |
| CC0 | Sim, em qualquer vídeo | Não precisa |
| CC BY | Sim, até comercial | Precisa: cole o `attribution` na legenda ou na descrição |
| CC BY-NC | Não em vídeo comercial (anúncio, empresa, conteúdo que vende) | O filtro `commercial` já tira esses |

A skill `openverse-sfx` deste repositório faz a mesma busca com script e crédito pronto.

## Antes de entregar

- **Menos é mais**: som em todo corte cansa.
- **A voz manda**: efeito fica abaixo da voz; confira o volume com o Earshot antes de exportar.
- **Crédito em dia**: som do SFX Kit não precisa de crédito; som CC BY do Openverse precisa (texto do
  `creditos.txt` na legenda ou na descrição).
- Diga na entrega que o som foi medido e escutado pelas ferramentas, não por um ouvido humano.

Fonte: guia "Som de editor profissional nos vídeos do seu Claude" (Avora AI, conferido em 24/10/2026).
