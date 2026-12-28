"""Gera as páginas do site a partir do catálogo e do topo/rodapé da home.
Uso: python3 tools/gerar.py   (refaz site/portfolio, cases/arua, turismo, gastronomia, diagnostico,
contato, calendario, 404.html, sitemap.xml e os blocos marcados da home)."""
import datetime, hashlib, json, re, html, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from catalogo import DESTAQUES, DEPOIMENTOS

RAIZ = pathlib.Path(__file__).resolve().parent.parent / 'site'
URL = 'https://agenciasarue.com.br'
ZAP = 'https://wa.me/5512991152935?text='
CAT = {c['id']: c for c in json.loads((RAIZ / 'assets/portfolio/catalogo.json').read_text())}
home = (RAIZ / 'index.html').read_text()
TOPO = home[home.index('<!--topo-->'):home.index('<!--/topo-->') + 12]
RODAPE = home[home.index('<!--rodape-->'):home.index('<!--/rodape-->') + 14]
e = html.escape

def reel(i, mostra_resultado=True):
    c = CAT[i]
    sub = c['titulo'] if c['titulo'] != c['cliente'] else c['formato']
    selo = f'<em class="selo">{e(c["resultado"])}</em>' if mostra_resultado and c['resultado'] else ''
    return (f'<li data-cat="{" ".join(c["cats"])}"><button class="reel" data-video="/assets/portfolio/{i}.mp4" '
            f'data-loop="/assets/portfolio/{i}-loop.mp4" aria-label="Assistir: {e(c["cliente"])}, {e(sub)}">'
            f'<img src="/assets/portfolio/{i}.jpg" alt="" loading="lazy" width="540" height="960">{selo}'
            f'<span class="reel-info"><strong>{e(c["cliente"])}</strong><span>{e(sub)}</span></span></button></li>')

def grade(ids, filtros=True):
    f = ''
    if filtros:
        ops = [('', 'Todos'), ('turismo', 'Turismo'), ('gastro', 'Gastronomia'), ('anuncio', 'Anúncios'), ('gente', 'Pessoas e cortes'),
               ('depoimento', 'Depoimentos'), ('motion', 'Animação')]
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

def pagina(caminho, titulo, descricao, corpo, extra=''):
    url = URL + caminho
    extra += ld({'@type': 'BreadcrumbList', 'itemListElement': [
        {'@type': 'ListItem', 'position': 1, 'name': 'Início', 'item': URL + '/'},
        {'@type': 'ListItem', 'position': 2, 'name': titulo.split(' · ')[0], 'item': url}]})
    head = home[:home.index('<!--topo-->')]
    head = re.sub(r'<title>.*?</title>', f'<title>{e(titulo)}</title>', head)
    head = re.sub(r'(<meta name="description" content=")[^"]*', lambda m: m[1] + e(descricao), head)
    head = re.sub(r'(<link rel="canonical" href=")[^"]*', lambda m: m[1] + url, head)
    head = re.sub(r'(<meta property="og:url" content=")[^"]*', lambda m: m[1] + url, head)
    head = re.sub(r'(<meta property="og:title" content=")[^"]*', lambda m: m[1] + e(titulo), head)
    head = re.sub(r'(<meta property="og:description" content=")[^"]*', lambda m: m[1] + e(descricao), head)
    head = re.sub(r'<script type="application/ld\+json">.*?</script>\s*', '', head, flags=re.S)
    head = head.replace('<div class="abertura"', '<div hidden class="abertura"').replace('</head>', extra + '</head>')
    destino = RAIZ / caminho.strip('/') / 'index.html' if caminho.endswith('/') else RAIZ / caminho.lstrip('/')
    destino.parent.mkdir(parents=True, exist_ok=True)
    destino.write_text(head + TOPO + '\n\n  <main class="interna">\n' + corpo + '\n  </main>\n\n  ' + RODAPE + '\n</html>\n')

