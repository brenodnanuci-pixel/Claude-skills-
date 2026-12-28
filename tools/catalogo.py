"""Catálogo do portfólio: um item por vídeo. Fonte: pasta PORTFOLIO do PC do Breno.
Editar aqui e rodar tools/gerar.py para refazer as páginas."""
import re, unicodedata

def slug(nome):
    s = unicodedata.normalize('NFKD', nome.rsplit('.', 1)[0]).encode('ascii', 'ignore').decode().lower()
    return re.sub(r'[^a-z0-9]+', '-', s).strip('-')

# pasta -> (formato exibido, categorias)
PASTAS = {
    'Animação': ('Animação', {'motion'}), 'Anúncio': ('Anúncio', {'anuncio'}),
    'Cinematográfico': ('Cinematográfico', {'turismo'}), 'Corte de Podcast': ('Corte de podcast', {'gente'}),
    'Corte de Reality Show': ('Corte de reality', {'gente', 'gastro'}), 'Depoimento': ('Depoimento', {'depoimento'}),
    'Evento': ('Evento', set()), 'Food Porn': ('Food porn', {'gastro'}), 'Institucional': ('Institucional', set()),
    'Motion Graphics': ('Motion graphics', {'motion'}), 'Talking Head': ('Talking head', {'gente'}),
    'Teaser': ('Teaser', set()), 'Trend': ('Trend', set()), 'CPL, Upsell, Downsell': ('Página de venda', {'gente'}),
    'Vinheta': ('Vinheta', {'motion'}),
}
# palavra no nome -> (cliente, categorias extras). A primeira que bater vale.
CLIENTES = [
    ('cantinho', 'Um Cantinho Chamado', {'turismo'}), ('arua', 'Pousada Aruá', {'turismo'}), ('icaro', 'Pouso de Ícaro', {'turismo'}), ('sirena', 'Paraty Sirena Tours', {'turismo'}),
    ('jeep', 'Paraty Sirena Tours', {'turismo'}), ('orangym', 'Orangym', set()), ('salik', 'Flávio Salik', set()),
    ('fisio', 'Flávio Salik', set()), ('planteon', 'PlanteON', set()), ('nuvah', 'NUVAH', set()), ('stb', 'Shaking The Bar', {'gastro'}),
    ('cdb', 'Reality', set()), ('debora', 'Débora Breginski', {'gastro'}), ('foodiesclub', 'The Foodies Club', {'gastro'}),
    ('marina-marques', 'Marina Marques', set()), ('vitor-fernandes', 'Vitor Fernandes', set()), ('patricia', 'Patrícia Stenico', set()),
    ('movvigo', 'Movvigo', set()), ('alvigo', 'Alvigo', set()), ('vphealth', 'VP Health', set()), ('convicta', 'ConVICTA Belém', set()),
    ('vo-ze', 'Restaurante Vô Zé', {'gastro'}), ('vila-lorenzi', 'Vila Lorenzi', {'turismo'}), ('homecookie', 'HomeCookie', {'gastro'}),
    ('camelia', 'Camelia', {'gastro'}), ('ferrari', 'Ferrari Brindes', set()), ('atakarejo', 'Atakarejo', set()),
    ('agencia-action', 'Agência Action', set()), ('pastor-bruno', 'Pastor Bruno', set()), ('narregis', 'Narregis', set()),
    ('wilson', 'Wilson Hot Dog', {'gastro'}),
]
# Nomes de tema (sem cliente identificado)
TEMAS = [('pizzaria', 'Pizzaria', {'gastro'}), ('padaria', 'Padaria', {'gastro'}), ('restaurante', 'Restaurante', {'gastro'}),
         ('lanchonete', 'Lanchonete', {'gastro'}), ('drink', 'Drink', {'gastro'}), ('caipirinha', 'Caipirinha', {'gastro'}),
         ('happy-hour', 'Happy hour', {'gastro'}), ('chocolate', 'Chocolate quente', {'gastro'}), ('lea', 'Léa', {'gastro'}),
         ('4x4', 'Passeio 4x4', {'turismo'}), ('swiss', 'Turismo', {'turismo'}), ('turismo', 'Turismo', {'turismo'}),
         ('tour', 'Tour', {'turismo'}), ('ubatuba', 'Ubatuba', {'turismo'}), ('canoagem', 'Campeonato de canoagem', set()),
         ('academia', 'Academia', set()), ('advogada', 'Advogada', set()), ('caio', 'Caio', set()), ('riviera', 'Loteamento Riviera', set()),
         ('podcast', 'Podcast', set()), ('casamento', 'Casamento', set()), ('ibm', 'Podcast', set())]

