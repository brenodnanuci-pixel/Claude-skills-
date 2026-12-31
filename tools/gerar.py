"""Gera as páginas do site a partir do catálogo e do topo/rodapé da home.
Uso: python3 tools/gerar.py   (refaz site/portfolio, cases/paraty, turismo, gastronomia, diagnostico,
contato, calendario, 404.html, sitemap.xml e os blocos marcados da home)."""
import datetime, hashlib, json, re, html, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from catalogo import DESTAQUES, DEPOIMENTOS, FILTROS, slug
from guias import GUIAS, SITEMINDER, calculadora, cartoes, fonte, funil, numeros
from cases import CASES

RAIZ = pathlib.Path(__file__).resolve().parent.parent / 'site'
URL = 'https://agenciasarue.com.br'
ZAP = 'https://wa.me/5512991152935?text='
CAT = {c['id']: c for c in json.loads((RAIZ / 'assets/portfolio/catalogo.json').read_text())}
home = (RAIZ / 'index.html').read_text()

# capa leve (.webp) para as grades; o .jpg continua para o Google
for i in CAT:
    w = RAIZ / f'assets/portfolio/{i}.webp'
    if not w.exists():
        from PIL import Image
        im = Image.open(w.with_suffix('.jpg')).convert('RGB'); im.thumbnail((432, 768)); im.save(w, quality=70)
TOPO = home[home.index('<!--topo-->'):home.index('<!--/topo-->') + 12]
RODAPE = home[home.index('<!--rodape-->'):home.index('<!--/rodape-->') + 14]
e = html.escape

def reel(i, mostra_resultado=True):
    c = CAT[i]
    sub = c['titulo'] if c['titulo'] != c['cliente'] else c['formato']
    capa = f'{c["titulo"]}: vídeo de {c["cliente"]}' if c['titulo'] != c['cliente'] else f'{c["cliente"]}: vídeo de {c["formato"].lower()}'
    selo = f'<em class="selo">{e(c["resultado"])}</em>' if mostra_resultado and c['resultado'] else ''
    return (f'<li data-cat="{" ".join(c["cats"])}"><button class="reel" data-video="/assets/portfolio/{i}.mp4" '
            f'data-loop="/assets/portfolio/{i}-loop.mp4" aria-label="Assistir: {e(c["cliente"])}, {e(sub)}">'
            f'<img src="/assets/portfolio/{i}.webp" alt="{e(capa)}" loading="lazy" width="540" height="960">{selo}'
            f'<span class="reel-info"><strong>{e(c["cliente"])}</strong><span>{e(sub)}</span></span></button></li>')

def espalha(ids, filtros=True, janela=4):
    """Reordena para vídeos parecidos (mesmo formato, série ou cliente) não ficarem vizinhos,
    nem na grade inteira nem dentro de cada filtro. Mantém a ordem original quando não há conflito."""
    def chaves(i, cat=None):
        if cat == slug(CAT[i]['formato']): return {('c', CAT[i]['cliente'])}  # no filtro da pasta, formato e série são sempre iguais
        return {('s', i.split('-')[0]), ('c', CAT[i]['cliente']), ('f', CAT[i]['formato'])}
    # primeiro distribui cada formato por igual ao longo da grade (senão os formatos grandes sobram juntos no fim)
    qtd, vez = {}, {}
    for i in ids: qtd[CAT[i]['formato']] = qtd.get(CAT[i]['formato'], 0) + 1
    def frac(i):
        f = CAT[i]['formato']; vez[f] = vez.get(f, 0) + 1
        return (vez[f] - .5) / qtd[f]
    pos = {i: frac(i) for i in ids}
    resto, saida, por_cat = sorted(ids, key=pos.get), [], {}
    def custo(n, i):
        listas = [(None, saida)] + [(c, por_cat.get(c, [])) for c in CAT[i]['cats'] if filtros]
        return (sum((janela - d) * len(chaves(i, c) & chaves(v, c)) for c, l in listas
                    for d, v in enumerate(reversed(l[-janela:]))), n)
    while resto:
        _, i = min((custo(n, i), i) for n, i in enumerate(resto[:10]))
        resto.remove(i); saida.append(i)
        for c in CAT[i]['cats']: por_cat.setdefault(c, []).append(i)
    return saida

def grade(ids, filtros=True):
    ids = espalha(ids, filtros)
    f = ''
    if filtros:
        ops = [('', 'Todos'), ('turismo', 'Turismo')] + [(slug(n), n) for n in FILTROS]
        ops = [(k, n) for k, n in ops if not k or any(k in CAT[i]['cats'] for i in ids)]
        f = ('<div class="filtros" role="group" aria-label="Filtrar trabalhos">' + ''.join(
            f'<button aria-pressed="{"true" if not k else "false"}" data-filtro="{k}">{n}</button>' for k, n in ops) + '</div>')
    return f + '<ul class="grade-reels">' + ''.join(reel(i) for i in ids) + '</ul>' + PLAYER

PLAYER = ('<dialog class="player" aria-label="Vídeo do portfólio"><video controls playsinline></video>'
          '<button class="fecha" aria-label="Fechar vídeo">×</button></dialog>')

def zap(txt):
    from urllib.parse import quote
    return ZAP + quote(txt)

def ld(dados):
    return '<script type="application/ld+json">' + json.dumps({'@context': 'https://schema.org', **dados}, ensure_ascii=False).replace('</', '<\\/') + '</script>\n'

def pagina(caminho, titulo, descricao, corpo, extra='', capa_og='/assets/og.jpg'):
    url = URL + caminho
    secao = re.match('/(guias|cases)/.', caminho)
    trilha = [('Início', URL + '/')] + ([(secao[1].title(), f'{URL}/{secao[1]}/')] if secao else []) + [(titulo.split(' · ')[0], url)]
    extra += ld({'@type': 'BreadcrumbList', 'itemListElement': [
        {'@type': 'ListItem', 'position': n, 'name': nome, 'item': u} for n, (nome, u) in enumerate(trilha, 1)]})
    head = home[:home.index('<!--topo-->')]
    head = re.sub(r'<title>.*?</title>', f'<title>{e(titulo)}</title>', head)
    head = re.sub(r'(<meta name="description" content=")[^"]*', lambda m: m[1] + e(descricao), head)
    head = re.sub(r'(<link rel="canonical" href=")[^"]*', lambda m: m[1] + url, head)
    head = re.sub(r'(<meta property="og:url" content=")[^"]*', lambda m: m[1] + url, head)
    head = re.sub(r'(<meta property="og:title" content=")[^"]*', lambda m: m[1] + e(titulo), head)
    head = re.sub(r'(<meta property="og:description" content=")[^"]*', lambda m: m[1] + e(descricao), head)
    head = head.replace(URL + '/assets/og.jpg', URL + capa_og)
    head = re.sub(r'<script type="application/ld\+json">.*?</script>\s*', '', head, flags=re.S)
    head = head.replace('<div class="abertura"', '<div hidden class="abertura"').replace('</head>', extra + '</head>')
    destino = RAIZ / caminho.strip('/') / 'index.html' if caminho.endswith('/') else RAIZ / caminho.lstrip('/')
    destino.parent.mkdir(parents=True, exist_ok=True)
    destino.write_text(head + TOPO + '\n\n  <main class="interna">\n' + corpo + '\n  </main>\n\n  ' + RODAPE + '\n</html>\n')