def chamada(titulo='Bora?', texto='Conte um pouco do seu negócio. Em até 24h úteis você recebe um diagnóstico do seu Instagram, de graça.'):
    return f'''<section class="chamada" aria-label="Chamada para contato">
      <p class="rotulo rotulo-claro">Próximo passo</p>
      <h2 class="surge">{titulo}</h2>
      <p>{texto}</p>
      <div class="chamada-acoes">
        <a class="btn btn-ipe" href="/diagnostico/" data-rotulo="Chamada · Diagnóstico grátis">Quero o diagnóstico grátis</a>
        <a class="btn btn-linha" href="{zap('Olá, vim pelo site da Agência Saruê e quero conversar.')}" target="_blank" rel="noopener">Conversar no WhatsApp ↗</a>
      </div>
    </section>'''

def topo_pagina(rotulo, titulo, texto=''):
    return f'''<section class="pagina-topo">
      <p class="rotulo">{rotulo}</p>
      <h1 class="surge">{titulo}</h1>
      {f'<p class="lead surge">{texto}</p>' if texto else ''}
    </section>'''

todos = list(CAT)
por = lambda cat: [i for i in todos if cat in CAT[i]['cats']]

# ---------- Portfólio ----------
pagina('/portfolio/', 'Portfólio · Agência Saruê', f'{len(todos)} vídeos de turismo, gastronomia, anúncios e pessoas feitos pela Agência Saruê.',
       topo_pagina('Portfólio completo', f'{len(todos)} vídeos.<br><em>Um jeito de contar.</em>',
                   'Anúncios, histórias de fundador, food porn, cortes de reality e de podcast, depoimentos e animação. Passe o mouse para ver em movimento e clique para assistir com som.')
       + f'<section class="trabalhos">{grade(todos)}</section>' + chamada())