# Títulos dos vídeos da pasta EDITADOS (Paraty), escritos à mão
EDITADOS = {
    'historia-junior-arua': ('Pousada Aruá', 'A história do Junior'),
    'pt-2-historia-junior-arua': ('Pousada Aruá', 'A história do Junior, parte 2'),
    'pt-2-historia-junior-arua-remake': ('Pousada Aruá', 'A história do Junior, parte 2 (nova versão)'),
    'reforma-arua': ('Pousada Aruá', 'A reforma'), 'inauguracao-da-arua': ('Pousada Aruá', 'Inauguração'),
    'julia-aquamarina-2-sem-legenda': ('Paraty', 'Aquamarina'), 'pouso-de-icaro-roteiro-4-dias': ('Pouso de Ícaro', 'Roteiro de 4 dias'),
    'depoimento-jeep-domenik-ingles': ('Paraty Sirena Tours', 'Depoimento do Domenik (inglês)'), 'lancha-mamangua': ('Paraty', 'Lancha no Mamanguá'),
    'passeio-de-escuna-versao-sirena': ('Paraty Sirena Tours', 'Passeio de escuna'), 'pico-do-pao-de-acucar': ('Paraty', 'Pico do Pão de Açúcar'),
    'bolo-de-chocolate': ('Pousada em Paraty', 'Bolo de chocolate'), 'quarto-3b': ('Pousada em Paraty', 'Quarto 3B'),
    'quarto-antes-x-depois': ('Pousada em Paraty', 'Quarto: antes e depois'), 'a-gente-em-paraty': ('Paraty', 'A gente em Paraty'),
    'celular-off': ('Paraty', 'Celular off'), 'vibe-de-praia': ('Paraty', 'Vibe de praia'), 'loja-de-balao': ('Paraty', 'Loja de balão'),
    'programacao-paraty': ('Paraty', 'Programação de Paraty'), 'cafe-icaro-com-duda': ('Pouso de Ícaro', 'Café com a Duda'),
    'quarto-grande-excursao': ('Pousada em Paraty', 'Quarto para excursão'), 'agua-cristalina': ('Paraty Sirena Tours', 'Água cristalina'),
    'gruta-secreta': ('Paraty Sirena Tours', 'Gruta secreta'), 'pico-pao-de-acucar': ('Paraty Sirena Tours', 'Pico do Pão de Açúcar'),
    'vendedor-fernando': ('Paraty Sirena Tours', 'O vendedor Fernando'), 'icaro-desempre-paraty': ('Pouso de Ícaro', 'Desempre em Paraty'),
    'workshop-de-coquetearia': ('Paraty', 'Workshop de coquetelaria'), 'casa-da-farinha': ('Paraty', 'Casa da Farinha'),
    'comparacao-de-praias': ('Paraty', 'Comparação de praias'), 'escuna-pet-friendly': ('Paraty', 'Escuna pet friendly'),
    'julia-fotografa-a-bordo': ('Paraty', 'Fotógrafa a bordo'), 'palmito-extincao': ('Paraty', 'Palmito em extinção'),
    'saco-mamangua-laura': ('Paraty', 'Saco do Mamanguá'), 'cfe-da-manha-icaro': ('Pouso de Ícaro', 'Café da manhã'),
    'quarto-10': ('Pousada em Paraty', 'Quarto 10'), 'video-voucher': ('Pousada em Paraty', 'Vídeo-voucher'),
    '6h-muito-cedo': ('Paraty', '6h, muito cedo'), 'a-vida-diz-calma': ('Paraty', 'A vida diz calma'),
    'a-vida-se-nao-gostarem-de-voce': ('Paraty', 'Se não gostarem de você'), 'lifestyle-paraty': ('Paraty', 'Lifestyle'),
    'compre-cerveja-e-ganhe-um-brinde': ('Paraty Sirena Tours', 'Compre cerveja, ganhe brinde'),
    'depoimento-isa-e-jonatan': ('Paraty Sirena Tours', 'Depoimento da Isa e do Jonatan'),
    'gruta-secreta-paraty': ('Paraty Sirena Tours', 'Gruta secreta, versão 2'),
}
# Resultados com fonte (Instagram, lido em 23/12/2026, ou informado pelo cliente)
RESULTADOS = {
    'historia-junior-arua': '640 mil views',
    'corte-de-realityshow-stb-caio': '47 mil views',
    'corte-de-realityshow-stb-thalita': '83 mil views',
    'serra-do-cipo-um-cantinho-chamado': '96 mil views',
    # Instagram, lido em 28/12/2026
    'compre-cerveja-e-ganhe-um-brinde': '3 mi views',
    'react-marina-marques-viral': '1,8 mi views',
    'pouso-de-icaro-roteiro-4-dias': '436 mil views',
    'icaro-desempre-paraty': '39 mil views',
}
DESTAQUES = ['historia-junior-arua', 'serra-do-cipo-um-cantinho-chamado', 'corte-de-realityshow-stb-thalita', 'compre-cerveja-e-ganhe-um-brinde', 'foodporn-pizzaria-marguerita', 'corte-de-realityshow-stb-caio',
             'cinematografico-ubatuba', 'animacao-restaurante-vo-ze', 'talking-head-sommeliere-debora-breginski-1', 'pouso-de-icaro-roteiro-4-dias',
             'depoimento-de-turismo-cicloturismo', 'foodporn-camelia', 'corte-de-podcast-thefoodiesclub-portugal',
             'icaro-desempre-paraty', 'vila-lorenzi-pular-na-terra', 'trend-turismo']