def chamada(titulo='Bora?', texto='Conte um pouco do seu negócio. Em até 24h úteis você recebe um diagnóstico do seu Instagram, de graça.',
            msg='Olá, vim pelo site da Agência Saruê e quero conversar.', rotulo='Chamada · WhatsApp'):
    return f'''<section class="chamada" aria-label="Chamada para contato">
      <p class="rotulo rotulo-claro">Próximo passo</p>
      <h2 class="surge">{titulo}</h2>
      <p>{texto}</p>
      <div class="chamada-acoes">
        <a class="btn btn-ipe" href="/diagnostico/" data-rotulo="Chamada · Diagnóstico grátis">Quero o diagnóstico grátis</a>
        <a class="btn btn-linha" href="{zap(msg)}" data-rotulo="{e(rotulo)}" target="_blank" rel="noopener">Conversar no WhatsApp ↗</a>
      </div>
    </section>'''

def topo_pagina(rotulo, titulo, texto='', bicho=''):
    return f'''<section class="pagina-topo">
      <div><p class="rotulo">{rotulo}</p>
      <h1 class="surge">{titulo}</h1>
      {f'<p class="lead surge">{texto}</p>' if texto else ''}</div>
      {f'<img class="bicho" src="/assets/ilus/{bicho}.webp" alt="" aria-hidden="true">' if bicho else ''}
    </section>'''

def leia(*slugs):
    itens = ''.join(f'<li><a href="/guias/{g["slug"]}/">{e(g["nome"])} →</a></li>' for g in GUIAS if g['slug'] in slugs)
    return f'<section class="leia"><p class="rotulo">Para ler com calma</p><ul>{itens}</ul></section>'

# foco da agência: turismo e gastronomia aparecem primeiro
todos = sorted(CAT, key=lambda i: not ({'turismo', 'gastronomia'} & set(CAT[i]['cats'])))
por = lambda cat: [i for i in todos if cat in CAT[i]['cats']]

# ---------- Portfólio ----------
pagina('/portfolio/', 'Portfólio · Agência Saruê', f'{len(todos)} vídeos de turismo, gastronomia, anúncios e pessoas feitos pela Agência Saruê.',
       topo_pagina('Portfólio completo', f'{len(todos)} vídeos.<br><em>Um jeito de contar.</em>',
                   'Anúncios, histórias de fundador, food porn, cortes de reality e de podcast, depoimentos e animação. Passe o mouse para ver em movimento e clique para assistir com som.', 'morpho')
       + f'<section class="trabalhos">{grade(todos)}</section>' + chamada())

# ---------- Case Paraty ----------
# Números lidos no Instagram em 28/12/2026 (views da Aruá: informadas pelo cliente)
VIRAIS = [
    ('compre-cerveja-e-ganhe-um-brinde', 'Paraty Sirena Tours', 'Passeio de escuna', 'https://www.instagram.com/reel/DRkq5AQESFX/',
     [('3 mi', 'visualizações'), ('129 mil', 'curtidas'), ('1.395', 'comentários')],
     'Uma placa no bar da escuna, "compre uma cerveja e ganhe um brinde", e um vendedor que levou o brinde ao pé da letra. Humor com o dia a dia do passeio e uma pergunta no fim: quem está certo? O público respondeu nos comentários e o vídeo passou de 3 milhões.',
     '2025-11-27'),
    ('historia-junior-arua', 'Pousada Aruá', 'A história do dono', 'https://www.instagram.com/reel/DR2AvJ5jq-V/',
     [('640 mil', 'visualizações'), ('72 mil', 'curtidas'), ('3.688', 'comentários')],
     'O Junior comprou uma pousada que precisava de reforma do chão ao teto, com um Instagram de 200 seguidores. Em vez de quarto arrumado, contamos a compra, a obra e o dia em que a primeira excursão chegou. O perfil foi de 200 para 26 mil seguidores.',
     '2025-12-04'),
    ('pouso-de-icaro-roteiro-4-dias', 'Pouso de Ícaro', 'Roteiro de 4 dias em Paraty', 'https://www.instagram.com/reel/DTtGZeJEgoY/',
     [('436 mil', 'visualizações'), ('23 mil', 'curtidas'), ('286', 'comentários')],
     'Um roteiro completo de 4 dias em Paraty, com a diária na pousada, os passeios e quanto custa cada coisa. Conteúdo útil que o turista salva e manda para quem vai viajar junto, com a pousada no centro do plano.',
     '2026-01-19'),
    ('icaro-desempre-paraty', 'Restaurante De Sempre', 'Com o Pouso de Ícaro', 'https://www.instagram.com/reel/DSDHDnwgBkW/',
     [('39 mil', 'visualizações'), ('1.470', 'curtidas'), ('37', 'comentários')],
     '"Não cometa esse erro ao visitar Paraty": um gancho que prende, e a resposta é um restaurante fora do Centro Histórico, com prato a partir de R$ 29. Turismo e gastronomia no mesmo vídeo, em collab entre a pousada e o restaurante.',
     '2025-12-09'),
]
ids_virais = [v[0] for v in VIRAIS]
NUMEROS_PARATY = """<dl class="numeros">
          <div class="destaque"><dt>visualizações em 4 Reels</dt><dd><span data-count="4.1" data-dec="1">4,1</span> mi</dd></div>
          <div><dt>no vídeo mais visto</dt><dd><span data-count="3">3</span> mi</dd></div>
          <div><dt>curtidas somadas</dt><dd><span data-count="225">225</span> mil</dd></div>
          <div><dt>seguidores na Aruá, antes</dt><dd data-count="200">200</dd></div>
          <div><dt>seguidores na Aruá, hoje</dt><dd><span data-count="26">26</span> mil</dd></div>
          <div><dt>comentários somados</dt><dd data-count="5406">5.406</dd></div>
        </dl>"""