# ---------- Case Aruá ----------
aru = [i for i in todos if CAT[i]['cliente'] == 'Pousada Aruá' and i != 'historia-junior-arua']
pagina('/cases/arua/', 'Case Pousada Aruá: de 200 para 26 mil seguidores · Agência Saruê',
       'Como um Reel com a história do dono levou a Pousada Aruá, em Paraty, de 200 para 26 mil seguidores no Instagram.',
       f'''<section class="case case-pagina">
      <div class="case-texto">
        <p class="rotulo rotulo-claro">Case · Pousada Aruá · Paraty, RJ</p>
        <h1 class="surge">De 200 para<br><em>26 mil seguidores.</em></h1>
        <p class="surge">Uma pousada recém-comprada, toda para reformar, num perfil que quase ninguém seguia. A gente não fez propaganda de quarto: contou a história de quem estava apostando tudo nela.</p>
        <dl class="numeros">
          <div><dt>seguidores antes</dt><dd data-count="200">200</dd></div>
          <div class="destaque"><dt>seguidores hoje</dt><dd><span data-count="26">26</span> mil</dd></div>
          <div><dt>visualizações do Reel</dt><dd><span data-count="640">640</span> mil</dd></div>
          <div><dt>curtidas</dt><dd><span data-count="72">72</span> mil</dd></div>
          <div><dt>comentários</dt><dd data-count="3688">3.688</dd></div>
          <div><dt>compartilhamentos</dt><dd data-count="2046">2.046</dd></div>
        </dl>
        <p class="fonte">Curtidas, comentários e seguidores: Instagram da @aruaparaty em 23/12/2026. Visualizações e compartilhamentos: print do Reel enviado pelo cliente.</p>
      </div>
      <div class="case-video">
        <ul class="grade-reels um">{reel('historia-junior-arua', False)}</ul>
      </div>
    </section>

    <section class="historia">
      <ol class="capitulos">
        <li class="surge"><b>01 · O desafio</b><h2>Uma pousada que ninguém conhecia.</h2><p>O Junior comprou uma pousada em Paraty que precisava de reforma do chão ao teto. O Instagram tinha cerca de 200 seguidores e a temporada estava chegando.</p></li>
        <li class="surge"><b>02 · A ideia</b><h2>Vender a história, não o quarto.</h2><p>Todo hotel mostra cama arrumada e café da manhã. A Saruê propôs o contrário: mostrar o dono, a obra, o medo de ter feito a maior loucura da vida e a virada. Gente torce por gente.</p></li>
        <li class="surge"><b>03 · O Reel</b><h2>80 segundos, do entulho à primeira excursão.</h2><p>Roteiro, captação e edição da Saruê: a compra, a obra com amigos e fornecedores, os detalhes da reforma e o dia em que a primeira excursão chegou. Publicado em 4 de dezembro de 2025, em collab com o perfil da pousada.</p></li>
        <li class="surge"><b>04 · O resultado</b><h2>O país inteiro conheceu a Aruá.</h2><p>640 mil visualizações, mais de 3.600 comentários de gente torcendo pelo Junior e um perfil que saiu de 200 para 26 mil seguidores. A partir daí, a pousada passou a ter público para cada novo conteúdo.</p></li>
        <li class="surge"><b>05 · A continuação</b><h2>Um perfil que virou série.</h2><p>Depois do Reel, a Saruê seguiu produzindo para a Aruá e para outros negócios de Paraty: a reforma, a inauguração, a parte 2 da história, quartos, café da manhã, passeios e a vida na cidade.</p></li>
      </ol>
    </section>

    <section class="trabalhos">
      <header class="secao-topo"><p class="rotulo">Outros vídeos da Aruá</p><h2 class="surge">A história<br><em>continua.</em></h2></header>
      <ul class="grade-reels">{''.join(reel(i) for i in aru)}</ul>{PLAYER}
    </section>

    <section class="trabalhos">
      <header class="secao-topo"><p class="rotulo">Os prints</p></header>
      <div class="prints">
        <a href="/assets/arua-visualizacoes.jpeg" target="_blank" rel="noopener"><img src="/assets/arua-visualizacoes.jpeg" alt="Print do Reel da Pousada Aruá com 640 mil visualizações" loading="lazy"></a>
        <a href="/assets/arua-reel.jpeg" target="_blank" rel="noopener"><img src="/assets/arua-reel.jpeg" alt="Print do Reel com 71,6 mil curtidas, 3.684 comentários e 2.046 compartilhamentos" loading="lazy"></a>
        <a href="/assets/arua-perfil.jpeg" target="_blank" rel="noopener"><img src="/assets/arua-perfil.jpeg" alt="Print do perfil da Pousada Aruá com 25,6 mil seguidores" loading="lazy"></a>
      </div>
    </section>
''' + chamada('Sua vez?', 'A sua pousada, restaurante ou passeio também tem uma história. A gente ajuda a contar.'),
       ld({'@type': 'VideoObject', 'name': 'A história do Junior e da Pousada Aruá',
           'description': 'Reel de 80 segundos com a história do dono da Pousada Aruá, em Paraty: a compra, a reforma e a primeira excursão.',
           'thumbnailUrl': URL + '/assets/portfolio/historia-junior-arua.jpg', 'contentUrl': URL + '/assets/portfolio/historia-junior-arua.mp4',
           'uploadDate': '2025-12-04T12:00:00-03:00', 'duration': 'PT1M20S', 'publisher': {'@id': URL + '/#agencia'}}))

# ---------- Nichos ----------
def nicho(caminho, titulo, desc, rot, h1, lead, dores, cat, extra_ids=(), perguntas=()):
    ids = list(dict.fromkeys(list(extra_ids) + por(cat)))[:16]
    itens = ''.join(f'<li class="surge"><h3>{d}</h3><p>{r}</p></li>' for d, r in dores)
    faq = ''.join(f'<details><summary>{p}</summary><p>{r}</p></details>' for p, r in perguntas)
    servico = ld({'@type': 'Service', 'name': titulo.split(' · ')[0], 'description': desc, 'url': URL + caminho,
                  'provider': {'@id': URL + '/#agencia'}, 'areaServed': 'BR'})
    pagina(caminho, titulo, desc, topo_pagina(rot, h1, lead) + f'''
    <section class="dores"><header class="secao-topo"><p class="rotulo">O que a gente resolve</p></header><ul class="lista-dores">{itens}</ul></section>
    <section class="trabalhos"><header class="secao-topo"><p class="rotulo">Trabalhos do segmento</p><h2 class="surge">Feito por<br><em>quem entende.</em></h2></header>
      {grade(ids, False)}<p class="nota"><a href="/portfolio/">Ver o portfólio completo →</a></p></section>
    <section class="perguntas" aria-labelledby="perguntas-titulo"><h2 id="perguntas-titulo" class="surge">Antes de<br><em>começar.</em></h2><div class="lista-perguntas">{faq}</div></section>''' + chamada(), servico)