DEPOIMENTOS = ['depoimento-movvigo', 'depoimento-de-turismo-cicloturismo', 'depoimento-isa-e-jonatan', 'depoimento-de-turismo-jeep-tour']

# Pasta atual de cada vídeo no PORTFOLIO do Breno (reorganizado em 28/12/2026). Só entra no site o que está aqui.
# Fora: CPL (vídeos longos de YouTube), Estáticos, e as duplicatas Depoimento Sirena - Carlos (= Jeep Tour) e Helicóptero (= Trend Turismo 2).
CATEGORIA = {
    '6h-muito-cedo': 'Trend',
    'a-gente-em-paraty': 'Trend',
    'a-vida-diz-calma': 'Trend',
    'a-vida-se-nao-gostarem-de-voce': 'Trend',
    'agua-cristalina': 'Trend',
    'animacao-lanchonete': 'Animação',
    'animacao-restaurante-vo-ze': 'Animação',
    'anuncio-academia-feminina': 'Copy Magnética',
    'anuncio-academia-feminina-nostalgia': 'Copy Magnética',
    'anuncio-academia-orangym-1': 'Talking Head',
    'anuncio-academia-orangym-4': 'Talking Head',
    'anuncio-fisio-salik-2': 'Copy Magnética',
    'anuncio-loja-atakarejo': 'Talking Head',
    'anuncio-loteamento-riviera': 'Talking Head',
    'anuncio-nuvah-mercado-livre': 'Animação',
    'anuncio-padaria-natal': 'Gastronomia',
    'anuncio-pizzaria-delivery': 'Gastronomia',
    'anuncio-planteon-1': 'Talking Head',
    'anuncio-planteon-2': 'Talking Head',
    'anuncio-restaurante-parmegiana': 'Gastronomia',
    'anuncio-turismo-1-4x4': 'Talking Head',
    'anuncio-turismo-2-swiss': 'Copy Magnética',
    'anuncio-turismo-3-4x4': 'Depoimento',
    'anuncio-turismo-4-swiss': 'Copy Magnética',
    'bolo-de-chocolate': 'Gastronomia',
    'cafe-icaro-com-duda': 'Copy Magnética',
    'casa-da-farinha': 'Talking Head',
    'celular-off': 'Trend',
    'cfe-da-manha-icaro': 'Copy Magnética',
    'cinematografico-homecookie': 'Cinematográfico',
    'cinematografico-ubatuba': 'Cinematográfico',
    'comparacao-de-praias': 'Trend',
    'compre-cerveja-e-ganhe-um-brinde': 'Trend',
    'corte-de-podcast-academia-orangym': 'Podcasts e Cortes',
    'corte-de-podcast-ibm': 'Podcasts e Cortes',
    'corte-de-podcast-thefoodiesclub-portugal': 'Podcasts e Cortes',
    'corte-de-podcast-thefoodiesclub-portugal-2': 'Podcasts e Cortes',
    'corte-de-realityshow-cdb': 'Podcasts e Cortes',
    'corte-de-realityshow-stb-caio': 'Podcasts e Cortes',
    'corte-de-realityshow-stb-thalita': 'Podcasts e Cortes',
    'serra-do-cipo-um-cantinho-chamado': 'Cinematográfico',
    'corte-de-realityshow-stb-thiago': 'Podcasts e Cortes',
    'depoimento-de-curso-fisio': 'Depoimento',
    'depoimento-de-turismo-4x4': 'Depoimento',
    'depoimento-de-turismo-cicloturismo': 'Depoimento',
    'depoimento-de-turismo-jeep-tour': 'Depoimento',
    'depoimento-isa-e-jonatan': 'Depoimento',
    'depoimento-jeep-domenik-ingles': 'Depoimento',
    'depoimento-movvigo': 'Depoimento',
    'escuna-pet-friendly': 'Copy Magnética',
    'evento-campeonato-de-canoagem': 'Evento',
    'evento-corrida-de-rua-orangym': 'Evento',
    'foodporn-camelia': 'Gastronomia',
    'foodporn-camelia-panquecas': 'Gastronomia',
    'foodporn-chocolate-quente': 'Gastronomia',
    'foodporn-drink': 'Gastronomia',
    'foodporn-lea': 'Gastronomia',
    'foodporn-padaria-natal': 'Gastronomia',
    'foodporn-pizzaria-marguerita': 'Gastronomia',
    'foodporn-pizzaria-queijo': 'Gastronomia',
    'foodporn-wilson-hotdog': 'Gastronomia',
    'gruta-secreta': 'Trend',
    'gruta-secreta-paraty': 'Trend',
    'historia-junior-arua': 'Copy Magnética',
    'icaro-desempre-paraty': 'Copy Magnética',
    'inauguracao-da-arua': 'Evento',
    'institucional-vphealth': 'Cinematográfico',
    'julia-aquamarina-2-sem-legenda': 'Copy Magnética',
    'julia-fotografa-a-bordo': 'Trend',
    'lancha-mamangua': 'Trend',
    'lifestyle-paraty': 'Cinematográfico',
    'loja-de-balao': 'Copy Magnética',
    'motion-graphics-convicta-belem': 'Animação',
    'palmito-extincao': 'Talking Head',
    'passeio-de-escuna-versao-sirena': 'Copy Magnética',
    'pico-do-pao-de-acucar': 'Trend',
    'pico-pao-de-acucar': 'Trend',
    'pouso-de-icaro-roteiro-4-dias': 'Copy Magnética',
    'programacao-paraty': 'Evento',
    'pt-2-historia-junior-arua': 'Copy Magnética',
    'quarto-antes-x-depois': 'Cinematográfico',
    'react-marina-marques-viral': 'Trend',
    'reforma-arua': 'Copy Magnética',
    'saco-mamangua-laura': 'Copy Magnética',
    'talking-head-advogada': 'Talking Head',
    'talking-head-advogada-narregis': 'Talking Head',
    'talking-head-agencia-action-1': 'Talking Head',
    'talking-head-caio-consertada': 'Talking Head',
    'talking-head-marina-marques': 'Talking Head',
    'talking-head-marina-marques-2': 'Talking Head',
    'talking-head-pastor-bruno': 'Talking Head',
    'talking-head-pastor-bruno-2': 'Talking Head',
    'talking-head-pastor-bruno3': 'Talking Head',
    'talking-head-sommeliere-debora-breginski-1': 'Talking Head',
    'talking-head-sommeliere-debora-breginski-2': 'Talking Head',
    'talking-head-sommeliere-debora-breginski-3': 'Talking Head',
    'talking-head-vitor-fernandes': 'Talking Head',
    'talking-head-vitor-fernandes-2': 'Talking Head',
    'teaser-caipirinha': 'Cinematográfico',
    'teaser-flavio-salik': 'Copy Magnética',
    'teaser-happy-hour-bar': 'Gastronomia',
    'teaser-nuvah-tela': 'Animação',
    'tour-beach-samui': 'Cinematográfico',
    'tour-esmeril': 'Cinematográfico',
    'tour-sala': 'Cinematográfico',
    'trend-academia': 'Trend',
    'trend-casamento-pintura': 'Trend',
    'trend-desafio-dos-sabores-pizzaria': 'Gastronomia',
    'trend-nuvah-gel-escorrendo': 'Trend',
    'trend-restaurante': 'Gastronomia',
    'trend-turismo': 'Trend',
    'trend-turismo-2': 'Trend',
    'vibe-de-praia': 'Trend',
    'vila-lorenzi-pular-na-terra': 'Animação',
    'vinheta-de-podcast': 'Podcasts e Cortes',
    'workshop-de-coquetearia': 'Evento',
}
FILTROS = ['Gastronomia', 'Copy Magnética', 'Cinematográfico', 'Trend', 'Talking Head', 'Depoimento', 'Evento', 'Animação', 'Podcasts e Cortes']

