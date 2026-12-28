"""Confere o SEO básico de todas as páginas de site/ antes de publicar. Sai com erro se algo quebrou.
Uso: python3 tools/seo_check.py"""
import json, pathlib, re, sys
from html.parser import HTMLParser

RAIZ = pathlib.Path(__file__).resolve().parent.parent / 'site'
URL = 'https://agenciasarue.com.br'

class Pagina(HTMLParser):
    def __init__(self, texto):
        super().__init__()
        self.titulo = self.desc = self.canonica = ''
        self.h1 = 0; self.links = []; self.sem_alt = []; self.ld = []; self.ids = set(); self.noindex = False; self._em = None
        self.feed(texto)
    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if a.get('id'): self.ids.add(a['id'])
        if tag == 'h1': self.h1 += 1
        if tag == 'meta' and a.get('name') == 'description': self.desc = a.get('content', '')
        if tag == 'meta' and a.get('name') == 'robots': self.noindex = 'noindex' in a.get('content', '')
        if tag == 'link' and a.get('rel') == 'canonical': self.canonica = a.get('href', '')
        if tag == 'img' and 'alt' not in a: self.sem_alt.append(a.get('src'))
        self.links += [a[k] for k in ('href', 'src', 'data-video', 'data-loop') if a.get(k)]
        self._em = 'titulo' if tag == 'title' else 'ld' if a.get('type') == 'application/ld+json' else None
    def handle_data(self, d):
        if self._em == 'titulo': self.titulo += d
        if self._em == 'ld': self.ld.append(d)
    def handle_endtag(self, tag): self._em = None

def existe(caminho):
    p = RAIZ / caminho.strip('/')
    return caminho == '/' or p.is_file() or (p / 'index.html').is_file()

def confere():
    erros, avisos, vistos = [], [], {}
    mapa = set(re.findall(r'<loc>(.*?)</loc>', (RAIZ / 'sitemap.xml').read_text()))
    for arq in sorted(RAIZ.rglob('*.html')):
        rel = '/' + str(arq.relative_to(RAIZ)).removesuffix('index.html')
        p = Pagina(arq.read_text())
        erro = lambda m: erros.append(f'{rel}: {m}')
        if p.h1 != 1: erro(f'{p.h1} H1 (deve ter 1)')
        if p.sem_alt: erro(f'imagem sem atributo alt: {p.sem_alt[:3]}')
        for bloco in p.ld:
            try: json.loads(bloco)
            except ValueError as x: erro(f'dados estruturados inválidos: {x}')
        for l in p.links:
            l = l.removeprefix(URL)
            if l.startswith('#') and l[1:] and l[1:] not in p.ids: erro(f'âncora quebrada: {l}')
            if l.startswith('/') and not l.startswith('//') and not existe(re.split('[?#]', l)[0]): erro(f'link quebrado: {l}')
        if p.noindex: continue
        if p.canonica != URL + rel: erro(f'canônica errada: {p.canonica}')
        if URL + rel not in mapa: erro('fora do sitemap')
        if not p.titulo or not p.desc: erro('sem título ou descrição')
        if len(p.titulo) > 65: avisos.append(f'{rel}: título com {len(p.titulo)} letras (até 65)')
        if not 70 <= len(p.desc) <= 160: avisos.append(f'{rel}: descrição com {len(p.desc)} letras (70 a 160)')
        for campo in (p.titulo, p.desc):
            if campo in vistos: erro(f'título ou descrição igual a {vistos[campo]}')
            vistos[campo] = rel
    erros += [f'sitemap: página não existe: {u}' for u in mapa if not existe(u.removeprefix(URL))]
    return erros, avisos

if __name__ == '__main__':
    erros, avisos = confere()
    print(*[f'ERRO  {x}' for x in erros], *[f'aviso {x}' for x in avisos], f'{len(erros)} erros, {len(avisos)} avisos', sep='\n')
    sys.exit(bool(erros))