nicho('/turismo/', 'Marketing para pousadas, hotéis e passeios · Agência Saruê',
      'Vídeos e Instagram para pousadas, hotéis e passeios venderem mais direto, sem depender só de Booking e agências.',
      'Turismo e hospedagem', 'Mais reserva direta.<br><em>Menos comissão.</em>',
      'Para pousadas, hotéis pequenos, passeios e receptivos que querem encher a agenda com quem chega pelo Instagram e pelo WhatsApp.',
      [('Dependência do Booking', 'Comissões de 15% a 30% em cada reserva. Conteúdo que faz o hóspede chamar direto no WhatsApp.'),
       ('Baixa temporada vazia', 'Calendário de conteúdo pensado para o meio da semana e os meses fracos, não só para o feriado.'),
       ('Perfil que ninguém conhece', 'Histórias reais do lugar e de quem cuida dele, como no case da Aruá: de 200 para 26 mil seguidores.'),
       ('Passeio que vende só no boca a boca', 'Vídeos do passeio, depoimentos de turistas e anúncios para lotar as saídas.')],
      'turismo', ['historia-junior-arua'],
      [('Vocês atendem pousadas e passeios fora de Ubatuba?', 'Sim, no Brasil todo. Roteiro, edição e gestão de conteúdo acontecem a distância. Para gravar no local, a gente avalia deslocamento e logística com você.'),
       ('Minha pousada é pequena e quase ninguém segue o perfil. Faz sentido?', 'Faz. A <a href="/cases/arua/">Pousada Aruá</a> tinha cerca de 200 seguidores quando contamos a história do dono. Hoje são 26 mil. Cada caso é um caso e ninguém pode prometer número, mas perfil pequeno não é impedimento.'),
       ('Preciso receber uma equipe de filmagem?', 'Não obrigatoriamente. Podemos editar o que você grava no celular ou assumir roteiro, captação e direção, conforme a necessidade.'),
       ('Quanto custa?', 'Depende do volume de vídeos, dos prazos e de ter ou não captação no local. Depois de uma primeira conversa você recebe uma proposta clara, antes de qualquer início.'),
       ('Dá para contratar só para a temporada?', 'Sim. Atendemos trabalhos pontuais e pacotes mensais.'),
       ('Por onde eu começo?', 'Pelo <a href="/diagnostico/">diagnóstico grátis</a>: você responde 6 perguntas e recebe 3 ajustes práticos para o seu Instagram.')])
nicho('/gastronomia/', 'Marketing para restaurantes, bares e cafés · Agência Saruê',
      'Vídeos que dão fome: food porn, cortes, trends e anúncios para restaurantes, bares e cafés encherem as mesas.',
      'Gastronomia', 'Mesa cheia<br><em>também em dia fraco.</em>',
      'Para restaurantes, bares, cafés e marcas de bebida que querem ser lembrados antes do delivery.',
      [('Casa vazia na terça', 'Conteúdo e anúncio pensados para os dias fracos, com motivo para sair de casa.'),
       ('Refém do delivery', 'Perfil que leva o cliente para a mesa e para o seu WhatsApp, sem a taxa do aplicativo.'),
       ('Prato bonito que não aparece', 'Food porn que dá fome: luz, textura, som e ritmo de Reel.'),
       ('Bartender e chef sem rosto', 'Cortes e talking heads que viram a sua equipe em personagem, como na série do Shaking The Bar.')],
      'gastro', perguntas=[
       ('Vocês atendem restaurantes fora de Ubatuba?', 'Sim, no Brasil todo. Roteiro, edição e gestão de conteúdo acontecem a distância. Para gravar na sua casa, a gente avalia deslocamento e logística com você.'),
       ('Posso mandar os vídeos que a minha equipe grava?', 'Pode. A gente trabalha com o material que você envia ou assume roteiro, captação e direção, conforme a necessidade.'),
       ('Posso contratar só a edição?', 'Sim. Dá para contratar só a edição, um trabalho pontual ou um pacote mensal com conteúdo e gestão do perfil.'),
       ('Que tipo de vídeo vocês fazem para gastronomia?', 'Food porn, cortes, trends, anúncios, animação e vídeos com quem está na cozinha ou no balcão. Tem exemplo de cada um no <a href="/portfolio/">portfólio</a>.'),
       ('Quanto custa?', 'Depende do volume de vídeos, dos prazos e de ter ou não captação no local. Depois de uma primeira conversa você recebe uma proposta clara, antes de qualquer início.'),
       ('Por onde eu começo?', 'Pelo <a href="/diagnostico/">diagnóstico grátis</a>: você responde 6 perguntas e recebe 3 ajustes práticos para o seu Instagram.')])