def viral(i, cli, sub, url, nums, txt, _):
    dl = ''.join(f'<div><dt>{d}</dt><dd>{n}</dd></div>' for n, d in nums)
    return (f'\n        <li class="viral surge"><ul class="grade-reels um">{reel(i, False)}</ul><div>'
            f'<p class="rotulo">{e(cli)} · {e(sub)}</p><dl class="numeros">{dl}</dl><p>{e(txt)}</p>'
            f'<a href="{url}" target="_blank" rel="noopener">Ver no Instagram ↗</a></div></li>')

paraty = [i for i in todos if i not in ids_virais and ('Paraty' in CAT[i]['cliente'] or CAT[i]['cliente'] in ('Pousada Aruá', 'Pouso de Ícaro'))][:16]
pagina('/cases/paraty/', 'Como viralizamos pousadas e passeios em Paraty · Agência Saruê',
       'Case Paraty: 4 Reels de pousadas, passeio de escuna e restaurante que somaram 4,1 milhões de visualizações no Instagram. Veja como a Agência Saruê fez.',
       f'''<section class="case case-pagina">
      <div class="case-texto">
        <p class="rotulo rotulo-claro">Case · Paraty, RJ</p>
        <h1 class="surge">Como viralizamos hospedagens<br><em>e passeios em Paraty?</em></h1>
        <p class="surge">Pousadas, um passeio de escuna e um restaurante. Nenhum vídeo patrocinado, 100% orgânico: só histórias reais, contadas no ritmo do Reel. Somados, 4 vídeos passaram de 4,1 milhões de visualizações.</p>
        {NUMEROS_PARATY}
        <p class="fonte">Números lidos no Instagram de cada perfil em 28/12/2026. Visualizações da Aruá: informadas pelo cliente.</p>
      </div>
      <div class="case-video">
        <ul class="grade-reels um">{reel('compre-cerveja-e-ganhe-um-brinde', False)}</ul>
      </div>
    </section>

    <section class="trabalhos">
      <header class="secao-topo"><p class="rotulo">Os virais</p><h2 class="surge">4 vídeos,<br><em>4 jeitos de contar.</em></h2></header>
      <ol class="virais">{''.join(viral(*v) for v in VIRAIS)}
      </ol>
    </section>

    <section class="historia">
      <ol class="capitulos">
        <li class="surge"><b>01 · Gente antes de produto</b><h2>Ninguém compartilha um quarto.</h2><p>As pessoas compartilham o dono que apostou tudo numa reforma, o vendedor da escuna e o turista montando a viagem. O lugar aparece, mas quem segura o vídeo é gente.</p></li>
        <li class="surge"><b>02 · Gancho nos 2 primeiros segundos</b><h2>Uma frase que obriga a ficar.</h2><p>"Não cometa esse erro em Paraty", uma placa de promoção, um roteiro com preço. O começo decide se o vídeo roda ou morre.</p></li>
        <li class="surge"><b>03 · Útil ou engraçado</b><h2>Motivo para salvar ou marcar alguém.</h2><p>Roteiro com preço, humor do dia a dia e uma pergunta no fim. É isso que leva o vídeo para o direct dos amigos e para quem nunca ouviu falar da marca.</p></li>
        <li class="surge"><b>04 · Collab entre negócios</b><h2>Paraty inteira no mesmo perfil.</h2><p>Pousada indica restaurante, passeio aparece no roteiro da pousada. Publicados em collab, os vídeos somam o público de todos os perfis.</p></li>
      </ol>
    </section>

    <section class="trabalhos">
      <header class="secao-topo"><p class="rotulo">Mais de Paraty</p><h2 class="surge">A cidade<br><em>em série.</em></h2></header>
      <ul class="grade-reels">{''.join(reel(i) for i in paraty)}</ul>{PLAYER}
    </section>
''' + leia('marketing-para-pousadas', 'marketing-para-restaurantes') + chamada('Sua vez?', 'A sua pousada, restaurante ou passeio também tem uma história. A gente ajuda a contar.'),
       ''.join(ld({'@type': 'VideoObject', 'name': f'{cli}: {sub}', 'description': txt[:200],
                   'thumbnailUrl': URL + f'/assets/portfolio/{i}.jpg', 'contentUrl': URL + f'/assets/portfolio/{i}.mp4',
                   'uploadDate': dia + 'T12:00:00-03:00', 'publisher': {'@id': URL + '/#agencia'}})
               for i, cli, sub, _, _, txt, dia in VIRAIS))

# ---------- Nichos ----------
def nicho(caminho, titulo, desc, rot, h1, lead, dores, cat, extra_ids=(), perguntas=(), bicho='', guias=()):
    ids = list(dict.fromkeys(list(extra_ids) + por(cat)))[:16]
    itens = ''.join(f'<li class="surge"><h3>{d}</h3><p>{r}</p></li>' for d, r in dores)
    faq = ''.join(f'<details><summary>{p}</summary><p>{r}</p></details>' for p, r in perguntas)
    servico = ld({'@type': 'Service', 'name': titulo.split(' · ')[0], 'description': desc, 'url': URL + caminho,
                  'provider': {'@id': URL + '/#agencia'}, 'areaServed': 'BR'})
    pagina(caminho, titulo, desc, topo_pagina(rot, h1, lead, bicho) + f'''
    <section class="dores"><header class="secao-topo"><p class="rotulo">O que a gente resolve</p></header><ul class="lista-dores">{itens}</ul></section>
    <section class="trabalhos"><header class="secao-topo"><p class="rotulo">Trabalhos do segmento</p><h2 class="surge">Feito por<br><em>quem entende.</em></h2></header>
      {grade(ids, False)}<p class="nota"><a href="/portfolio/?filtro={cat}">Ver todos os vídeos de {cat} →</a></p></section>
    <section class="perguntas" aria-labelledby="perguntas-titulo"><h2 id="perguntas-titulo" class="surge">Antes de<br><em>começar.</em></h2><div class="lista-perguntas">{faq}</div></section>''' + leia(*guias) + chamada(), servico)

