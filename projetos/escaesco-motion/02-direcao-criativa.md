# 02 · Direção criativa: "A Fita"

## A referência, decupada

Reel: [@clutchcurrentsports, "Part 1 of 2: The Picture"](https://www.instagram.com/reel/DflHDY8MAy9/)
(Clutch Current, 10/11/2026, ~73 mil curtidas).

> O vídeo só abre com login no Instagram, então não consegui assistir aos
> frames. O que segue vem da página pública: legenda, estrutura, descrição da
> thumbnail e selos. O ritmo e as transições abaixo são **proposta minha** no
> mesmo espírito, não cópia do reel. Se você mandar o `.mp4`, eu ajusto o timing
> à referência quadro a quadro.

| O que a referência faz | Como usamos |
|---|---|
| Abre com uma **tese-paradoxo**: "o mais habilidoso de todos… e é exatamente por isso que nunca vão coroá-lo" | Abrimos com "Sua empresa tem **talento de sobra**. E é exatamente por isso que ela **travou**." |
| Estrutura em **capítulos de série** ("Part 1 of 2: The Picture") | O filme tem dois atos na tela: **PARTE 1, A FITA** (a dor) e **PARTE 2, A ESCALA** (a solução). Também pode virar 2 reels |
| Thumbnail de **revista/pôster**: ilustração, livro, texto | Estética de **colagem editorial**: recortes impressos, fita crepe, caneta vermelha, tipografia de capa |
| **Crédito na tela em toda cena** | Cada cena tem uma legenda de revista: `FIG. 03 · …` |
| Narração conduzindo (áudio original) | Voz em off do começo ao fim, com tipografia cinética sincronizada |
| Selo "AI content" | Podemos usar IA para gerar recortes, mas **recomendo fotos reais do laboratório e da equipe** tratadas em halftone. A autenticidade é o ativo da EscaEsco |

## Big idea

**"Do rebobinar ao escalar."**

A EscaEsco começou literalmente rebobinando fitas e hoje faz empresas
escalarem. O objeto-herói do filme é uma **fita VHS**. Na Parte 1 ela é o
símbolo de tudo que está parado: memória na gaveta, canal estagnado, verba
queimada em clique, processo preso em planilha. Na virada, a **fita magnética
se desenrola** e vira o fio que conecta as 5 frentes do grupo. Ela desenha
o play do YouTube, o funil de leads, o `</>` do código e o megafone da campanha,
até se fechar no logo.

- **Tese:** talento parado se perde como memória em fita.
- **Virada:** a EscaEsco puxa essa fita.
- **Prova:** cinco frentes, um fio só. Desde 2015, +3.000 clientes **[confirmar]**.
- **Assinatura:** *Do rebobinar ao escalar.*

Alternativas de assinatura: "Rebobine. Digitalize. Escale." / "Tudo que é seu, em escala."

## Tom

Documental, editorial, confiante e com humor seco. É ensaio de revista, não
anúncio de agência. Frases curtas, paralelismo ("O canal que… O clique que… O
sistema que…"). Fala com o dono do negócio de igual para igual. Nada de "soluções
inovadoras 360°".

## Linguagem visual: "Analógico → Digital"

O filme muda de textura no meio. Esse contraste é a narrativa.

| | PARTE 1 · A FITA (analógico) | PARTE 2 · A ESCALA (digital) |
|---|---|---|
| Superfície | Papel, grão, scanlines VHS, recortes com borda branca | Papel limpo + cards de interface nítidos |
| Movimento | Stop-motion "em dois" (12 fps), tremidinha de ±2 px | 30/60 fps fluido, molas suaves, microinterações |
| Cortes | Seco, *tracking* VHS, troca de canal | *Match-cut* guiado pelo fio da fita |
| Cor | Tinta + vermelho REC dominando | Entra o azul sinal e o verde de "ok" |

### Paleta

| Token | Hex | Uso |
|---|---|---|
| `papel` | `#EFE9DF` | Fundo principal |
| `papel-claro` | `#FBF8F2` | Borda de recorte, cards |
| `tinta` | `#121212` | Tipografia, recortes, fundos escuros |
| `rec` | `#E5322D` | Acento principal: caneta, carimbos, REC, selos de capítulo |
| `fita` | `#3A2A20` | A fita magnética (fio condutor) |
| `sinal` | `#2F5BFF` | Acento digital (Parte 2), gráficos, links |
| `ok` | `#1FA463` | Só microestados de sucesso (✓, crescimento) |
| `cinza` | `#8A847A` | Legendas, metadados |

> Não consegui ver as cores oficiais do logo da EscaEsco. Se o logo tiver uma cor
> própria, ela entra no lugar do `sinal` (azul) e o vermelho continua como cor do
> conceito "REC/caneta".

### Tipografia (todas livres, OFL, arquivos em `assets/fonts/`)

| Papel | Fonte | Uso |
|---|---|---|
| Display | **Anton** | Manchetes de capa, CAIXA ALTA, entrelinha 0,86 |
| Editorial | **Instrument Serif** *itálico* | Frases de apoio, "manuscrito" da etiqueta |
| Metadado | **JetBrains Mono** | FIG., timecode, chips, OSD do VHS |
| Interface | **Inter** | Cards de UI (analytics, leads, CRM) |

### Elementos-chave (em `assets/`)

- **Fita VHS recortada**: `svg/fita-vhs.svg`, com etiqueta em branco para escrever ("NATAL · 98")
- **Fio da fita**: `svg/fio-fita.svg` (vertical) e `svg/fio-fita-horizontal.svg`, para animar com *draw-on*
- **Caneta vermelha**: `svg/marcador-*.svg` (círculo, seta, sublinhado, risco, X, check)
- **Fita crepe**: `svg/fita-crepe.svg`
- **Ícones das 5 frentes**: `svg/icone-*.svg` (memória, play, leads, código, campanha)
- **Cards de UI**: `png/card-*.png` (exportados dos componentes HTML)
- **Carimbos e selos**: `png/carimbo-*.png`, `png/selo-parte-*.png`
- **Texturas**: `texturas/papel.png`, `grao.png`, `scanlines.png`, `tracking.png`

### Tratamento de foto (quando entrar imagem real)
Fotos do laboratório, das fitas dos clientes (com autorização), da equipe:
1. Recorte o objeto, adicione uma borda branca de 14–18 px (papel recortado).
2. Halftone P&B (pontos de 4–6 px), contraste alto.
3. Sombra dura: `drop-shadow(14px 18px 0 rgba(18,18,18,.18))`.
4. Prenda com fita crepe. Legenda `FIG.` embaixo.

## Movimento

| Regra | Valor |
|---|---|
| Entrada padrão | `cubic-bezier(0.16, 1, 0.3, 1)` (expo out), 400–600 ms |
| Saída | `cubic-bezier(0.7, 0, 0.84, 0)`, 250 ms |
| "Slam" de manchete | escala 1,15 → 1 em 6 frames + 2 frames de tremida de câmera (±8 px) |
| Caneta vermelha | *draw-on* via `stroke-dashoffset`, 300–450 ms, sempre depois da palavra |
| Carimbo | escala 1,6 → 1 em 4 frames, rotação −6°, som de carimbo |
| Fio da fita | *draw-on* contínuo, leva o olho para o próximo elemento (match-cut) |
| Câmera | push-in 2,5D de 3–5% por cena. Paralaxe: fundo 0,2 / cards 0,6 / anotações 1,0 |
| Tipografia cinética | palavra por palavra, sincronizada com a VO; palavra-chave ganha caneta |
| Parte 1 | animar "em dois" (12 fps) + jitter de ±2 px a cada 2 frames |
| Parte 2 | 30 fps fluido; números contam (counter), barras enchem, notificações "pingam" |

### Transições
1. **S01→S02:** troca de canal VHS (2 frames de chiado + banda de tracking).
2. **S02→S03:** papel desliza / vira página de revista.
3. **S03→S04:** *tape-stop* no áudio + a fita "puxa" a tela (wipe com o fio).
4. **S04→S09:** match-cuts pelo fio: ele vira o próximo ícone.
5. **S10→S11:** *rewind* rápido (◀◀ no OSD) + clunk de eject, e corta para o logo.

## Som

- **Trilha:** boom-bap/lo-fi com textura de fita, ~92 BPM. A Parte 1 é seca (só
  bumbo abafado e chiado). No **tape-stop** da S04 a música para; na S05 entra
  cheia, com sub e caixa. É a virada de "parado" para "escala".
- **VO:** voz masculina ou feminina grave e próxima, tom de documentário, sem
  "voz de locutor". Ritmo ~3 palavras/s.
- **SFX** (buscar com a skill `openverse-sfx`): ver `shotlist.json → sfx`.
  Principais: inserir VHS, chiado, banda de tracking, papel deslizando, caneta
  riscando, carimbo, fita desenrolando, tape-stop, notificação, contador
  tickando, rewind, eject.

## Formatos de entrega

| Peça | Duração | Composição |
|---|---|---|
| **Master 9:16** (Reels/TikTok/Shorts) | ~47 s (44 s sem S09) | S01 → S11 |
| **Série em 2 partes** (como a referência) | 2 × ~25 s | Parte 1: S01–S04 + CTA "Parte 2 amanhã". Parte 2: recap de 2 s + S05–S11 |
| **Corte 15 s** | 15 s | S01 + S04 + S10 + S11 |
| **Por frente** (5 reels) | ~12 s cada | S01 adaptado + cena da frente + S11 |
| 4:5 / 1:1 (feed) | — | Reenquadrar: elementos estão dentro da área segura |

**Área segura (Reels):** topo 250 px, base 420 px, lateral direita 160 px. Tudo
que precisa ser lido fica entre x 72–920 e y 250–1500.
