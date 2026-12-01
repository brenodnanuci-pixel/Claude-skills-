# EscaEsco · Comercial motion "A Fita"

Pacote pronto para a produção de vídeo: pesquisa, direção criativa, roteiro,
11 style frames, elementos editáveis e uma shotlist que a ferramenta de
montagem consegue ler.

**Conceito:** *Do rebobinar ao escalar.* Uma fita VHS, símbolo de tudo que
está parado, se desenrola e vira o fio que conecta as 5 frentes do Grupo EscaEsco.

![Storyboard](storyboard.jpg)

## O que tem aqui

| Arquivo / pasta | Conteúdo |
|---|---|
| [`01-pesquisa.md`](01-pesquisa.md) | O que a EscaEsco faz, para quem, dores, diferenciais, fontes |
| [`02-direcao-criativa.md`](02-direcao-criativa.md) | Decupagem da referência, big idea, tom, paleta, tipografia, movimento, transições, som, formatos |
| [`03-roteiro-storyboard.md`](03-roteiro-storyboard.md) | Locução completa + tabela cena a cena com os frames |
| [`shotlist.json`](shotlist.json) | Fonte da verdade para a montagem: tempos, VO, textos, assets, beats, SFX, cortes alternativos |
| `storyboard.jpg` | Prancha geral |
| `styleframes/s01…s11.jpg` | Style frames 1080×1920 |
| `assets/png/` | 25 elementos em PNG transparente @2x (cards de UI, carimbos, selos, OSD do VHS, fita com etiqueta, logo provisório) |
| `assets/svg/` | Vetores editáveis: fita VHS, fio da fita, marcadores de caneta, fita crepe, 5 ícones |
| `assets/texturas/` | Papel, grão, scanlines, banda de tracking, halftone |
| `assets/fonts/` | Anton, Instrument Serif, JetBrains Mono, Inter (licença OFL inclusa) |
| `cenas/` | Fonte HTML/CSS das cenas e componentes (editar aqui e renderizar de novo) |
| `ferramentas/` | Scripts para gerar texturas e renderizar frames, PNGs e prancha |

## Como editar e renderizar de novo

```bash
cd projetos/escaesco-motion
python3 ferramentas/gerar_texturas.py assets/texturas   # só se quiser novas texturas
node ferramentas/render.js all          # ou: frames | componentes | storyboard
```

Precisa de Node com Playwright e Chromium. Os textos e as posições ficam em
`cenas/cenas.html`, os componentes em `cenas/componentes.js` e os tokens visuais
em `cenas/estilo.css`.

## Caminhos para produzir o vídeo

1. **After Effects / Premiere:** importe `assets/png` e `assets/svg`, use os
   style frames como layout de cada cena e siga `shotlist.json → beats`.
   Os SVGs dos marcadores e do fio são traços: anime com *Trim Paths*.
2. **HTML para vídeo (HyperFrames / Remotion):** as cenas já são HTML 1080×1920.
   Cada `section.artboard` de `cenas/cenas.html` vira uma composição. Anime os
   elementos com os tempos de `beats` e as curvas de `easing` da shotlist.
3. **SFX:** os termos de busca estão em `shotlist.json → sfx_busca_openverse`
   (skill `openverse-sfx` deste repositório).

## Pendências antes de veicular

- [ ] Logo oficial e cor da marca (o logo atual é provisório)
- [ ] Confirmar "+3.000 clientes", "desde 2015" e "+10 anos"
- [ ] Decidir se a cena S09 (campanha política) entra no master
- [ ] Gravar a locução, escolher a trilha (~92 BPM) e buscar os SFX
- [ ] (Opcional) fotos reais do laboratório para trocar recortes ilustrados

## Vídeo (versão 1)

`video/saida/escaesco-a-fita.mp4`: 1080×1920, 30 fps, 55 s, voz + SFX, sem trilha.

| Arquivo | Papel |
|---|---|
| `video/filme.json` | O "prompt JSON" do filme: cenas, durações, voz, pontos de sincronia, SFX |
| `video/filme.html` + `video/motor.js` | Cenas animadas e motor de animação quadro a quadro |
| `video/render.js` | Renderiza o vídeo (`node video/render.js`) |
| `video/preparar_vo.py` | Limpa a voz e extrai o tempo de cada palavra (Whisper) |
| `video/mixar.py` | Mixa voz + SFX (-14 LUFS) e junta com a imagem |
| `assets/sfx/` | SFX CC0 do Openverse/Freesound (`creditos.json`) |

**Voz:** a frase de abertura é Gemini TTS (voz Charon). As demais são uma voz
guia (F5-TTS PT-BR clonando a Charon), com licença **não comercial**: serve só
para aprovar o corte. Antes de veicular, gere a voz final com
`ferramentas/tts.py` (Gemini, voz Charon) ou grave com um locutor, rode
`video/preparar_vo.py` e `video/mixar.py`.
