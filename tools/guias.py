"""Guias (/guias/...). Regra do Breno: MUITO visual (gráficos, desenhos, números) e pouquíssimo texto.
Monte com os blocos abaixo; parágrafo solto, no máximo uma linha ou duas. Número de mercado sempre com link da fonte.
{reel:id} vira o vídeo do portfólio. Ao mudar um guia de verdade, atualize 'mudou'."""

ICONES = {
    'perfil': '<circle cx="12" cy="8" r="4"/><path d="M4 21c1-4.5 4-6.5 8-6.5s7 2 8 6.5"/>',
    'camera': '<rect x="3" y="7" width="18" height="13" rx="3"/><circle cx="12" cy="13.5" r="3.5"/><path d="M8 7l1.5-3h5L16 7"/>',
    'chat': '<path d="M4 5h16v11H10l-5 4v-4H4z"/><path d="M8 9h8M8 12h5"/>',
    'data': '<rect x="3" y="5" width="18" height="16" rx="3"/><path d="M3 10h18M8 3v4M16 3v4"/><circle cx="12" cy="15.5" r="1.5"/>',
    'mapa': '<path d="M12 21s7-6.2 7-11.5a7 7 0 10-14 0C5 14.8 12 21 12 21z"/><circle cx="12" cy="9.5" r="2.5"/>',
    'moeda': '<circle cx="12" cy="12" r="9"/><path d="M14.8 9c-.6-1-1.6-1.5-2.8-1.5-1.6 0-2.8.9-2.8 2.2 0 3 6 1.6 6 4.6 0 1.3-1.4 2.2-3.2 2.2-1.4 0-2.6-.6-3.2-1.7M12 5.5v13"/>',
    'olho': '<path d="M2 12s3.6-7 10-7 10 7 10 7-3.6 7-10 7S2 12 2 12z"/><circle cx="12" cy="12" r="3"/>',
    'chave': '<circle cx="8" cy="15" r="4"/><path d="M11 12l9-9M16 7l3 3"/>',
    'relogio': '<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3.500 2"/>',
    'cama': '<path d="M3 19v-9M3 15h18v4M21 15v-2a3 3 0 00-3-3h-7v5"/><circle cx="7" cy="12" r="1.7"/>',
    'prato': '<path d="M7 3v7a2 2 0 002 2v9M5 3v6M9 3v6M17 21v-8c-2 0-3-2-3-5s1.500-5 3-5z"/>',
    'alerta': '<path d="M12 4l9 16H3z"/><path d="M12 10v4M12 17v.5"/>',
    'estrela': '<path d="M12 3l2.7 5.600 6.100.8-4.500 4.200 1.200 6.100L12 16.800 6.500 19.700l1.200-6.100L3.200 9.400l6.100-.8z"/>',
    'repete': '<path d="M4 9a8 6 0 0114-2l2 2M20 15a8 6 0 01-14 2l-2-2M20 4v5h-5M4 20v-5h5"/>',
}

def icone(n):
    return f'<svg class="ico" viewBox="0 0 24 24" aria-hidden="true">{ICONES[n]}</svg>'

def cartoes(itens, numerados=False):
    """[(ícone, título curto, frase curta)]"""
    tag = 'ol' if numerados else 'ul'
    return f'<{tag} class="cartoes">' + ''.join(f'<li>{icone(i)}<strong>{t}</strong><span>{d}</span></li>' for i, t, d in itens) + f'</{tag}>'

def numeros(itens):
    """[(número grande, o que é)]"""
    return '<ul class="numerao">' + ''.join(f'<li><strong>{n}</strong><span>{t}</span></li>' for n, t in itens) + '</ul>'

def barras(titulo, itens):
    """[(rótulo, valor escrito, largura 0-100, cor)] cor: mata, ipe ou bromelia"""
    return (f'<figure class="barras"><figcaption>{titulo}</figcaption>' + ''.join(
        f'<div><span>{r}</span><b>{v}</b><i style="--v:{p}%;--c:var(--{c})"></i></div>' for r, v, p, c in itens) + '</figure>')