nicho('/turismo/', 'Marketing para pousadas, hotéis e passeios · Agência Saruê',
      'Vídeos e Instagram para pousadas, hotéis e passeios venderem mais direto, sem depender só de Booking e agências.',
      'Turismo e hospedagem', 'Mais reserva direta.<br><em>Menos comissão.</em>',
      'Para pousadas, hotéis pequenos, passeios e receptivos que querem encher a agenda com quem chega pelo Instagram e pelo WhatsApp.',
      [('Dependência do Booking', 'De <a href="https://www.siteminder.com/pt/r/taxas-do-booking-com/" target="_blank" rel="noopener">10% a 25% de cada reserva</a> fica com a plataforma. A gente faz conteúdo que leva o hóspede a chamar direto no WhatsApp.'),
       ('Baixa temporada vazia', 'Calendário de conteúdo pensado para o meio da semana e os meses fracos, não só para o feriado.'),
       ('Perfil que ninguém conhece', 'Histórias reais do lugar e de quem cuida dele, como no case da Aruá: de 200 para 26 mil seguidores.'),
       ('Passeio que vende só no boca a boca', 'Vídeos do passeio, depoimentos de turistas e anúncios para lotar as saídas.')],
      'turismo', ['historia-junior-arua'],
      [('Que tipo de vídeo vocês fazem para turismo?', '<a href="/video-para-pousada/">Vídeo para pousada</a> e <a href="/video-para-passeio/">vídeo para passeio</a>: a história do dono, roteiro da cidade, depoimento, trend e anúncio. Os resultados estão nos <a href="/cases/">cases</a>.'),
       ('Vocês atendem pousadas e passeios fora de Ubatuba?', 'Sim, no Brasil todo. Roteiro, edição e gestão de conteúdo acontecem a distância. Para gravar no local, a gente avalia deslocamento e logística com você.'),
       ('Minha pousada é pequena e quase ninguém segue o perfil. Faz sentido?', 'Faz. A Pousada Aruá, do nosso <a href="/cases/paraty/">case em Paraty</a>, tinha cerca de 200 seguidores quando contamos a história do dono. Hoje são 26 mil. Cada caso é um caso e ninguém pode prometer número, mas perfil pequeno não é impedimento.'),
       ('Preciso receber uma equipe de filmagem?', 'Não obrigatoriamente. Podemos editar o que você grava no celular ou assumir roteiro, captação e direção, conforme a necessidade.'),
       ('Quanto custa?', 'Depende do volume de vídeos, dos prazos e de ter ou não captação no local. Depois de uma primeira conversa você recebe uma proposta clara, antes de qualquer início.'),
       ('Dá para contratar só para a temporada?', 'Sim. Atendemos trabalhos pontuais e pacotes mensais.'),
       ('Por onde eu começo?', 'Pelo <a href="/diagnostico/">diagnóstico grátis</a>: você responde 6 perguntas e recebe 3 ajustes práticos para o seu Instagram.')], bicho='tucano', guias=('marketing-para-pousadas', 'contratar-agencia-para-pousada'))
nicho('/gastronomia/', 'Marketing para restaurantes, bares e cafés · Agência Saruê',
      'Vídeos que dão fome: food porn, cortes, trends e anúncios para restaurantes, bares e cafés encherem as mesas.',
      'Gastronomia', 'Mesa cheia<br><em>também em dia fraco.</em>',
      'Para restaurantes, bares, cafés e marcas de bebida que querem ser lembrados antes do delivery.',
      [('Casa vazia na terça', 'Conteúdo e anúncio pensados para os dias fracos, com motivo para sair de casa.'),
       ('Refém do delivery', 'Perfil que leva o cliente para a mesa e para o seu WhatsApp, sem a taxa do aplicativo.'),
       ('Prato bonito que não aparece', 'Food porn que dá fome: luz, textura, som e ritmo de Reel.'),
       ('Bartender e chef sem rosto', 'Cortes e talking heads que viram a sua equipe em personagem, como na série do Shaking The Bar.')],
      'gastronomia', perguntas=[
       ('Vocês atendem restaurantes fora de Ubatuba?', 'Sim, no Brasil todo. Roteiro, edição e gestão de conteúdo acontecem a distância. Para gravar na sua casa, a gente avalia deslocamento e logística com você.'),
       ('Posso mandar os vídeos que a minha equipe grava?', 'Pode. A gente trabalha com o material que você envia ou assume roteiro, captação e direção, conforme a necessidade.'),
       ('Posso contratar só a edição?', 'Sim. Dá para contratar só a edição, um trabalho pontual ou um pacote mensal com conteúdo e gestão do perfil.'),
       ('Que tipo de vídeo vocês fazem para gastronomia?', '<a href="/video-de-comida-para-restaurante/">Vídeo de comida</a> em primeiro lugar. Food porn, cortes, trends, anúncios, animação e vídeos com quem está na cozinha ou no balcão. Tem exemplo de cada um no <a href="/portfolio/">portfólio</a>.'),
       ('Quanto custa?', 'Depende do volume de vídeos, dos prazos e de ter ou não captação no local. Depois de uma primeira conversa você recebe uma proposta clara, antes de qualquer início.'),
       ('Por onde eu começo?', 'Pelo <a href="/diagnostico/">diagnóstico grátis</a>: você responde 6 perguntas e recebe 3 ajustes práticos para o seu Instagram.')], bicho='beija-flor', guias=('marketing-para-restaurantes',))

# ---------- Cases por cliente ----------
for c in CASES:
    i, u = c['video'], f'/cases/{c["slug"]}/'
    pagina(u, c['titulo'], c['desc'], topo_pagina(f'<a href="/cases/">Cases</a> · {c["tipo"]}', c['h1'], c['lead'])
           + f'''<article class="guia">{numeros(c['numeros'])}
      <p class="fonte-clara">Números públicos do Instagram em 28/12/2026. {c.get('nota', '')} <a href="{c['reel']}" target="_blank" rel="noopener">Conferir no Instagram ↗</a></p>
      <video class="video-case" controls playsinline preload="none" width="540" height="960" poster="/assets/portfolio/{i}.jpg" src="/assets/portfolio/{i}.mp4" aria-label="Vídeo do case {e(c['cliente'])}"></video>
      <h2>O vídeo por dentro</h2>{funil(*[f'<b>{t}</b> {d}' for t, d in c['tempo']])}
      <h2>Para usar no seu negócio</h2>{cartoes(c['levar'])}</article>
    <section class="trabalhos"><header class="secao-topo"><p class="rotulo">Mais vídeos</p></header><ul class="grade-reels">{''.join(reel(x) for x in c['mais'])}</ul>{PLAYER}</section>'''
           + leia(*c['guias']) + chamada('Sua vez?', 'O seu negócio também tem uma história. A gente ajuda a contar.', f'Olá, vi o case {c["cliente"]} no site da Saruê.', f'Case · {c["slug"]}'),
           ld({'@type': 'VideoObject', 'name': c['titulo'].split(' · ')[0], 'description': c['desc'], 'thumbnailUrl': URL + f'/assets/portfolio/{i}.jpg',
               'contentUrl': URL + f'/assets/portfolio/{i}.mp4', 'uploadDate': c['dia'] + 'T12:00:00-03:00', 'publisher': {'@id': URL + '/#agencia'}}),
           f'/assets/portfolio/{i}.jpg')

