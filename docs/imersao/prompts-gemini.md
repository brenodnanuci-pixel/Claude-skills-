# Prompts para gerar as ilustrações da Saruê no Gemini

Estilo comum a todas as imagens (já vai dentro de cada prompt):
ilustração vetorial plana, traço orgânico feito à mão, inspirada em estampa brasileira autoral,
paleta fixa: verde-mata #1F3B2C, samambaia #5E7F45, bromélia #C8324B, ipê-amarelo #E8B23A,
azul caiçara #2D6E7E, ferrugem #B5603A, areia #F7F2E9, terra #2B1D14.

O Gemini não entrega fundo transparente nem SVG. Por isso cada prompt pede **fundo branco liso**.
Depois é só remover o fundo (remove.bg ou Canva) e, se quiser vetor, vetorizar em vectorizer.ai.
Salve com o nome indicado e me mande: eu troco no site.

---

## 1. Estampa Saruê → `assets/estampa-sarue.png`
> Crie uma estampa têxtil quadrada que se repete sem emendas (seamless pattern), em ilustração vetorial plana com traço orgânico feito à mão, no espírito das estampas brasileiras autorais. Elementos da Mata Atlântica espalhados de forma equilibrada: folhas de embaúba prateadas, bromélias vermelhas, samambaias, flores de ipê-amarelo, quaresmeira roxa, folhas de costela-de-adão e três pequenos saruês (gambá-de-orelha-preta, pelagem cinza, cara branca com faixa escura nos olhos, cauda preta) escondidos entre as folhas. Fundo areia #F7F2E9. Paleta só com: #1F3B2C, #5E7F45, #C8324B, #E8B23A, #2D6E7E, #B5603A. Sem texto, sem sombras realistas, sem degradê. Formato 1:1, 2048×2048.

## 2. Mascote saruê, 5 poses → `sarue-espiando.png`, `sarue-andando.png`, `sarue-dormindo.png`, `sarue-balao.png`, `sarue-apontando.png`
> Ilustração vetorial plana de um saruê (gambá-de-orelha-preta da Mata Atlântica, Didelphis aurita): corpo cinza, cara branca, faixa escura passando pelos olhos, orelhas pretas arredondadas, focinho rosado e cauda longa preta e pelada. Estilo simpático e elegante de mascote de marca, sem ser infantil, com traço orgânico feito à mão. Paleta: cinza #8D8178, branco quente #ECE3D6, preto-marrom #2B1D14 e rosa no focinho; detalhes em ferrugem #B5603A. Pose: **[TROCAR]**. Fundo branco liso, personagem inteiro centralizado, sem texto, sem sombra. 1:1, 1536×1536.

Troque **[TROCAR]** por uma pose de cada vez:
- espiando por cima de uma borda, só cabeça e patinhas aparecendo
- andando de lado, cauda curvada para cima
- dormindo enrolado em cima de um galho, olhos fechados
- segurando um balão de conversa vazio com as patinhas
- de pé, apontando para a direita com uma pata

## 3. Camadas de folhagem do topo → `folhagem-frente.png`, `folhagem-meio.png`, `folhagem-fundo.png`
> Ilustração vetorial plana de um ramo denso de folhagem da Mata Atlântica saindo do canto **[superior esquerdo / inferior direito]** da imagem: costela-de-adão, samambaiaçu, folhas de embaúba e uma helicônia vermelha. Traço orgânico, estilo estampa brasileira, cores chapadas: #1F3B2C, #5E7F45, #C8324B, toques de #E8B23A. Folhas cortadas pela borda, como se viessem de fora do quadro. Fundo branco liso, sem texto, sem sombra. 3:4, 1536×2048.

Faça 3 versões: **frente** com folhas grandes e escuras; **meio** com folhas médias em verde samambaia; **fundo** com folhas pequenas, mais claras e mais espaçadas.

## 4. Bichos-guia dos serviços → `beija-flor.png`, `tucano.png`, `morpho.png`, `vaga-lume.png`
> Ícone ilustrado em estilo vetorial plano, traço orgânico feito à mão, de **[BICHO]**, visto de perfil, em movimento leve. Paleta só com #1F3B2C, #5E7F45, #C8324B, #E8B23A, #2D6E7E, #B5603A e preto-marrom #2B1D14. Formas simples, legível em tamanho pequeno (64 px). Fundo branco liso, sem texto, sem sombra. 1:1, 1024×1024.

Troque **[BICHO]** por:
- um beija-flor da Mata Atlântica em voo, bico longo, asas em leque
- um tucano-de-bico-verde (Ramphastos dicolorus): bico verde-limão, peito amarelo-alaranjado, corpo preto
- uma borboleta morpho azul de asas abertas
- um vaga-lume brilhando em amarelo, com halo de luz

## 5. Serra do Mar e mar (rodapé) → `serra-mar.png`
> Ilustração vetorial plana, panorâmica, da Serra do Mar em Ubatuba encontrando o mar: duas camadas de montanhas cobertas de mata (a de trás mais clara e enevoada, a da frente verde-mata #1F3B2C), uma faixa de mar azul caiçara #2D6E7E com ondas suaves e uma pequena prainha de areia. Silhueta limpa, cores chapadas, sem céu (a parte de cima fica branca, sem nada desenhado). Sem texto. 16:3, 2400×450.

## 6. Bromélias da moldura do "Sobre" → `bromelia.png`
> Ilustração vetorial plana de uma bromélia da Mata Atlântica vista de frente: folhas longas em leque verde #5E7F45 e #1F3B2C, com a flor central vermelha #C8324B. Traço orgânico, estilo estampa brasileira. Fundo branco liso, sem texto, sem sombra. 1:1, 1024×1024.

---

Cuidados:
- Use só bichos e plantas da Mata Atlântica: nada de arara-azul, onça-pintada ou cacto.
- Não peça "no estilo FARM". Use "estilo estampa brasileira autoral" para o resultado ser próprio.
- Se as cores saírem diferentes, repita: "use exatamente estas cores hex e nenhuma outra".