def rosca(titulo, fatias):
    """[(rótulo, percentual, cor)]"""
    ini, partes = 0, []
    for _, p, c in fatias:
        partes.append(f'var(--{c}) {ini}% {ini + p}%')
        ini += p
    partes.append(f'var(--linha) {ini}% 100%')
    legenda = ''.join(f'<li style="--c:var(--{c})"><b>{p}%</b> {r}</li>' for r, p, c in fatias)
    return (f'<figure class="rosca"><figcaption>{titulo}</figcaption><div aria-hidden="true" style="background:conic-gradient({",".join(partes)})"></div>'
            f'<ul>{legenda}</ul></figure>')

def fala(bicho, texto):
    return f'<p class="fala"><img src="/assets/ilus/{bicho}.webp" alt="" loading="lazy"><span>{texto}</span></p>'

def fonte(texto, url):
    return f'<p class="fonte-clara">Fonte: <a href="{url}" target="_blank" rel="noopener">{texto}</a></p>'

def calculadora(tipo, titulo, campos, saidas):
    """campos: [(nome, rótulo, valor inicial)]; saidas: [(nome, rótulo)]. As contas estão em sarue.js (CONTAS)."""
    return (f'<form class="calculadora" data-calc="{tipo}"><p><strong>{titulo}</strong></p><div>'
            + ''.join(f'<label>{r}<input type="number" inputmode="decimal" name="{n}" value="{v}" min="0"></label>' for n, r, v in campos)
            + '</div><ul class="numerao">' + ''.join(f'<li><strong data-saida="{n}">–</strong><span>{r}</span></li>' for n, r in saidas) + '</ul></form>')

def funil(*itens):
    return '<ol class="funil">' + ''.join(f'<li>{i}</li>' for i in itens) + '</ol>'

SITEMINDER = 'https://www.siteminder.com/pt/r/taxas-do-booking-com/'
MTUR = 'https://brasilturis.com.br/2025/09/09/redes-sociais-ja-influenciam-49-dos-brasileiros-na-hora-de-viajar/'