def cartao_case(url, video, nome, num, oque):
    return (f'<li class="surge"><a href="{url}"><img src="/assets/portfolio/{video}.webp" alt="" loading="lazy" width="432" height="768">'
            f'<h2>{e(nome)}</h2><p><strong>{num}</strong> {oque}</p><span>Ver o case →</span></a></li>')
pagina('/cases/', 'Cases de turismo e gastronomia com números · Agência Saruê',
       'Cases da Agência Saruê em pousada, passeio, bar e destino, com os números públicos e cada vídeo explicado segundo a segundo.',
       topo_pagina('Cases', 'Números que<br><em>qualquer um confere.</em>', 'Cada vídeo aberto por dentro, segundo a segundo.', 'sarue-apontando')
       + '<section class="lista-guias lista-cases"><ul>' + cartao_case('/cases/paraty/', 'icaro-desempre-paraty', 'Paraty inteira', '4,1 mi', 'de visualizações em 4 Reels')
       + ''.join(cartao_case(f'/cases/{c["slug"]}/', c['video'], c['cliente'], *c['numeros'][0]) for c in CASES) + '</ul></section>'
       + leia('quantas-visualizacoes-tem-um-reel') + chamada())

# ---------- Serviços ----------
def servico(caminho, titulo, desc, rot, h1, lead, bicho, videos, cartas, link_todos, passos, guias, negocio, extra=''):
    pagina(caminho, titulo, desc, topo_pagina(rot, h1, lead, bicho)
           + f'<section class="trabalhos">{grade(videos, False)}<p class="nota">{link_todos}</p></section>'
           + f'<article class="guia">{extra}<h2>O que entra</h2>{cartoes(cartas)}<h2>Como funciona</h2>{funil(*passos)}</article>'
           + leia(*guias) + chamada(msg=f'Olá, quero vídeo para {negocio}.', rotulo=titulo.split(' · ')[0] + ' · WhatsApp'),
           ld({'@type': 'Service', 'name': titulo.split(' · ')[0], 'description': desc, 'url': URL + caminho,
               'provider': {'@id': URL + '/#agencia'}, 'areaServed': 'BR'}))

servico('/video-de-comida-para-restaurante/', 'Vídeo de comida para restaurante · Agência Saruê',
        'Vídeo de comida para restaurante, bar e café: food porn, gente na cozinha e anúncio, com exemplos reais feitos pela Agência Saruê.',
        'Gastronomia', 'Vídeo de comida<br><em>que dá fome.</em>', 'Queijo puxando, chapa chiando e quem faz. Veja os de verdade.', 'beija-flor',
        list(dict.fromkeys(['foodporn-pizzaria-queijo'] + por('gastronomia')))[:12],
        [('olho', 'De perto', 'Textura e brilho'), ('camera', 'Luz certa', 'Sem flash'), ('prato', 'Som da cozinha', 'Dá mais fome que música'), ('relogio', '1º segundo', 'O melhor primeiro')],
        '<a href="/portfolio/?filtro=gastronomia">Ver todos os vídeos de gastronomia →</a>',
        ['Conversa sobre a casa', 'Roteiro curto', 'Você grava, ou a gente grava', 'Edição e publicação'], ('marketing-para-restaurantes',), 'o meu restaurante')
servico('/video-para-pousada/', 'Vídeo para pousada e hotel pequeno · Agência Saruê',
        'Vídeo para pousada e hotel pequeno: a história do dono, o café, o quarto e o roteiro da cidade, com exemplos reais de Paraty.',
        'Hospedagem', 'Vídeo para pousada<br><em>com gente dentro.</em>', 'Quarto bonito todo mundo tem. A sua história, não.', 'tucano',
        ['historia-junior-arua', 'pouso-de-icaro-roteiro-4-dias', 'quarto-antes-x-depois', 'cafe-icaro-com-duda', 'reforma-arua', 'bolo-de-chocolate', 'cfe-da-manha-icaro', 'vila-lorenzi-pular-na-terra'],
        [('perfil', 'Quem recebe', 'O dono na frente da câmera'), ('cama', 'A casa', 'Da porta à janela'), ('prato', 'O café', 'Cedo, na cozinha'), ('mapa', 'O roteiro', 'O que fazer por perto')],
        'Veja por dentro o <a href="/cases/pousada-arua/">case da Pousada Aruá</a> e o do <a href="/cases/pouso-de-icaro/">Pouso de Ícaro</a>.',
        ['Conversa sobre a casa e o hóspede', 'Roteiro com a sua história', 'Você grava no celular, ou a gente grava', 'Edição, legenda e publicação'],
        ('ideias-de-reels-para-pousada', 'contratar-agencia-para-pousada', 'pousada-na-baixa-temporada'), 'a minha pousada',
        numeros([('640 mil', 'visualizações na história do dono da Aruá'), ('436 mil', 'no roteiro do Pouso de Ícaro')]))
servico('/video-para-passeio/', 'Vídeo para passeio de barco, jeep e receptivo · Saruê',
        'Vídeo para passeio de escuna, lancha, jeep e receptivo: a cena a bordo, o mar e o turista contando, com exemplos reais de Paraty.',
        'Passeios', 'Vídeo para passeio<br><em>que dá vontade de ir.</em>', 'O mar vende. A tripulação vende mais.', 'sarue-andando',
        ['compre-cerveja-e-ganhe-um-brinde', 'passeio-de-escuna-versao-sirena', 'agua-cristalina', 'depoimento-isa-e-jonatan', 'lancha-mamangua', 'gruta-secreta', 'anuncio-turismo-1-4x4', 'escuna-pet-friendly'],
        [('estrela', 'A cena a bordo', 'O que só acontece ali'), ('olho', 'A água', 'Praia, gruta e ilha'), ('chat', 'O turista', 'Contando na saída'), ('moeda', 'O anúncio', 'Para lotar a saída')],
        'Veja por dentro o <a href="/cases/sirena-tours/">case da Sirena Tours</a>.',
        ['Conversa sobre o passeio', 'Roteiro curto', 'Você grava a bordo, ou a gente grava', 'Edição, legenda e publicação'],
        ('marketing-para-passeios', 'quantas-visualizacoes-tem-um-reel'), 'o meu passeio',
        numeros([('3 mi', 'visualizações num Reel da Paraty Sirena Tours'), ('24 s', 'de vídeo')]))

