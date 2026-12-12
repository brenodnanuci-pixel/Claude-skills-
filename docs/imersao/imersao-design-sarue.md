# Imersão de design: Agência Saruê × Mata Atlântica

Dezembro de 2026. Base para a próxima versão de agenciasarue.com.br.

## Como foi feita (e os limites)

- **Não existe ranking público de "sites de agência mais visualizados do mundo".** Semrush e Exploding Topics só ranqueiam a categoria "design" (Figma, Fiverr, Behance), que não é agência. No lugar, usei as 15 agências mais reconhecidas pelo próprio site: as que mais ganham Awwwards/Webby e as maiores redes criativas.
- Abri cada site num navegador real (1440×900), tirei prints da primeira dobra e de uma rolagem, e extraí fontes, cores, menu, títulos e tecnologia. Os prints estão em `referencias-1.jpg` e `referencias-2.jpg`.
- A rede desta sessão bloqueou as CDNs de imagem de alguns sites (FARM, por exemplo): a estrutura e os textos carregaram, as fotos não.
- **Das 15 produtoras brasileiras, só Play9 e Paranoid abriram** (a Paranoid veio vazia). As outras recusaram a conexão ou o endereço que usei não era o oficial. A parte do Brasil vem de pesquisa (listas do mercado, Meio & Mensagem) e não de visita. Fica marcado onde é assim.

---

## 1. As 15 agências globais

| # | Agência | O que vi no site | Ideia para roubar |
|---|---|---|---|
| 1 | **Locomotive** (Montreal, Agência do Ano Awwwards 7× seguidas) | Vídeo vermelho em tela cheia, logo em serifada condensada fina; menu "Work, Agency, Careers, Store"; emojis no título (🔶🍺🔞); WebGL + rolagem suave (Lenis) | Personalidade com humor mesmo sendo a mais premiada; ter uma "Store" |
| 2 | **Active Theory** (LA) | Bloqueia navegador sem WebGL ("Your browser is not supported") | Contraexemplo: nunca esconder o site de quem não tem placa de vídeo |
| 3 | **Resn** (NZ) | Página inteira em 3D (Three.js), título "Creative Studio Est. 2004" | Mostrar tempo de casa como selo |
| 4 | **Immersive Garden** (Paris) | Tela cinza calma, serifada clássica (PSTimes) + Helvetica, contador de carregamento | Elegância pela contenção: quase nada na tela |
| 5 | **Wieden+Kennedy** | Fundo preto, vídeo de case em tela cheia com o título embaixo ("Nike: Never Slept, Always Dreamed."); menu lista as cidades (Portland, Amsterdam, Tokyo…) | O trabalho É a home. Localização como identidade |
| 6 | **Mother London** | "Desktop" de janelas sobrepostas: cachorro em moldura dourada, bebê astronauta, chat "Mission check with Tomorrow's Child" | Humor e colagem; o site como brinquedo |
| 7 | **Droga5** | Branco, frase gigante centralizada: "We build and sustain the most influential brands of the 21st century."; fonte própria (Drotesk No5) | Uma frase de posicionamento, sem enfeite |
| 8 | **Pentagram** | Seletor em frase: "We design [Brand Identity] for [Arts & Culture]"; 20 vídeos na home | Frase que o visitante completa = filtro de portfólio |
| 9 | **Instrument** | Logo ocupando a largura toda em grotesca ultra-negrito; botão play central; seções "Recent work / Client roster / Recognition" | Nome da marca como hero tipográfico |
| 10 | **R/GA** | Preto, caixa-alta pesada: "THE CREATIVE INNOVATION COMPANY FOR THE INTELLIGENCE AGE"; selos de prêmios logo abaixo | Prova social (prêmios) colada no hero |
| 11 | **Ogilvy** | Vermelho da marca + parede de 20 miniaturas de trabalhos ao redor do logo em serifada | Grade de trabalhos como textura de fundo |
| 12 | **BUCK** | Branco, amarelo de destaque, lista de projetos com texto curto à esquerda e imagem grande à direita | Portfólio editorial, fácil de ler |
| 13 | **BASIC/DEPT®** | Fundo com textura de papel, botão redondo "WATCH REEL" no centro | Reel como ação principal (ótimo para audiovisual) |
| 14 | **Dogstudio** | Ilustração 3D de pássaro/folhagem em azul-noite, serifada display: "We Make Good Shit" | **Natureza como atmosfera da marca**: o mais próximo do que queremos |
| 15 | **Huge** | "Hello." gigante + "Working on a Saturday? Respect. Sunday scaries? Interesting people are online."; magenta de destaque | Microcopy que muda conforme o dia/hora |