def item(caminho):
    partes = caminho.split('/')
    nome = partes[-1]; s = slug(nome)
    editado = partes[0] == 'EDITADOS'
    if editado:
        pasta = partes[-2]
        formato = {'Depoimentos': 'Depoimento', 'Eventos': 'Evento', 'Passeios': 'Passeio', 'Pousada': 'Hospedagem', 'POUSADA': 'Hospedagem',
                   'Vibes Paraty': 'Lifestyle', 'PARATY': 'Destino', 'SIRENA': 'Passeio'}.get(pasta, 'História')
        cats = {'turismo'} | ({'depoimento'} if 'epoimento' in nome.lower() else set())
    else:
        formato, cats = PASTAS[partes[0]]; cats = set(cats)
    cliente = None
    for k, c, extra in CLIENTES:
        if k in s: cliente = c; cats |= extra; break
    if editado and not cliente:
        cliente = 'Paraty Sirena Tours' if partes[-2] in ('SIRENA',) or 'sirena' in s else 'Paraty'
    titulo = None
    if s in EDITADOS: cliente, titulo = EDITADOS[s]
    if not titulo:
        if editado:
            titulo = re.sub(r'\s+', ' ', nome.rsplit('.', 1)[0]).strip().capitalize()
        else:
            tema = next(((t, e) for k, t, e in TEMAS if k in s), None)
            if not cliente and tema: cliente = tema[0]; cats |= tema[1]
            titulo = cliente or formato
    pasta = CATEGORIA.get(s)
    if pasta:  # a pasta do Breno manda no formato e na categoria; turismo e gastronomia seguem como recortes
        formato = pasta
        cats = {slug(pasta)} | (cats & {'turismo'}) | ({'gastronomia'} if 'gastro' in cats else set())
    return {'id': s, 'cliente': cliente or titulo, 'titulo': titulo, 'formato': formato, 'cats': sorted(cats),
            'resultado': RESULTADOS.get(s, '')}

if __name__ == '__main__':
    # python3 tools/catalogo.py lista.txt site/assets/portfolio  -> grava catalogo.json só com os vídeos que existem
    import json, sys, pathlib
    pasta = pathlib.Path(sys.argv[2])
    itens = [item(l.rsplit('|', 1)[0]) for l in open(sys.argv[1]) if l.strip()]
    itens = [i for i in itens if i['id'] in CATEGORIA and (pasta / f"{i['id']}.mp4").exists()]
    assert len(itens) == len(CATEGORIA), set(CATEGORIA) - {i['id'] for i in itens}
    (pasta / 'catalogo.json').write_text(json.dumps(itens, ensure_ascii=False, indent=0))
    print(len(itens), 'vídeos no catálogo')