# ---------- Calculadoras ----------
pagina('/calculadoras/', 'Calculadora de comissão do Booking e taxa do iFood · Saruê',
       'Calculadora grátis: veja quanto a comissão do Booking leva da sua pousada e quanto a taxa do iFood leva do restaurante, por mês e por ano.',
       topo_pagina('Ferramenta grátis', 'Quanto fica<br><em>no aplicativo?</em>', 'Troque os números pelos seus. A conta sai na hora e nada é enviado.', 'sarue-espiando')
       + '<article class="guia"><h2>Pousada: comissão do Booking</h2>'
       + calculadora('booking', 'Os seus números', [('valor', 'Valor de uma reserva (R$)', 1200), ('reservas', 'Reservas por mês', 10), ('taxa', 'Comissão (%)', 15)],
                     [('mes', 'de comissão por mês'), ('ano', 'por ano')])
       + fonte('Booking cobra entre 10% e 25% (SiteMinder). Veja a taxa do seu contrato', SITEMINDER)
       + '<p><a href="/guias/depender-menos-do-booking/">Como depender menos do Booking</a>.</p>'
       + '<h2>Restaurante: taxa do delivery</h2>'
       + calculadora('delivery', 'Os seus números', [('valor', 'Pedido médio (R$)', 50), ('pedidos', 'Pedidos por mês no app', 300), ('taxa', 'Taxa total do app (%)', 26.2)],
                     [('mes', 'ficam no app por mês'), ('ano', 'por ano')])
       + fonte('iFood: Básico 12%, Entrega 23%, mais 3,2% do pagamento pelo app. Taxas de dezembro de 2026 reunidas pela Stone, sem mensalidade', 'https://conteudo.stone.com.br/vender-no-delivery')
       + '<p><a href="/guias/marketing-para-restaurantes/">Como encher os dias fracos</a>.</p></article>'
       + chamada('Quer parte disso de volta?', 'A gente olha o seu Instagram e mostra 3 ajustes para vender mais direto. De graça.', 'Olá, usei a calculadora no site da Saruê e quero vender mais direto.', 'Calculadoras · WhatsApp'))

# ---------- Diagnóstico ----------
pagina('/diagnostico/', 'Diagnóstico gratuito do seu Instagram · Agência Saruê',
       'Receba um diagnóstico gratuito do Instagram da sua pousada, restaurante ou passeio, com 3 ajustes para vender mais direto.',
       topo_pagina('Diagnóstico gratuito', 'O que está travando<br><em>o seu Instagram?</em>',
                   'Responda 6 perguntas. A gente olha o seu perfil e te manda pelo WhatsApp 3 ajustes práticos para atrair mais cliente. Sem custo e sem compromisso.', 'sarue-espiando') + '''
    <section class="formulario">
      <form data-lead="diagnostico" class="form">
        <label>Seu nome<input name="nome" required autocomplete="name"></label>
        <label>Nome do negócio<input name="negocio" required></label>
        <label>Tipo de negócio<select name="tipo" required><option value="">Escolha</option><option>Pousada ou hotel</option><option>Restaurante, bar ou café</option><option>Passeio ou receptivo</option><option>Outro</option></select></label>
        <label>Cidade<input name="cidade" required autocomplete="address-level2"></label>
        <label>@ do Instagram<input name="instagram" required placeholder="@seunegocio"></label>
        <label>Maior desafio hoje<select name="desafio" required><option value="">Escolha</option><option>Pouca reserva ou venda direta</option><option>Dias ou meses fracos</option><option>Perfil com pouco alcance</option><option>Não tenho tempo para postar</option><option>Outro</option></select></label>
        <button class="btn btn-mata" type="submit">Enviar e abrir o WhatsApp</button>
        <p class="aviso">Ao enviar, seus dados vão para a Agência Saruê e o WhatsApp abre com a mensagem pronta. Usamos só para responder você.</p>
      </form>
      <div class="ao-lado"><ol class="passos-diag">
        <li><b>1</b>Você responde as perguntas.</li><li><b>2</b>A gente analisa o seu perfil.</li><li><b>3</b>Você recebe 3 ajustes pelo WhatsApp.</li>
      </ol>
      <figure class="exemplo">
        <figcaption>Exemplo do que chega para você <small>Pousada inventada, só para mostrar o formato</small></figcaption>
        <blockquote>
          <p>Oi, Ana! Olhamos o perfil da pousada. Três ajustes para começar:</p>
          <p><strong>1. Bio.</strong> Hoje ela diz "seu refúgio na serra". Troque por "Pousada para casais em Cunha, a 10 min do centro. Reserve pelo WhatsApp". Quem chega entende na hora o que é e onde fica.</p>
          <p><strong>2. Destaques.</strong> Faltam quartos e como chegar, as duas dúvidas que mais travam uma reserva. Dá para montar com fotos que você já postou.</p>
          <p><strong>3. Próximo vídeo.</strong> Conte por que você largou a cidade para abrir a pousada. Comece por essa frase, olhando para a câmera.</p>
        </blockquote>
      </figure></div>
    </section>''')

# ---------- Contato ----------
pagina('/contato/', 'Contato · Agência Saruê', 'Fale com a Agência Saruê pelo WhatsApp ou Instagram. Atendemos pousadas, restaurantes e passeios no Brasil todo.',
       topo_pagina('Contato', 'Chega mais.', 'A gente responde rápido. O saruê é que é noturno.', 'sarue-andando') + f'''
    <section class="contatos">
      <a class="contato-card" href="{zap('Olá, vim pelo site da Agência Saruê e quero conversar sobre um projeto.')}" target="_blank" rel="noopener"><span class="rotulo">WhatsApp</span><strong>(12) 99115-2935</strong><span>Resposta no mesmo dia útil</span></a>
      <a class="contato-card" href="https://instagram.com/agencia.sarue" target="_blank" rel="noopener"><span class="rotulo">Instagram</span><strong>@agencia.sarue</strong><span>Bastidores e trabalhos novos</span></a>
      <a class="contato-card destaque" href="/diagnostico/"><span class="rotulo">Diagnóstico grátis</span><strong>Analisamos o seu perfil</strong><span>3 ajustes práticos, sem custo</span></a>
    </section>''')