**Padrões que se repetem**
1. Hero = uma coisa só: um vídeo, uma frase ou o nome gigante. Nunca três.
2. Fonte própria ou muito característica (Locomotive New, Drotesk, Instrument Sans/Serif, Ogilvy Serif).
3. Paleta neutra + **uma** cor-assinatura (vermelho Ogilvy, magenta Huge, amarelo BUCK, azul Droga5).
4. Trabalho real e grande logo na primeira dobra (W+K, Ogilvy, BASIC).
5. Tom de voz humano/engraçado (Huge, Dogstudio, Locomotive, Mother).
6. Rolagem suave e movimento (Lenis, GSAP em 5 deles; WebGL em 4).
7. Prova social: prêmios e lista de clientes.
8. Lugar como identidade (W+K com cidades; Saruê já faz com "Ubatuba • SP").

---

## 2. As 15 do Brasil (conteúdo para redes e audiovisual)

| # | Empresa | O que é | Fonte |
|---|---|---|---|
| 1 | **BR Media Group** | Hub de conteúdo e influência; comprado pela Publicis em 2025 | pesquisa |
| 2 | **Mynd** | Influência, tecnologia, produtos, mídia e projetos originais | pesquisa |
| 3 | **Play9** | Grupo de conteúdo (Felipe Neto); creators, branded content, YouTube | **visitado**: roster de creators em blocos de cor roxo #5F1AA6, laranja #E17032, amarelo #E5A339 e rosa #DE357A |
| 4 | **Squid** | Plataforma de influenciadores (comprada pela Locaweb) | pesquisa |
| 5 | **YOUPIX** | Educação e pesquisa de creator economy (ROI & Influência, com Nielsen) | pesquisa |
| 6 | **Spark** | Agência de influência | pesquisa (presença em 2026 não confirmada) |
| 7 | **Non Stop Produções** | Agência de talentos e conteúdo | pesquisa |
| 8 | **Druid** | Creative gaming / conteúdo para games | pesquisa |
| 9 | **Conspiração Filmes** | Uma das maiores produtoras independentes do país (Rio, 1991) | pesquisa |
| 10 | **O2 Filmes** | Produtora de Fernando Meirelles (Rio e SP) | pesquisa |
| 11 | **Paranoid** | Produtora de Heitor Dhalia (SP, 2009) | visitado, página vazia |
| 12 | **Boiler Filmes** | Produtora publicitária, finalista em Cannes | pesquisa |
| 13 | **Lightfarm** | Produtora mais premiada do ranking Meio & Mensagem 2023 | pesquisa |
| 14 | **The Youth** | Topo do ranking de produtoras de filme do ano seguinte | pesquisa |
| 15 | **Zombie Studio** | Animação; SP, Nova York e Lisboa | pesquisa |

**O que dá para afirmar:** o mercado brasileiro de conteúdo se vende por **creators e números** (Play9, Mynd, BR Media) ou por **filmes premiados** (Conspiração, O2, Lightfarm). Em nada do que vi e li alguém usa a natureza brasileira como identidade. É um espaço livre, mas confirme antes de usar como argumento de venda, porque visitei só 2 dos 15.

---

## 3. FARM: o que transferir