GUIAS = [
    {'slug': 'quantas-visualizacoes-tem-um-reel', 'publicado': '2026-12-31', 'mudou': '2026-12-31', 'bicho': 'vaga-lume',
     'titulo': 'Quantas visualizações tem um Reel? Estudo com 54 · Saruê',
     'h1': 'Quantas visualizações<br><em>tem um Reel?</em>', 'nome': 'Quantas visualizações tem um Reel? Contamos 54',
     'desc': 'Contamos os 54 Reels do nosso perfil, sem esconder os fracos: 3 deles trouxeram metade das visualizações. Veja os gráficos.',
     'lead': 'Contamos os 54 do nosso perfil. Os fracos também.',
     'corpo': numeros([('54', 'Reels contados'), ('452 mil', 'visualizações somadas'), ('3', 'vídeos trouxeram metade delas')])
        + rosca('De onde vieram as visualizações', [('dos 3 mais vistos', 50, 'bromelia'), ('dos 7 seguintes', 20, 'ipe'), ('dos outros 44', 30, 'mata')])
        + '<h2>O Reel comum</h2>'
        + barras('Quantos Reels ficaram em cada faixa', [('Até 1 mil', '9', 36, 'ipe'), ('De 1 a 5 mil', '25', 100, 'mata'), ('De 5 a 10 mil', '14', 56, 'mata'), ('Mais de 10 mil', '6', 24, 'bromelia')])
        + numeros([('3,3 mil', 'visualizações no Reel do meio da lista'), ('3x', 'o número de seguidores do perfil (1.110)')])
        + fala('sarue-balao', 'Viral é exceção. Quem publica sempre tem mais chance de achar a sua.')
        + '<h2>E os que estouraram?</h2>'
        + '<p>Abrimos 8 vídeos nossos e de clientes, de 39 mil a 3 milhões.</p>'
        + barras('Duração de cada um', [('Sirena, 3 mi', '24 s', 13, 'bromelia'), ('Marina Marques, 1,8 mi', '56 s', 30, 'mata'), ('Aruá, 640 mil', '1 min 20', 43, 'mata'),
            ('Pouso de Ícaro, 436 mil', '1 min 27', 46, 'mata'), ('Serra do Cipó, 96 mil', '3 min 08', 100, 'ipe'), ('Shaking The Bar, 83 mil', '47 s', 25, 'mata'),
            ('Shaking The Bar, 47 mil', '1 min 11', 38, 'mata'), ('De Sempre, 39 mil', '45 s', 24, 'mata')])
        + numeros([('7 de 8', 'têm mais de 40 segundos'), ('6 de 8', 'têm palavra na tela antes de 2 segundos'), ('5 de 8', 'têm gente antes de 2 segundos')])
        + '{reel:compre-cerveja-e-ganhe-um-brinde}'
        + '<h2>Use no seu</h2>'
        + cartoes([('chat', 'Palavra na tela', 'Já no 1º segundo'), ('perfil', 'Gente logo', 'Antes do lugar'), ('relogio', 'O tempo da história', 'Curto não é regra'), ('repete', 'Constância', 'Um em cada nove passou de 10 mil')])
        + '<h2>Como contamos</h2>'
        + '<p class="fonte-clara">Todos os Reels da aba do <a href="https://www.instagram.com/agencia.sarue/reels/" target="_blank" rel="noopener">@agencia.sarue</a> em 31/12/2026, inclusive collabs. Os 8 vídeos abertos: números de 28/12/2026; os da Aruá, informados pelo cliente. É um perfil só: mostra o que aconteceu com a gente, não uma regra do Instagram.</p>'
        + '<p><a href="/cases/">Veja os cases por dentro</a>.</p>'},

    {'slug': 'marketing-para-pousadas', 'publicado': '2026-12-28', 'mudou': '2026-12-28', 'bicho': 'tucano',
     'titulo': 'Marketing para pousadas: por onde começar · Agência Saruê',
     'h1': 'Marketing para pousadas:<br><em>por onde começar.</em>', 'nome': 'Marketing para pousadas: por onde começar',
     'desc': 'Um passo a passo visual para a pousada pequena atrair reserva direta: perfil, vídeos, WhatsApp e baixa temporada, com exemplos de Paraty.',
     'lead': 'Perfil, vídeo com gente e WhatsApp. Nesta ordem.',
     'corpo': '<h2>Onde o hóspede decide</h2>'
        + barras('Fonte de informação mais relevante para planejar viagem no Brasil', [
            ('Redes sociais', '49%', 49, 'bromelia'), ('Amigos e parentes', '45%', 45, 'mata')])
        + fonte('pesquisa MTur + Nexus, 2.500 entrevistas, agosto de 2025', MTUR)
        + '<h2>A conta da reserva direta</h2>'
        + numeros([('R$ 1.200', '3 noites a R$ 400'), ('R$ 180', 'comissão de 15% nessa reserva'), ('R$ 1.800', 'por mês, se 10 reservas virarem diretas')])
        + fonte('Booking cobra entre 10% e 25% (SiteMinder). 15% é o exemplo', SITEMINDER)
        + fala('sarue-apontando', 'O Booking traz quem não conhece você. Faça essa pessoa voltar direto.')
        + '<h2>1. Arrume o perfil</h2>'
        + cartoes([('perfil', 'Nome', '"Pousada" + cidade'), ('mapa', 'Bio', 'O que é, onde, para quem'), ('chat', 'Link', 'Abre o WhatsApp'),
                   ('cama', 'Destaques', 'Quartos, café, como chegar'), ('estrela', 'Fixados', 'Casa, quartos, depoimento')])
        + '<h2>2. Grave gente, não só quarto</h2>'
        + numeros([('640 mil', 'visualizações no vídeo da história do dono'), ('200 → 26 mil', 'seguidores da Pousada Aruá')])
        + '{reel:historia-junior-arua}'
        + '<h3>5 vídeos para esta semana</h3>'
        + cartoes([('perfil', 'Por que abriu', 'Você, no seu canto favorito'), ('prato', 'Café às 6h', 'A cozinha acordando'),
                   ('cama', 'O quarto', 'Da porta à janela'), ('mapa', 'O caminho', 'A pé até a praia'), ('chat', 'A pergunta', 'Respondida em 20 segundos')], True)
        + '<h2>3. Ajude a montar a viagem</h2>'
        + numeros([('436 mil', 'visualizações num roteiro de 4 dias, com preços')])
        + '{reel:pouso-de-icaro-roteiro-4-dias}'
        + '<h2>4. Encurte o caminho</h2>'
        + cartoes([('moeda', 'Valor total', 'De uma vez'), ('cama', '2 fotos', 'Do quarto certo'), ('data', 'Regras', 'O que inclui e cancelamento')])
        + '<h2>5. Venda a baixa temporada antes</h2>'
        + barras('Quando publicar', [('Publicação', '2 a 3 meses antes', 100, 'mata'), ('Viagem', 'baixa temporada', 30, 'ipe')])
        + '<p>Feriados e ideias no <a href="/calendario/">calendário 2027</a>.</p>'
        + '<h2>Anote toda semana</h2>'
        + cartoes([('chat', 'Chamaram', 'no WhatsApp'), ('olho', 'Vieram', 'do Instagram'), ('estrela', 'Fecharam', 'a reserva')])},

    {'slug': 'depender-menos-do-booking', 'publicado': '2026-12-28', 'mudou': '2026-12-31', 'bicho': 'sarue-balao',
     'titulo': 'Como depender menos do Booking: a conta e o plano · Saruê',
     'h1': 'Como depender menos<br><em>do Booking.</em>', 'nome': 'Como depender menos do Booking',
     'desc': 'Quanto a comissão do Booking leva da sua pousada, em gráficos, e 5 passos para o hóspede reservar direto na próxima vez.',
     'lead': 'Não é sair de lá. É fazer a segunda reserva vir direto.',
     'corpo': '<h2>Quanto fica na plataforma</h2>'
        + barras('Numa reserva de R$ 1.200', [('Comissão de 10%', 'R$ 120', 40, 'ipe'), ('Comissão de 15%', 'R$ 180', 60, 'ipe'), ('Comissão de 25%', 'R$ 300', 100, 'bromelia')])
        + fonte('Booking cobra entre 10% e 25% (SiteMinder). Veja a taxa do seu contrato', SITEMINDER)
        + '<h2>Em um ano</h2>'
        + numeros([('10', 'reservas de R$ 1.200 por mês'), ('R$ 1.800', 'de comissão por mês, a 15%'), ('R$ 21.600', 'por ano')])
        + calculadora('booking', 'Faça com os seus números', [('valor', 'Valor de uma reserva (R$)', 1200), ('reservas', 'Reservas por mês', 10), ('taxa', 'Comissão (%)', 15)],
                      [('mes', 'de comissão por mês'), ('ano', 'por ano')])
        + '<p><a href="/calculadoras/">Abrir as calculadoras em outra página</a>.</p>'
        + '<h3>Se parte virar direta</h3>'
        + barras('Fica no seu caixa em 12 meses (exemplo com 15%)', [('2 reservas por mês', 'R$ 4.320', 20, 'mata'), ('5 por mês', 'R$ 10.800', 50, 'mata'), ('10 por mês', 'R$ 21.600', 100, 'mata')])
        + fala('sarue-balao', 'Cada hóspede que volta direto é uma comissão a menos.')
        + '<h2>5 passos</h2>'
        + cartoes([('chat', 'Guarde o contato', 'No check-in, com permissão'), ('perfil', 'Perfil claro', 'Nome, cidade e link do WhatsApp'),
                   ('camera', 'Mostre gente', 'Quem recebe o hóspede'), ('estrela', 'Dê um motivo', 'Mimo para quem reserva direto'), ('repete', 'Chame de volta', 'Antes da baixa temporada')], True)
        + '<p class="fonte-clara">Antes de oferecer preço menor fora da plataforma, leia as regras do seu contrato.</p>'
        + '<h2>O caminho do hóspede</h2>'
        + '<ol class="funil"><li>Acha você no Booking</li><li>Se hospeda e gosta</li><li>Segue o seu Instagram</li><li>Volta pelo WhatsApp</li></ol>'
        + '{reel:historia-junior-arua}'
        + '<p><a href="/guias/marketing-para-pousadas/">Comece pelo perfil da pousada</a>.</p>'},

    {'slug': 'contratar-agencia-para-pousada', 'publicado': '2026-12-28', 'mudou': '2026-12-28', 'bicho': 'sarue-apontando',
     'titulo': 'Agência de marketing para pousada: como escolher · Saruê',
     'h1': '10 perguntas antes de contratar<br><em>uma agência para a sua pousada.</em>', 'nome': '10 perguntas antes de contratar uma agência para a sua pousada',
     'desc': 'O que perguntar a uma agência de marketing antes de fechar com a sua pousada ou hotel, o que uma boa resposta tem e os sinais de alerta.',
     'lead': 'Somos agência, então leia com esse desconto. Vale para qualquer uma.',
     'corpo': '<h2>Experiência</h2>'
        + cartoes([('perfil', '1. Quem vocês atenderam?', 'Peça o @ e olhe'), ('olho', '2. Aparece em público?', 'Reel qualquer um confere'),
                   ('alerta', '3. O que não funcionou?', 'Quem trabalha sabe contar')])
        + '<h2>Trabalho</h2>'
        + cartoes([('camera', '4. Quem grava e edita?', 'E com quem você fala'), ('data', '5. Quantas entregas?', 'Por escrito, por mês'),
                   ('chat', '6. O que precisam de mim?', '"Nada" é mau sinal'), ('relogio', '7. E a baixa temporada?', 'Plano 2 a 3 meses antes')])
        + '<h2>Dinheiro e contrato</h2>'
        + cartoes([('moeda', '8. O que fica de fora?', 'Deslocamento e anúncio'), ('chave', '9. De quem são os vídeos?', 'Têm que ser seus'),
                   ('estrela', '10. Como medir?', 'WhatsApp e reserva')])
        + fala('sarue-apontando', 'Combine o que vai ser medido antes de assinar.')
        + '<h2>Sinais de alerta</h2>'
        + '<ul class="alertas"><li>Garante viralizar</li><li>Mesmo post para todo mundo</li><li>Fala de alcance, nunca de reserva</li><li>Contrato longo sem saída</li></ul>'
        + '<h2>E a Saruê?</h2>'
        + barras('Dois vídeos do mesmo case: ninguém promete número', [('Sirena Tours', 'mais de 3 mi', 100, 'mata'), ('Restaurante De Sempre', '39 mil', 3, 'ipe')])
        + cartoes([('mapa', 'Quem atendemos', 'Pousada Aruá, Pouso de Ícaro, Vila Lorenzi, Sirena'), ('chat', 'De você', 'A história, acesso e resposta rápida'),
                   ('moeda', 'Preço', 'Depende de volume, prazo e gravação')])
        + '<p>Confira <a href="/cases/">os cases com números</a> e o <a href="/video-para-pousada/">vídeo para pousada</a>.</p>'
        + '{reel:compre-cerveja-e-ganhe-um-brinde}'},

    {'slug': 'marketing-para-restaurantes', 'publicado': '2026-12-28', 'mudou': '2026-12-31', 'bicho': 'beija-flor',
     'titulo': 'Marketing para restaurantes: como encher dias fracos · Saruê',
     'h1': 'Marketing para restaurantes:<br><em>como encher os dias fracos.</em>', 'nome': 'Marketing para restaurantes: como encher os dias fracos',
     'desc': 'Ideias visuais de marketing para restaurante, bar e café venderem mais nos dias parados: motivo para ir, vídeo que dá fome e conta do delivery.',
     'lead': 'Sábado enche sozinho. O problema é a terça.',
     'corpo': rosca('Bares e restaurantes em julho de 2026', [('com lucro', 42, 'mata'), ('empataram', 37, 'ipe'), ('no prejuízo', 20, 'bromelia')])
        + fonte('Abrasel', 'https://eshoje.com.br/economia/2026/09/lucro-cresce-em-bares-e-restaurantes-mas-maioria-ainda-enfrenta-dificuldades/')
        + '<h2>Quanto sobra de R$ 50</h2>'
        + barras('Antes de comida e equipe', [('Na mesa, no Pix', 'R$ 50,00', 100, 'mata'), ('iFood Básico (12% + 3,2%)', 'R$ 42,40', 85, 'ipe'), ('iFood Entrega (23% + 3,2%)', 'R$ 36,90', 74, 'bromelia')])
        + fonte('taxas de dezembro de 2026 reunidas pela Stone, sem mensalidade', 'https://conteudo.stone.com.br/vender-no-delivery')
        + calculadora('delivery', 'Faça com os seus números', [('valor', 'Pedido médio (R$)', 50), ('pedidos', 'Pedidos por mês no app', 300), ('taxa', 'Taxa total do app (%)', 26.2)],
                      [('mes', 'ficam no app por mês'), ('ano', 'por ano')])
        + '<p><a href="/calculadoras/">Abrir as calculadoras em outra página</a>.</p>'
        + '<h2>1. Dê nome ao dia fraco</h2>'
        + cartoes([('prato', 'Prato só de terça', 'Quantidade limitada'), ('perfil', 'Chef na mesa', 'Contando a receita'),
                   ('estrela', 'Quarta de vinho', 'Em taça, com quem explica'), ('mapa', 'Mesa dos vizinhos', 'Menu de quem é da rua')])
        + fala('sarue-balao', 'Repita por 8 semanas antes de julgar.')
        + '<h2>2. Vídeo que dá fome</h2>'
        + cartoes([('olho', 'De perto', 'Queijo, calda, chapa'), ('camera', 'Luz da janela', 'Sem flash, lente limpa'), ('relogio', '1º segundo', 'O melhor primeiro')])
        + '{reel:foodporn-pizzaria-queijo}'
        + '<h2>3. Mostre quem cozinha</h2>'
        + numeros([('290 mil', 'visualizações'), ('27', 'cortes do reality Shaking The Bar')])
        + '{reel:corte-de-realityshow-stb-caio}'
        + '<h2>4. Leve para o WhatsApp</h2>'
        + barras('Parte do faturamento do delivery', [('Aplicativos', '54%', 54, 'bromelia'), ('WhatsApp', '26%', 26, 'mata')])
        + fonte('pesquisa Abrasel, 2025', 'https://mercadoeconsumo.com.br/16/03/2025/foodservice/whatsapp-representa-26-do-faturamento-com-delivery-em-bares-e-restaurantes/')
        + '<p>Com licença do cliente: 1 aviso por semana, com foto.</p>'
        + '<h2>5. Collab com o vizinho</h2>'
        + cartoes([('cama', 'Pousada', 'indica o seu prato'), ('repete', 'Collab', 'um vídeo, dois públicos'), ('prato', 'Você', 'recebe o turista')])
        + '<h2>Plano de 4 semanas</h2>'
        + '<ol class="funil"><li><b>Semana 1</b> escolher o dia e contar as mesas</li><li><b>Semana 2</b> gravar 3 vídeos num turno</li>'
          '<li><b>Semana 3</b> publicar 2 dias antes e avisar no WhatsApp</li><li><b>Semana 4</b> comparar e trocar uma coisa</li></ol>'
        + '<p>Datas que puxam movimento no <a href="/calendario/">calendário 2027</a>.</p>'},

    {'slug': 'pousada-na-baixa-temporada', 'publicado': '2026-12-29', 'mudou': '2026-12-29', 'bicho': 'sarue-dormindo',
     'titulo': 'Pousada na baixa temporada: como encher · Agência Saruê',
     'h1': 'Pousada na baixa temporada:<br><em>venda antes.</em>', 'nome': 'Pousada na baixa temporada: como encher',
     'desc': 'Os meses sem feriado de 2027 em um gráfico, o que publicar antes deles e ideias para a pousada não ficar vazia.',
     'lead': 'Quem espera o mês chegar, chega atrasado.',
     'corpo': barras('Feriados nacionais e pontos facultativos em 2027, por mês', [
            ('Abril', '1', 33, 'ipe'), ('Maio', '2', 67, 'mata'), ('Junho', '0', 0, 'bromelia'), ('Julho', '0', 0, 'bromelia'),
            ('Agosto', '0', 0, 'bromelia'), ('Setembro', '1', 33, 'ipe'), ('Outubro', '1', 33, 'ipe'), ('Novembro', '3', 100, 'mata')])
        + '<p class="fonte-clara">Do nosso <a href="/calendario/">calendário 2027</a>. Julho tem férias escolares. Feriado da sua cidade conta também.</p>'
        + '<h2>Quando começar, para agosto</h2>'
        + funil('<b>Maio</b> escolher o motivo da viagem', '<b>Junho</b> gravar e publicar', '<b>Julho</b> repetir e responder', '<b>Agosto</b> receber')
        + '<h2>Dê um motivo</h2>'
        + cartoes([('data', 'Meio de semana', 'Um pacote de 3 noites'), ('chat', 'Trabalho remoto', 'Mostre a mesa e o wi-fi'),
                   ('prato', 'Comida da estação', 'Parceria com o vizinho'), ('mapa', 'Trilha vazia', 'O lugar sem fila'),
                   ('estrela', 'Quem já veio', 'Convite direto no WhatsApp'), ('cama', 'A dois', 'Silêncio e café tarde')])
        + fala('sarue-dormindo', 'Cidade vazia é vantagem. Filme o sossego.')
        + '<h2>O que mostrar</h2>'
        + numeros([('436 mil', 'visualizações num roteiro de 4 dias com preços')])
        + '{reel:pouso-de-icaro-roteiro-4-dias}'
        + '<p><a href="/guias/marketing-para-pousadas/">Arrume o perfil antes</a>.</p>'},

    {'slug': 'ideias-de-reels-para-pousada', 'publicado': '2026-12-29', 'mudou': '2026-12-29', 'bicho': 'morpho',
     'titulo': '12 ideias de Reels para pousada gravar no celular · Saruê',
     'h1': '12 ideias de Reels<br><em>para a sua pousada.</em>', 'nome': '12 ideias de Reels para pousada',
     'desc': '12 vídeos curtos para pousada gravar com o celular, separados por gente, casa e região, com exemplos reais de Paraty.',
     'lead': 'Escolha 3. Grave no mesmo dia.',
     'corpo': '<h2>Gente</h2>'
        + cartoes([('perfil', '1. Por que abriu', 'Você, no seu canto'), ('prato', '2. Quem faz o café', '6h, cozinha ligada'),
                   ('chat', '3. A pergunta', 'A que mais chega'), ('estrela', '4. O hóspede', 'Com autorização')], True)
        + numeros([('640 mil', 'visualizações na história do dono da Pousada Aruá')])
        + '{reel:historia-junior-arua}'
        + '<h2>Casa</h2>'
        + cartoes([('cama', '5. O quarto', 'Da porta à janela'), ('olho', '6. A vista', '7 segundos, sem narração'),
                   ('prato', '7. A mesa', 'O café de perto'), ('repete', '8. Antes e depois', 'A reforma')])
        + '<h2>Região</h2>'
        + cartoes([('mapa', '9. O caminho', 'A pé até a praia'), ('data', '10. Roteiro', 'Dias e preços'),
                   ('relogio', '11. Se chover', 'O que fazer'), ('moeda', '12. Quanto custa', 'Um fim de semana')])
        + numeros([('436 mil', 'visualizações no roteiro de 4 dias do Pouso de Ícaro')])
        + '{reel:pouso-de-icaro-roteiro-4-dias}'
        + '<h2>Cada vídeo em 3 partes</h2>'
        + funil('<b>1º segundo</b> a frase que prende', '<b>Meio</b> mostre, não explique', '<b>Fim</b> um pedido só')},

    {'slug': 'marketing-para-passeios', 'publicado': '2026-12-29', 'mudou': '2026-12-29', 'bicho': 'sarue-andando',
     'titulo': 'Marketing para passeio de barco e receptivo · Saruê',
     'h1': 'Marketing para passeios:<br><em>encha o barco.</em>', 'nome': 'Marketing para passeios de barco e receptivos',
     'desc': 'Como passeio de escuna, jeep e receptivo vendem mais pelo Instagram e WhatsApp, com um Reel real de mais de 3 milhões de visualizações.',
     'lead': 'O turista decide na véspera, pelo celular.',
     'corpo': numeros([('3 mi', 'visualizações num Reel da Paraty Sirena Tours'), ('129 mil', 'curtidas no mesmo vídeo')])
        + '{reel:compre-cerveja-e-ganhe-um-brinde}'
        + '<h2>4 vídeos que todo passeio tem</h2>'
        + cartoes([('estrela', 'A cena engraçada', 'O dia a dia a bordo'), ('olho', 'O mar', 'Água, gruta, ilha'),
                   ('chat', 'O turista', 'Saindo do passeio'), ('perfil', 'A tripulação', 'Quem cuida de você')])
        + '{reel:passeio-de-escuna-versao-sirena}'
        + '<h2>Do vídeo ao embarque</h2>'
        + funil('Vê o Reel', 'Abre o perfil', 'Chama no WhatsApp', 'Embarca')
        + '<h2>Deixe pronto no WhatsApp</h2>'
        + cartoes([('relogio', 'Horário', 'Saída e volta'), ('moeda', 'Preço', 'Adulto e criança'), ('mapa', 'Ponto de encontro', 'Com o mapa'), ('alerta', 'Se chover', 'Como remarca')])
        + fala('sarue-andando', 'Resposta rápida vale mais que desconto.')
        + '<p>Veja o <a href="/cases/sirena-tours/">case da Sirena por dentro</a> e o nosso <a href="/video-para-passeio/">vídeo para passeio</a>.</p>'},
]