# ---------- Calendário (material gratuito) ----------
datas = [('01/01', 'sex', 'Confraternização Universal', 'feriado', 'Réveillon: pacotes, ceia, vista para os fogos.'),
         ('09/02', 'ter', 'Carnaval', 'feriado', 'Feriadão: anuncie pacotes de 4 noites e cardápio de bloco com antecedência de 4 semanas.'),
         ('26/03', 'sex', 'Sexta-feira Santa', 'feriado', 'Páscoa: cardápio de peixe, pacotes de 3 noites.'),
         ('28/03', 'dom', 'Páscoa', 'data', 'Almoço de Páscoa e café da manhã especial.'),
         ('21/04', 'qua', 'Tiradentes', 'feriado', 'Feriado no meio da semana: emende com promoções de terça a domingo.'),
         ('01/05', 'sáb', 'Dia do Trabalho', 'feriado', 'Fim de semana prolongado em alguns estados.'),
         ('09/05', 'dom', 'Dia das Mães', 'data', 'Uma das datas mais fortes do ano para restaurantes. Reserva de mesa e menu fechado.'),
         ('27/05', 'qui', 'Corpus Christi', 'ponto facultativo', 'Feriadão de 4 dias: pacote de quinta a domingo.'),
         ('28/05', 'sex', 'Dia do Hambúrguer', 'data', 'Promoção e conteúdo de bastidor da chapa.'),
         ('12/06', 'sáb', 'Dia dos Namorados', 'data', 'Jantar a dois e diária romântica: comece a divulgar em maio.'),
         ('jun', '', 'Festas juninas', 'temporada', 'Cardápio junino, arraiá e decoração no Reel.'),
         ('jul', '', 'Férias escolares', 'temporada', 'Alta para turismo em família: pacotes e passeios com criança.'),
         ('10/07', 'sáb', 'Dia da Pizza', 'data', 'Rodízio, combo e o famoso puxa-queijo.'),
         ('08/08', 'dom', 'Dia dos Pais', 'data', 'Almoço de domingo e experiências para presentear.'),
         ('07/09', 'ter', 'Independência', 'feriado', 'Emende segunda e terça com pacote de 4 noites.'),
         ('15/09', 'qua', 'Dia do Cliente', 'data', 'Agradeça quem já veio: cupom para voltar.'),
         ('27/09', 'seg', 'Dia Mundial do Turismo', 'data', 'Conteúdo sobre o destino e os bastidores da sua casa.'),
         ('12/10', 'ter', 'Nossa Senhora Aparecida e Dia das Crianças', 'feriado', 'Feriado + crianças: programação em família.'),
         ('02/11', 'ter', 'Finados', 'feriado', 'Emenda de segunda a terça.'),
         ('15/11', 'seg', 'Proclamação da República', 'feriado', 'Fim de semana de 3 dias.'),
         ('20/11', 'sáb', 'Dia da Consciência Negra', 'feriado', 'Feriado nacional desde 2024.'),
         ('26/11', 'sex', 'Black Friday', 'data', 'Venda antecipada de diárias e vale-presente para o Natal.'),
         ('25/12', 'sáb', 'Natal', 'feriado', 'Ceia, menu de Natal e vale-presente.'),
         ('31/12', 'sex', 'Réveillon 2028', 'data', 'Abra as reservas em setembro: quem chega primeiro, enche.')]
linha = lambda ds: ''.join(f'<tr><td><b>{d}</b> <span>{w}</span></td><td><strong>{n}</strong><small>{t}</small></td><td>{dica}</td></tr>' for d, w, n, t, dica in ds)
ABERTAS = 4  # janeiro a março ficam à vista; o resto pede contato
tabela_cal = lambda ds: f'<table><thead><tr><th>Data</th><th>O quê</th><th>Ideia de conteúdo</th></tr></thead><tbody>{linha(ds)}</tbody></table>'
pagina('/calendario/', 'Calendário 2027 para turismo e gastronomia · Agência Saruê',
       'Calendário gratuito de feriados e datas de 2027 para pousadas, restaurantes e passeios, com uma ideia de conteúdo para cada data.',
       topo_pagina('Material gratuito', 'Calendário 2027<br><em>do turismo e da gastronomia.</em>',
                   'Os feriados nacionais e as datas que mais vendem em 2027, com uma ideia de conteúdo para cada uma. O começo do ano está aberto. Para o resto, deixe seu contato e veja na hora.', 'vaga-lume') + f'''
    <section class="calendario">{tabela_cal(datas[:ABERTAS])}</section>
    <section class="formulario">
      <form data-lead="calendario" class="form">
        <label>Seu nome<input name="nome" required autocomplete="name"></label>
        <label>WhatsApp ou e-mail<input name="contato" required></label>
        <label>Tipo de negócio<select name="tipo" required><option value="">Escolha</option><option>Pousada ou hotel</option><option>Restaurante, bar ou café</option><option>Passeio ou receptivo</option><option>Outro</option></select></label>
        <button class="btn btn-mata" type="submit">Ver as outras {len(datas) - ABERTAS} datas</button>
        <p class="aviso">Seus dados vão só para a Agência Saruê. Às vezes mandamos uma dica boa, nunca spam.</p>
      </form>
    </section>
    <section class="calendario" data-liberado hidden>
      {tabela_cal(datas[ABERTAS:])}
      <p class="nota"><a class="btn btn-mata" href="/calendario/calendario-2027.ics" download data-rotulo="Calendário · Agenda">Pôr as datas na agenda</a></p>
      <p class="nota">Feriados estaduais e municipais variam: confira os da sua cidade. <button class="btn btn-mata" onclick="print()">Imprimir ou salvar em PDF</button></p>
    </section>''' + chamada())

def ics():
    linhas = ['BEGIN:VCALENDAR', 'VERSION:2.0', 'PRODID:-//Agencia Saruê//Calendario 2027//PT', 'CALSCALE:GREGORIAN']
    txt = lambda s: s.replace('\\', '\\\\').replace(',', '\\,').replace(';', '\\;')
    for d, _, nome, _, dica in datas:
        if '/' not in d: continue  # temporadas sem dia certo ficam de fora
        ano = 2027
        ini = datetime.date(ano, int(d[3:]), int(d[:2]))
        linhas += ['BEGIN:VEVENT', f'UID:{ini:%Y%m%d}@agenciasarue.com.br', 'DTSTAMP:20261228T000000Z',
                   f'DTSTART;VALUE=DATE:{ini:%Y%m%d}', f'DTEND;VALUE=DATE:{ini + datetime.timedelta(1):%Y%m%d}',
                   f'SUMMARY:{txt(nome)}', f'DESCRIPTION:{txt(dica)}', 'TRANSP:TRANSPARENT', 'END:VEVENT']
    def dobra(l):  # o padrão pede linhas de até 75 bytes
        partes = ['']
        for c in l:
            if len((partes[-1] + c).encode()) > 74: partes.append('')
            partes[-1] += c
        return '\r\n '.join(partes)
    return '\r\n'.join(map(dobra, linhas + ['END:VCALENDAR'])) + '\r\n'