O que o site mostrou (as imagens não carregaram):
- Faixa superior verde-escura com promoção em linguagem de conversa: "35% OFF só no app FARM Rio. **vem!**"
- Navegação por **cor**: bolinhas "look branco / vermelho / verde / amarelo / azul"; "corre e leva o look FARM na cor de 2027"; "leva pro Natal!"
- Interface quase neutra (Montserrat, cinzas) com um verde de destaque `#23A484`: **quem dá cor é a estampa, não a interface**.

O que a pesquisa confirma: mais de 16 mil estampas autorais; brasilidade por fruta, flor e fauna tropical sem caricatura; animais-símbolo (o tucano vira bolsa, fone, bordado); identidade global "Dress in Happiness" (Biabum Studio).

**Princípios para a Saruê**
1. Uma estampa autoral própria (não copiar a da FARM) é o ativo número 1.
2. Interface calma; a natureza entra em ilustração, foto e estampa.
3. Um animal-símbolo que vira tudo: o **saruê** é o nosso tucano.
4. Falar como gente: "vem!", "bora", "chega mais".
5. Natureza com bom gosto: nada de clichê de papagaio e banana.
6. Cor organizando conteúdo, como as bolinhas de cor da FARM.

---

## 4. Direção para o novo site: "Saruê, da Mata Atlântica para a tela"

### Conceito
O saruê é noturno, se adapta a qualquer ambiente e vive na borda entre a mata e a cidade. A agência também: nasceu em **Ubatuba, entre a Serra do Mar e o mar**, e leva histórias da mata para o feed. O site é uma **caminhada pela mata**: começa na copa (hero), desce pelos troncos (serviços e cases) e termina no chão de folhas e na praia (contato e rodapé).

### Paleta (mantém a base terrosa que já existe e soma a floresta)
| Papel | Nome | Hex |
|---|---|---|
| Fundo | Areia de Ubatuba (atual) | `#F7F2E9` |
| Texto | Terra molhada | `#2B1D14` |
| Assinatura | Ferrugem Saruê (atual) | `#B5603A` |
| Mata | Verde-mata | `#1F3B2C` |
| Mata clara | Samambaia | `#5E7F45` |
| Destaque | Bromélia | `#C8324B` |
| Destaque | Ipê-amarelo | `#E8B23A` |
| Mar | Azul caiçara | `#2D6E7E` |

Regra: interface em areia, terra e ferrugem; verdes e destaques só nas ilustrações, estampas e em um elemento por seção.

### Fauna e flora reais da Mata Atlântica
- **Fauna:** saruê/gambá-de-orelha-preta (protagonista), mico-leão-dourado, tucano-de-bico-verde, beija-flor, sabiá, bugio, borboleta-azul (morpho), sapo-cururu
- **Flora:** bromélias, samambaiaçu, embaúba (folha prateada), palmito-juçara, ipê-amarelo, jequitibá, helicônia, quaresmeira (roxa), costela-de-adão
- **Paisagem de Ubatuba:** Serra do Mar com neblina, cachoeira, costão de pedra, mar verde

### Onde cada elemento entra no site
| Seção | Hoje | Proposta |
|---|---|---|
| Hero | Frase forte + case Aruá (manter) | Folhagem em camadas emoldurando as bordas, com parallax leve ao rolar ("abrir a mata"); saruê espiando de um galho |
| Ticker | Faixa de texto | Vira um **cipó**: as palavras correm presas num galho ilustrado, com folhas entre elas |
| Serviços | 4 cards | Cada serviço ganha um bicho/planta guia: Vídeo = beija-flor (movimento), Social = tucano (voz), Foto = morpho (cor), I.A. = vaga-lume (luz) |
| Sobre | Logo em círculo | Logo dentro de uma moldura de bromélias; "Ubatuba • SP" com silhueta da Serra do Mar |
| Portfólio | Cards sem imagem | Prints/vídeos reais dos cases + cada card com uma "etiqueta de cor", como as bolinhas da FARM |
| Clientes | Lista de nomes | Lista sobre a estampa Saruê em baixa opacidade |
| Perguntas | Acordeão | O "+" vira uma folhinha que abre |
| CTA | Bloco ferrugem | Fundo verde-mata com vaga-lumes animados: "Bora tirar sua história da mata?" |
| Rodapé | Simples | Silhueta Serra do Mar → mar; o saruê dormindo num galho ("A gente responde rápido. O saruê é que é noturno.") |
| Botão WhatsApp | "Vamos conversar?" | Saruê pequeno segurando um balão |

