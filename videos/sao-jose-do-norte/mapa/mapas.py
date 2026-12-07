# Mapas ilustrados SÃO JOSÉ DO NORTE na paleta "Um Cantinho Chamado" (mesmo estilo do Serra do Cipó). SVG -> PNG 1080x1920.
# Dados: IBGE (malhas municipais RS, UFs), Natural Earth (países). Área do projeto: esquemática (30 km x 1,6 km, Brasil de Fato 2024).
import json, math, pathlib, subprocess, sys
D = pathlib.Path(__file__).parent; G = D / 'geo'; R = D.parent
sys.path.insert(0, str(R / 'design')); import frames as FR
FONTS = """@font-face{font-family:F;src:url('../design/fonts/Fredoka-600.woff2');font-weight:600}
@font-face{font-family:F;src:url('../design/fonts/Fredoka-700.woff2');font-weight:700}
@font-face{font-family:F;src:url('../design/fonts/Fredoka-500.woff2');font-weight:400 500}
@font-face{font-family:H;src:url('../design/fonts/Caveat.woff2')}
text{font-family:F;font-weight:600}"""
JOBS = []
def render(name, body, bg=None):
    bg = bg or CREME
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="1080" height="1920" viewBox="0 0 1080 1920">
<defs><filter id="grao"><feTurbulence type="fractalNoise" baseFrequency=".9" numOctaves="2" seed="4"/><feColorMatrix values="0 0 0 0 .08 0 0 0 0 .25 0 0 0 0 .13 0 0 0 .07 0"/><feComposite in2="SourceGraphic" operator="in"/></filter>
<filter id="sombra"><feDropShadow dx="0" dy="6" stdDeviation="6" flood-color="#143F21" flood-opacity=".25"/></filter></defs>
<rect width="1080" height="1920" fill="{bg}"/>{body}<rect width="1080" height="1920" filter="url(#grao)"/></svg>'''
    (D / f'{name}.svg').write_text(svg, encoding='utf8')
    html = D / f'{name}.html'
    html.write_text(f'<html><head><meta charset=utf8><style>{FONTS}*{{margin:0}}body{{width:1080px;height:1920px;overflow:hidden}}</style></head><body>{svg}</body></html>', encoding='utf8')
    JOBS.append((html, D / f'{name}.png')); print('ok', name)

CREME, VERDE, TERRA, MOST, AGUA = '#FCEDD8', '#143F21', '#C04C1B', '#F29E17', '#4E8FA3'
PAPEL2 = '#F2DFC2'



def dms(d, m, s): return -(d + m / 60 + s / 3600)
MINA = (dms(43, 51, 37.41), dms(18, 50, 50.35))      # lon, lat (Parecer, Sirgas 2000)
CAPT = (dms(43, 51, 49.03), dms(18, 50, 33.76))
CASA = (dms(43, 51, 47.06), dms(18, 50, 35.03))

class P:  # projeção equiretangular centrada
    def __init__(s, lon0, lat0, px_por_grau, cx=540, cy=960):
        s.lon0, s.lat0, s.k, s.cx, s.cy = lon0, lat0, px_por_grau, cx, cy; s.c = math.cos(math.radians(lat0))
    def __call__(s, lon, lat): return s.cx + (lon - s.lon0) * s.k * s.c, s.cy - (lat - s.lat0) * s.k
    def m(s, metros): return metros / 111320 * s.k

def rings(geo):
    t, c = geo['type'], geo['coordinates']
    if t == 'Polygon': return c
    if t == 'MultiPolygon': return [r for p in c for r in p]
    if t == 'LineString': return [c]
    if t == 'MultiLineString': return c
    return []

def path(p, geo, close=True):
    return ''.join('M' + 'L'.join(f'{x:.1f},{y:.1f}' for x, y in (p(*pt[:2]) for pt in r)) + ('Z' if close else '') for r in rings(geo))

def feats(f): return json.load(open(G / f, encoding='utf8'))['features']

def centro(f):
    pts = [pt for ft in feats(f) for r in rings(ft['geometry']) for pt in r]
    return sum(x for x, _ in pts) / len(pts), sum(y for _, y in pts) / len(pts)

def label(x, y, txt, size=34, cor=VERDE, anchor='start', peso=600, halo=True):
    h = f'<text x="{x}" y="{y}" font-size="{size}" text-anchor="{anchor}" font-weight="{peso}" fill="none" stroke="{CREME}" stroke-width="10" stroke-linejoin="round">{txt}</text>' if halo else ''
    return h + f'<text x="{x}" y="{y}" font-size="{size}" text-anchor="{anchor}" font-weight="{peso}" fill="{cor}">{txt}</text>'

def pin(x, y, cor=TERRA, s=1.0):
    return (f'<g transform="translate({x:.1f},{y:.1f}) scale({s})" filter="url(#sombra)">'
            f'<circle r="46" fill="{cor}" opacity=".18"/><circle r="28" fill="{cor}" opacity=".3"/>'
            f'<path d="M0,0 C-22,-30 -30,-44 -30,-60 A30,30 0 1 1 30,-60 C30,-44 22,-30 0,0Z" fill="{cor}"/>'
            f'<circle cy="-60" r="11" fill="{CREME}"/></g>')

def dot(x, y, cor=VERDE, r=9): return f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="{cor}" stroke="{CREME}" stroke-width="4"/>'

def rios(p, f, destaque):
    out = []
    for ft in feats(f):
        n = ft['properties'].get('nome') or ''
        w, op = destaque.get(n, (2.2, .35))
        out.append(f'<path d="{path(p, ft["geometry"], False)}" fill="none" stroke="{AGUA}" stroke-width="{w}" stroke-opacity="{op}" stroke-linecap="round" stroke-linejoin="round"/>')
    return ''.join(out)

def compasso(x=200, y=1420):
    return (f'<g transform="translate({x},{y})"><circle r="44" fill="none" stroke="{VERDE}" stroke-opacity=".5" stroke-width="3"/>'
            f'<path d="M0,-38 L11,0 L0,38 L-11,0Z" fill="{VERDE}" opacity=".7"/><path d="M0,-38 L11,0 L-11,0Z" fill="{TERRA}"/>'
            f'<text y="-56" text-anchor="middle" font-size="28" fill="{VERDE}">N</text></g>')

def escala(p, x, y, metros, txt):
    w = p.m(metros)
    return (f'<g transform="translate({x},{y})"><path d="M0,0 h{w:.1f}" stroke="{VERDE}" stroke-width="6" stroke-linecap="round"/>'
            f'<path d="M0,-10 v20 M{w:.1f},-10 v20" stroke="{VERDE}" stroke-width="4"/>{label(w/2, -20, txt, 26, anchor="middle")}</g>')

def fonte(txt): return ''  # créditos vão na legenda do post (rodapé é área do Instagram)
def _fonte_old(txt): return f'<text x="1040" y="1880" font-size="20" text-anchor="end" font-weight="400" fill="{VERDE}" opacity=".6">{txt}</text>'
def fonte_clara(txt): return fonte(txt).replace(VERDE, CREME)


AGUA_CLARA = '#BCD9DF'
SJN = (-52.040, -32.015)      # sede de São José do Norte (aprox.)
RG = (-52.099, -32.035)       # sede de Rio Grande (aprox.)
def mun(nome):
    return [ft for ft in feats('geojs-43-mun.json') if ft['properties']['name'] == nome]

# ---------- 1. Brasil -> RS ----------
def brasil():
    p = P(-51, -16, 26, cy=820)
    body = []
    for ft in feats('brazil-states.geojson'):
        rs = ft['properties'].get('sigla') == 'RS'
        body.append(f'<path d="{path(p, ft["geometry"])}" fill="{VERDE if rs else PAPEL2}" stroke="{CREME if rs else "#d9c19c"}" stroke-width="{3 if rs else 2}"/>')
    x, y = p(*SJN)
    body += [pin(x, y, MOST, 1.1), label(x + 50, y + 20, 'São José do Norte', 44, VERDE, 'start'),
             label(540, 330, 'RIO GRANDE DO SUL', 72, VERDE, 'middle', 700), compasso(200, 1420)]
    render('mapa_1_brasil_rs', ''.join(body))

# ---------- 2. Litoral sul: lagoa x mar ----------
def regiao():
    p = P(-51.70, -31.85, 640, cy=820)
    body = [f'<rect width="1080" height="1920" fill="{AGUA_CLARA}"/>']
    for ft in feats('ne_50m_admin_0_countries.geojson'):
        if ft['properties']['NAME'] == 'Uruguay':
            body.append(f'<path d="{path(p, ft["geometry"])}" fill="{PAPEL2}" stroke="#d9c19c" stroke-width="2"/>')
    for ft in feats('geojs-43-mun.json'):
        n = ft['properties']['name']; foco = n == 'São José do Norte'
        body.append(f'<path d="{path(p, ft["geometry"])}" fill="{MOST if foco else CREME}" fill-opacity="{.55 if foco else 1}" stroke="{VERDE}" stroke-opacity="{.6 if foco else .22}" stroke-width="{3 if foco else 2}" stroke-dasharray="{"" if foco else "10 8"}"/>')
    x, y = p(*SJN); xr, yr = p(*RG)
    body += [dot(xr, yr), label(xr - 20, yr + 46, 'Rio Grande', 34, VERDE, 'end'),
             pin(x, y, TERRA, 1.1), label(x + 30, y + 60, 'São José do Norte', 40, TERRA, 'start', 700),
             label(*p(-51.55, -31.20), 'LAGOA', 46, AGUA, 'middle', 700), label(p(-51.55, -31.20)[0], p(-51.55, -31.20)[1] + 52, 'DOS PATOS', 46, AGUA, 'middle', 700),
             label(*p(-51.05, -32.25), 'OCEANO', 46, AGUA, 'middle', 700), label(p(-51.05, -32.25)[0], p(-51.05, -32.25)[1] + 52, 'ATLÂNTICO', 46, AGUA, 'middle', 700),
             compasso(200, 1420), escala(p, 700, 1440, 20000, '20 km')]
    render('mapa_2_regiao', ''.join(body))

# ---------- 3. A faixa do projeto ----------
def faixa():
    p = P(-51.62, -31.80, 1250, cy=900)
    body = [f'<rect width="1080" height="1920" fill="{AGUA_CLARA}"/>']
    for ft in feats('geojs-43-mun.json'):
        n = ft['properties']['name']; foco = n == 'São José do Norte'
        body.append(f'<path d="{path(p, ft["geometry"])}" fill="{PAPEL2 if foco else CREME}" stroke="{VERDE}" stroke-opacity="{.5 if foco else .2}" stroke-width="3" stroke-dasharray="{"" if foco else "10 8"}"/>')
    # faixa esquemática: 30 km x 1,6 km, ao longo da península (eixo SO -> NE), no meio da restinga
    a, b = p(-51.835, -31.895), p(-51.555, -31.695)
    ang = math.degrees(math.atan2(b[1] - a[1], b[0] - a[0])); cx, cy = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
    L_, H_ = p.m(30000), max(p.m(1600), 14)
    body += [f'<g transform="translate({cx:.1f},{cy:.1f}) rotate({ang:.1f})"><rect x="{-L_/2:.1f}" y="{-H_/2:.1f}" width="{L_:.1f}" height="{H_:.1f}" rx="{H_/2:.1f}" fill="{TERRA}" fill-opacity=".85" stroke="{CREME}" stroke-width="3"/></g>']
    x, y = p(*SJN)
    body += [dot(x, y), label(x + 18, y + 40, 'São José do Norte', 32, VERDE, 'start'),
             label(*p(-51.95, -31.55), 'LAGOA DOS PATOS', 40, AGUA, 'middle', 700),
             label(*p(-51.35, -32.05), 'OCEANO', 40, AGUA, 'middle', 700),
             label(cx + 40, cy - 70, 'Projeto Retiro', 44, TERRA, 'start', 700),
             label(cx + 40, cy - 28, '(área aproximada)', 28, VERDE, 'start', 500),
             compasso(200, 1420), escala(p, 700, 1440, 10000, '10 km')]
    render('mapa_3_faixa', ''.join(body))

if __name__ == '__main__':
    brasil(); regiao(); faixa()
    FR.render_many(JOBS)