(RAIZ / 'calendario/calendario-2027.ics').write_text(ics(), newline='')

# ---------- Guias ----------
def cartao_guia(g):
    return (f'<li class="surge"><a href="/guias/{g["slug"]}/"><img src="/assets/capas/{g["slug"]}.jpg" alt="" loading="lazy" width="1200" height="630">'
            f'<h2>{e(g["nome"])}</h2><span>Ler o guia →</span></a></li>')

pagina('/guias/', 'Guias de marketing para pousadas e restaurantes · Saruê',
       'Guias práticos da Agência Saruê para donos de pousada, passeio, restaurante, bar e café atraírem mais clientes pelo Instagram e pelo WhatsApp.',
       topo_pagina('Guias', 'Para fazer<br><em>com o que você tem.</em>', 'Passo a passo para quem cuida do negócio e do Instagram ao mesmo tempo. Sem termo difícil e com exemplo de verdade.', 'bromelia')
       + '<section class="lista-guias"><ul>' + ''.join(map(cartao_guia, GUIAS))
       + '</ul></section>' + chamada())
for g in GUIAS:
    u = f'/guias/{g["slug"]}/'
    capa_guia = f'/assets/capas/{g["slug"]}.jpg'
    corpo = re.sub(r'\{reel:([\w-]+)\}', lambda m: f'<ul class="grade-reels um">{reel(m[1])}</ul>', g['corpo'])
    dia = '/'.join(reversed(g['mudou'].split('-')))
    pagina(u, g['titulo'], g['desc'], topo_pagina('<a href="/guias/">Guias</a>', g['h1'], g['lead'], g['bicho'])
           + f'<article class="guia"><p class="assina">Por Agência Saruê · Atualizado em {dia}</p>{corpo}</article>' + PLAYER
           + leia(*[x['slug'] for x in GUIAS if x is not g])
           + chamada('Quer ajuda com isso?', 'Chame a gente e diga qual passo travou.',
                     f'Olá, li o guia "{g["nome"]}" no site da Saruê e quero ajuda.', f'Guia · {g["slug"]}'),
           ld({'@type': 'Article', 'headline': g['nome'], 'description': g['desc'], 'image': URL + capa_guia, 'inLanguage': 'pt-BR',
               'datePublished': g['publicado'], 'dateModified': g['mudou'], 'mainEntityOfPage': URL + u,
               'author': {'@type': 'Organization', '@id': URL + '/#agencia', 'name': 'Agência Saruê', 'url': URL + '/'}, 'publisher': {'@id': URL + '/#agencia'}}), capa_guia)

# ---------- 404 ----------
(RAIZ / '404.html').write_text(
    home[:home.index('<!--topo-->')].replace('<div class="abertura"', '<div hidden class="abertura"').replace('<title>', '<meta name="robots" content="noindex"><title>Página não encontrada · ', 1)
    + TOPO + '''
  <main class="interna"><section class="pagina-topo erro">
    <img src="/assets/ilus/sarue-espiando.webp" alt="" width="220">
    <p class="rotulo">Erro 404</p><h1>O saruê levou<br><em>esta página.</em></h1>
    <p class="lead">Ela não existe ou mudou de lugar. Que tal ver o que a gente faz?</p>
    <div class="chamada-acoes"><a class="btn btn-mata" href="/">Voltar ao início</a><a class="btn btn-mata" href="/portfolio/">Ver o portfólio</a></div>
  </section></main>
  ''' + RODAPE + '\n</html>\n')

# ---------- Home: blocos gerados ----------
def troca(s, nome, conteudo):
    a, b = f'<!--gerado:{nome}-->', f'<!--/gerado:{nome}-->'
    return s[:s.index(a) + len(a)] + conteudo + s[s.index(b):]
HOME_GUIAS = ('quantas-visualizacoes-tem-um-reel', 'marketing-para-pousadas', 'marketing-para-restaurantes', 'contratar-agencia-para-pousada')
home = troca(home, 'guias', '<ul>' + ''.join(cartao_guia(g).replace('h2>', 'h3>') for x in HOME_GUIAS for g in GUIAS if g['slug'] == x) + '</ul><p class="nota"><a href="/guias/">Ver os ' + str(len(GUIAS)) + ' guias →</a></p>')
home = troca(home, 'destaques', grade(DESTAQUES))
home = troca(home, 'depoimentos', '<ul class="grade-reels">' + ''.join(reel(i) for i in DEPOIMENTOS) + '</ul>')
home = re.sub(r'<strong>\+?\d+</strong> vídeos', f'<strong>{len(todos)}</strong> vídeos', home)
(RAIZ / 'index.html').write_text(home)

# ---------- Sitemap ----------
paginas = ['/', '/portfolio/', '/cases/paraty/', '/turismo/', '/gastronomia/', '/diagnostico/', '/calendario/', '/contato/', '/guias/', '/video-de-comida-para-restaurante/', '/video-para-pousada/', '/video-para-passeio/', '/calculadoras/', '/cases/'] + [f'/cases/{c["slug"]}/' for c in CASES] + [f'/guias/{g["slug"]}/' for g in GUIAS]
# lastmod só muda quando o conteúdo do <main> muda (o Google ignora datas que mudam à toa)
ARQ = pathlib.Path(__file__).parent / 'lastmod.json'
datas_mod = json.loads(ARQ.read_text()) if ARQ.exists() else {}
def lastmod(p):
    t = (RAIZ / p.strip('/') / 'index.html').read_text()
    h = hashlib.sha1(t[t.index('<main'):t.index('</main>')].encode()).hexdigest()[:12]
    if datas_mod.get(p, [''])[0] != h: datas_mod[p] = [h, datetime.date.today().isoformat()]
    return datas_mod[p][1]
(RAIZ / 'sitemap.xml').write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
                                  + ''.join(f'  <url><loc>{URL}{p}</loc><lastmod>{lastmod(p)}</lastmod></url>\n' for p in paginas) + '</urlset>\n')
ARQ.write_text(json.dumps(datas_mod, indent=1))
print('ok', len(todos), 'vídeos')