# ---------- Diagnóstico ----------
pagina('/diagnostico/', 'Diagnóstico gratuito do seu Instagram · Agência Saruê',
       'Receba um diagnóstico gratuito do Instagram da sua pousada, restaurante ou passeio, com 3 ajustes para vender mais direto.',
       topo_pagina('Diagnóstico gratuito', 'O que está travando<br><em>o seu Instagram?</em>',
                   'Responda 6 perguntas. A gente olha o seu perfil e te manda pelo WhatsApp 3 ajustes práticos para atrair mais cliente. Sem custo e sem compromisso.') + '''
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
      <ol class="passos-diag">
        <li><b>1</b>Você responde as perguntas.</li><li><b>2</b>A gente analisa o seu perfil.</li><li><b>3</b>Você recebe 3 ajustes pelo WhatsApp.</li>
      </ol>
    </section>''')

# ---------- Contato ----------
pagina('/contato/', 'Contato · Agência Saruê', 'Fale com a Agência Saruê pelo WhatsApp ou Instagram. Atendemos pousadas, restaurantes e passeios no Brasil todo.',
       topo_pagina('Contato', 'Chega mais.', 'A gente responde rápido. O saruê é que é noturno.') + f'''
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
linhas = ''.join(f'<tr><td><b>{d}</b> <span>{w}</span></td><td><strong>{n}</strong><small>{t}</small></td><td>{dica}</td></tr>' for d, w, n, t, dica in datas)
pagina('/calendario/', 'Calendário 2027 para turismo e gastronomia · Agência Saruê',
       'Calendário gratuito de feriados e datas de 2027 para pousadas, restaurantes e passeios, com uma ideia de conteúdo para cada data.',
       topo_pagina('Material gratuito', 'Calendário 2027<br><em>do turismo e da gastronomia.</em>',
                   'Os feriados nacionais e as datas que mais vendem em 2027, com uma ideia de conteúdo para cada uma. Deixe seu contato e veja na hora.') + f'''
    <section class="formulario">
      <form data-lead="calendario" class="form">
        <label>Seu nome<input name="nome" required autocomplete="name"></label>
        <label>WhatsApp ou e-mail<input name="contato" required></label>
        <label>Tipo de negócio<select name="tipo" required><option value="">Escolha</option><option>Pousada ou hotel</option><option>Restaurante, bar ou café</option><option>Passeio ou receptivo</option><option>Outro</option></select></label>
        <button class="btn btn-mata" type="submit">Ver o calendário</button>
        <p class="aviso">Seus dados vão só para a Agência Saruê. Às vezes mandamos uma dica boa, nunca spam.</p>
      </form>
    </section>
    <section class="calendario" data-liberado hidden>
      <table><thead><tr><th>Data</th><th>O quê</th><th>Ideia de conteúdo</th></tr></thead><tbody>{linhas}</tbody></table>
      <p class="nota">Feriados estaduais e municipais variam: confira os da sua cidade. <button class="btn btn-mata" onclick="print()">Imprimir ou salvar em PDF</button></p>
    </section>''' + chamada())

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
home = troca(home, 'destaques', grade(DESTAQUES))
home = troca(home, 'depoimentos', '<ul class="grade-reels">' + ''.join(reel(i) for i in DEPOIMENTOS) + '</ul>')
home = re.sub(r'<strong>\+?\d+</strong> vídeos', f'<strong>{len(todos)}</strong> vídeos', home)
(RAIZ / 'index.html').write_text(home)

# ---------- Sitemap ----------
paginas = ['/', '/portfolio/', '/cases/arua/', '/turismo/', '/gastronomia/', '/diagnostico/', '/calendario/', '/contato/']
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