### Tom de voz (caiçara, não carioca)
- "Chega mais.", "Bora?", "Vem contar sua história."
- Microcopy que muda com a hora (ideia da Huge, com o saruê noturno): de dia "Bom dia! O saruê tá dormindo, mas a gente tá aqui."; à noite "Hora do saruê. Manda sua ideia."

### Movimento (leve, sem WebGL)
- Parallax de 2 ou 3 camadas de folhas no hero (CSS + um script pequeno)
- Folhas balançando devagar; respeitar `prefers-reduced-motion`
- Nada que bloqueie navegador ou celular fraco (o erro da Active Theory)

### Tipografia
A Quicksand atual é amigável mas genérica. Para ganhar a assinatura que todas as referências têm, sugiro uma serifada com personalidade nos títulos (ex.: **Fraunces**, que é gratuita e orgânica) e manter a Quicksand ou uma sans limpa no texto.

### Ilustrações a produzir (pelo ChatGPT)
1. **Estampa Saruê**: padrão contínuo (repetível) com bromélias, embaúba, samambaia, ipê e saruês escondidos, na paleta acima
2. **Mascote saruê** em 5 poses: espiando, andando, dormindo no galho, segurando balão, apontando
3. **Camadas de folhagem** para o hero (PNG transparente: frente, meio, fundo)
4. **Bichos-guia** dos serviços: beija-flor, tucano-de-bico-verde, morpho, vaga-lume
5. **Silhueta** Serra do Mar + mar para o rodapé

Pontos de atenção: nada copiado de estampas da FARM; bichos reais da Mata Atlântica (nada de arara-azul ou onça do Pantanal); e todas as imagens com fundo transparente ou em padrão repetível.

---

### Fontes
- Semrush, categoria Design: https://www.semrush.com/trending-websites/global/design
- Exploding Topics, Design: https://analytics.explodingtopics.com/website/global/design
- Locomotive, Agência do Ano 7×: https://www.newswire.ca/news-releases/locomotive-crowned-awwwards-agency-of-the-year-for-the-7th-year-in-a-row-and-wins-a-second-webby-award-832281317.html
- Agências de influência 2026 (140 Online): https://140online.com.br/2026/08/11/as-maiores-agencias-de-influenciadores-do-pais-lista-atualizada/
- Guia de agências de influência: https://guiaparamelhorcontratar.com/melhores/melhores-agencias-marketing-influencia-brasil/
- Interney, influência no Brasil: https://interney.net/marketing-de-influencia-78-empresas-que-estao-construindo-esse-mercado-no-brasil/
- Ranking de produtoras (Meio & Mensagem): https://www.meioemensagem.com.br/comunicacao/lightfarm-e-jamute-sao-as-produtoras-brasileiras-mais-premiadas e https://www.meioemensagem.com.br/comunicacao/the-youth-e-satelite-sao-as-produtoras-mais-premiadas-do-pais
- Forbes Brasil sobre a FARM: https://forbes.com.br/forbes-life/2026/07/o-fenomeno-farm-como-a-marca-brasileira-conquistou-o-mundo-alem-das-estampas/
- Diário do Rio, tucanos da FARM: https://diariodorio.com/economia/2026/11/29/marca-carioca-que-conquistou-o-exterior-transforma-tucanos-em-bolsas-fones-de-ouvido-e-acessorios.html
- "Dress in Happiness" (Biabum Studio): https://worldbranddesign.com/introducing-dress-in-happiness-a-global-identity-for-farm-rio-by-biabum-studio
