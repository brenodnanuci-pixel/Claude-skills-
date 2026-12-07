# Elementos gráficos do Reel São José do Norte (cards, chips, carimbos, títulos) -> PNG 1080x1920 transparente, já na posição final.
# Mesmo CSS e helpers do Serra do Cipó (design/frames.py). Área segura do Reels: x 140–940, y 250–1500.
import pathlib, hashlib, importlib.util, sys
H = pathlib.Path(__file__).parent; R = H.parent; D = R / 'design'; OUT = H / 'el'; OUT.mkdir(exist_ok=True)
spec = importlib.util.spec_from_file_location('frames', D / 'frames.py'); FR = importlib.util.module_from_spec(spec); spec.loader.exec_module(FR)
CSS, bloco, card_num, carimbo = FR.CSS, FR.bloco, FR.card_num, FR.carimbo
M = (R / 'midia').as_uri() + '/'

def ctr(top, html, extra=''): return bloco(top, f'<div style="text-align:center;{extra}">{html}</div>')
def t(txt, size, cor='var(--verde)', extra=''): return f'<div class="t" style="font-size:{size}px;color:{cor};{extra}">{txt}</div>'
SOMBRA = 'text-shadow:0 4px 18px #143F21cc,0 1px 3px #143F21'
def chip(txt, bg='var(--creme)', cor='var(--verde)', size=36, extra=''): return f'<span class="chip" style="background:{bg};color:{cor};font-size:{size}px;{extra}">{txt}</span>'
def linha(top, chips, show, gap=14, wrap=False):  # mesma linha de chips; só um visível (posição idêntica à do conjunto)
    cs = ''.join(c if i == show or show == 'all' else c.replace('class="chip"', 'class="chip" data-x', 1).replace('style="', 'style="visibility:hidden;', 1) for i, c in enumerate(chips))
    return bloco(top, f'<div style="display:flex;{"flex-wrap:wrap;" if wrap else ""}gap:{gap}px;justify-content:center">{cs}</div>')
def card(top, inner, bg='var(--creme)', extra=''): return bloco(top, f'<div class="card" style="position:static;text-align:center;background:{bg};{extra}">{inner}</div>')
def cred(txt): return f'<div style="position:absolute;left:140px;width:800px;top:250px;text-align:center"><span class="chip" style="font-size:22px;padding:7px 18px;background:#FCEDD8e6;box-shadow:none">Imagens: {txt}</span></div>'

def arco_fig(x, y, img, n, b, w=340, h=420):
    return (f'<div class="arco" style="left:{x}px;top:{y}px;width:{w}px;height:{h}px;border-width:16px;border-color:{b};background-image:url({M}{img})"></div>'
            f'<span class="chip" style="position:absolute;left:{x}px;width:{w}px;text-align:center;top:{y + h + 10}px;background:var(--verde);color:var(--creme);font-size:28px;padding:10px 20px">{n}</span>')


def faixa(top, txt, size=88, rot=-2, bg='var(--terra)', cor='var(--creme)'):
    return ctr(top, t(txt, size, cor, f'display:inline-block;background:{bg};padding:16px 34px;border-radius:22px;transform:rotate({rot}deg);box-shadow:0 14px 40px #143F2166'))
def citacao(top, sobre, txt, bg='var(--most)', size=58):
    return card(top, f'<div class="t" style="font-size:32px;opacity:.75">{sobre}</div>'
                     f'<div style="font-family:F;font-weight:700;font-size:{size}px;line-height:1.1;margin-top:14px">{txt}</div>', bg)

B1 = [chip('Lagoa dos Patos', 'var(--agua)', 'var(--creme)', 32), chip('mar', 'var(--agua)', 'var(--creme)', 32),
      chip('cebola', 'var(--verde)', 'var(--creme)', 32), chip('água de poço', 'var(--most)', size=32)]
VN = [chip('~200 anos', 'var(--most)', size=38), chip('29 famílias', 'var(--creme)', size=38)]
DOC_TXT = ('O Ministério Público Federal aponta que os <span class="hl1">pescadores artesanais ficaram de fora</span> do estudo de impacto '
           'e pede a <span class="hl2">suspensão e a nulidade do EIA-RIMA e da licença prévia</span> do Projeto Retiro.')
def doc(layer):
    vis = {'base': '', 'hl1': '.doc{color:transparent;background:transparent!important;box-shadow:none!important}.doc .cab{visibility:hidden}.hl1{color:var(--verde);background:var(--most)}',
           'hl2': '.doc{color:transparent;background:transparent!important;box-shadow:none!important}.doc .cab{visibility:hidden}.hl2{color:var(--verde);background:var(--most)}'}[layer]
    return (f'<style>.hl1,.hl2{{padding:0 6px}}{vis}</style>'
            + bloco(330, '<div class="doc" style="background:#fffaf0;padding:54px 50px;transform:rotate(-2deg);box-shadow:0 20px 50px #0008">'
                         '<div class="cab" style="font-family:MO;font-size:21px;opacity:.6;border-bottom:2px solid #143F2140;padding-bottom:14px">MPF · AÇÃO CIVIL PÚBLICA · RIO GRANDE (RS) · 2018</div>'
                         f'<div style="font-family:MO;font-size:34px;line-height:1.6;margin-top:26px">{DOC_TXT}</div></div>'))
POLL = [chip('⛏ o titânio', 'var(--terra)', 'var(--creme)', 42, 'flex:1'), chip('💧 a água', 'var(--agua)', 'var(--creme)', 42, 'flex:1')]
def poll(show):
    cs = ''.join(c if show == 'all' or i == show else c.replace('style="', 'style="visibility:hidden;', 1) for i, c in enumerate(POLL))
    fundo = '' if show == 'base' else 'background:transparent;box-shadow:none'
    tit = t('o que vale mais?', 44) if show == 'base' else t('o que vale mais?', 44, 'transparent')
    if show == 'base': cs = ''.join(c.replace('style="', 'style="visibility:hidden;', 1) for c in POLL)
    return bloco(1140, f'<div class="card" style="position:static;text-align:center;margin:0 50px;{fundo}">{tit}<div style="display:flex;gap:18px;margin-top:22px">{cs}</div></div>')
def marco(i, ano, txt, cor, rot, size=64):  # linha do tempo: 4 cards empilhados
    return bloco(420 + i * 250, f'<div class="card" style="position:static;display:flex;align-items:center;gap:28px;padding:24px 34px;transform:rotate({rot}deg)">'
                 f'<div class="t" style="flex:none;width:210px;font-size:{size}px;color:{cor};text-align:center">{ano}</div>'
                 f'<div style="font-family:F;font-weight:600;font-size:40px;line-height:1.1">{txt}</div></div>')
def selo(i, txt, cor, rot):  # carimbo pequeno ao lado do marco
    return bloco(420 + i * 250 + 60, f'<div style="text-align:right;padding-right:10px"><div class="t" style="display:inline-block;transform:rotate({rot}deg);border:8px solid {cor};border-radius:16px;padding:4px 18px;color:{cor};font-size:46px;background:#FCEDD8ee">{txt}</div></div>')

EL = {
    'marca': '<div class="marca"></div>',
    # 1. gancho
    'b1_tit_a': ctr(1095, t('Um cantinho chamado', 58)),
    'b1_tit_b': ctr(1165, t('São José do Norte', 76, 'var(--terra)')),
    **{f'b1_chip{i}': linha(1300, B1, i, wrap=True) for i in range(4)},
    # 2. virada
    'b2_txt': ctr(1000, t('só que essa areia<br>tem titânio', 62, 'var(--creme)', SOMBRA)),
    'b2_card': faixa(1170, 'liberaram uma<br>mina na areia', 92),
    # 3. mapa
    'b3_rs': ctr(1180, chip('extremo sul do Brasil', 'var(--verde)', 'var(--creme)', 36)),
    'b3_frente': ctr(1330, chip('em frente a Rio Grande', 'var(--creme)', 'var(--verde)', 34)),
    'b3_card': card(1130, '<div style="font-family:B;font-size:24px;opacity:.7;letter-spacing:2px">PROJETO RETIRO · TITÂNIO E ZIRCÔNIO</div>'
                          '<div class="t" style="font-size:80px;margin-top:12px"><span style="color:var(--terra)">≈30 km</span> x 1,6 km</div>'),
    'b3_mao': ctr(1350, '<div class="mao" style="font-size:56px;text-shadow:0 0 8px #FCEDD8,0 0 16px #FCEDD8">...no meio da restinga</div>'),
    # 4. números
    'b4_tit': ctr(275, t('o que eles querem', 56, 'var(--most)')),
    **{f'b4_c{i}': card_num(i, *a) for i, a in enumerate([('🌲', '1.800 ha', 'no Retiro Central, quase tudo pinus', 'var(--verde)', -1.5),
                                                          ('⛏', '23,7 mi t', 'de minério por ano', 'var(--terra)', 1),
                                                          ('⏳', '11 anos', 'de lavra (até 35 com expansão)', 'var(--most)', -1),
                                                          ('💰', 'R$ 1,7 bi', 'de investimento', 'var(--terra)', 1.5)])},
    # 5. pessoas
    'b5_tit': ctr(300, t('quilombo vila nova', 70, 'var(--creme)', 'display:inline-block;background:var(--verde);padding:14px 30px;border-radius:20px')),
    **{f'b5_vn{i}': linha(430, VN, i) for i in range(2)},
    'b5_q1': citacao(1000, 'Vanuza Machado, quilombola', '“Nós, quilombolas, queremos ficar aqui. Queremos o nosso lugar. Aqui estão as nossas raízes.”', size=54),
    'b5_q2': citacao(1060, 'Elisete Amorim', '“Mineração para quem?<br>Para nós não é.”', 'var(--creme)', 66),
    # 6. água
    'b6_faixa': faixa(300, 'a cidade bebe<br>água de poço', 84, -2, 'var(--agua)'),
    'b6_lencol': ctr(1180, chip('lençol freático raso, quase na superfície', 'var(--creme)', 'var(--verde)', 32)),
    'b6_pref': citacao(1040, 'o prefeito de São José do Norte', '“Meu maior medo é a contaminação da água.”', 'var(--creme)', 64),
    # 7. licença
    'b7_perg': ctr(700, t('quem ficou de fora<br>do estudo de impacto?', 70, 'var(--creme)', SOMBRA)),
    'b7_pesc': faixa(960, 'os pescadores<br>artesanais', 90, 2, 'var(--most)', 'var(--verde)'),
    'b7_doc': doc('base'), 'b7_hl1': doc('hl1'), 'b7_hl2': doc('hl2'),
    'b7_mao': ctr(1060, '<div class="mao" style="color:var(--most);font-size:70px">e o Ibama...</div>'),
    'b7_lib': ctr(1170, '<div style="display:inline-block;transform:rotate(-8deg);border:12px solid var(--most);border-radius:24px;padding:6px 40px;color:var(--most)" class="t">'
                        '<div style="font-size:40px">licença de instalação</div><span style="font-size:130px">liberou</span><div style="font-size:44px">20/05/2025</div></div>'),
    # 8. em jogo
    'b8_tit': ctr(268, t('o que está <span style="color:var(--terra)">em jogo</span>', 66)),
    # (arcos b8_a1..a4 são gerados quando a mídia chegar: ver ARCOS)
    # 9. histórico
    'b9_tit': ctr(285, t('não é a primeira vez', 62, 'var(--creme)')),
    'b9_m0': marco(0, 'anos 90', 'Projeto Bojuru: engavetado depois de pressão', 'var(--verde)', -1, 46),
    'b9_s0': selo(0, 'arquivado', 'var(--verde)', -8),
    'b9_m1': marco(1, '2017', 'Retiro ganha a licença prévia', 'var(--terra)', 1),
    'b9_m2': marco(2, '2018', 'MPF vai à Justiça', 'var(--agua)', -1),
    'b9_m3': marco(3, '2025', 'licença de instalação', 'var(--terra)', 1),
    'b9_s3': selo(3, 'liberada', 'var(--most)', -6),
    # 10. reação
    'b10_calada': faixa(900, 'São José do Norte<br>não ficou calada', 74, -2, 'var(--verde)'),
    'b10_carr': card_num(0, '🚗', '200+', 'veículos na carreata (abril/2024)', 'var(--most)', -1.5, y0=1120),
    'b10_km': ctr(1390, chip('≈100 km contra a mina', 'var(--terra)', 'var(--creme)', 38)),
    'b10_prot': citacao(980, 'Quilombo Vila Nova · 2025', 'protocolo de consulta:<br>ninguém entra no território<br>sem perguntar pra comunidade', 'var(--creme)', 52),
    # 11. reviravolta
    'b11_soq': ctr(560, '<div class="mao" style="color:var(--most);font-size:90px">só que...</div>'),
    'b11_just': ctr(720, t('a Justiça Federal<br>julgou as 2 ações do MPF', 60, 'var(--creme)', SOMBRA)),
    'b11_fav': carimbo(930, -5, 'var(--most)', 'decisão', 'a favor da empresa', 84),
    'b11_2026': citacao(1000, 'Rio Grande Mineração · 2026', 'vai atualizar o projeto<br>e ainda <span style="color:var(--terra)">não tem data</span> pra começar', 'var(--creme)', 54),
    'b11_fatias': faixa(520, 'o projeto vem<br>em fatias', 96, -2),
    **{f'b11_f{i}': ctr(840 + i * 150, chip(n, c, 'var(--creme)', 44)) for i, (n, c) in enumerate([('1. Retiro Central', 'var(--terra)'), ('2. Bojuru', '#8a3a17'), ('3. Capão do Meio', '#5c2a12')])},
    # 12. frase
    'b12_a': ctr(720, t('titânio se tira em 11 anos.', 54, 'var(--creme)', SOMBRA)),
    'b12_b': ctr(810, t('a água dessa cidade<br>é a única que ela tem', 92, 'var(--most)', SOMBRA)),
    # 13. enquete + CTA
    'b13_poll': poll('base'), 'b13_tit': poll(0), 'b13_agua': poll(1),
    'b13_comenta': ctr(1400, chip('💬 responde nos comentários', 'var(--most)', 'var(--verde)', 36)),
    'b13_comp': faixa(560, 'compartilha com<br>quem é do Sul ↗', 76, -2),
    'fim_logo': '<div style="position:absolute;left:340px;top:430px;width:400px;height:400px;border-radius:50%;background:var(--creme) url(logo.png) center/96% no-repeat;box-shadow:0 14px 40px #143F2155"></div>',
    'fim_segue': ctr(920, t('segue a gente', 96, 'var(--creme)', 'display:inline-block;background:var(--verde);padding:16px 40px;border-radius:24px')),
}
# créditos (pílula logo abaixo do logo). Preenchido a partir dos .info.json / creditos.json da mídia baixada.
CRED = {'mapa': 'Mapa: ilustração sobre dados do IBGE'}
EL.update({f'cr_{k}': cred(v).replace('Imagens: ', '') for k, v in CRED.items()})
EXTRA = H / 'elementos_midia.py'   # arcos e créditos que dependem da mídia (gerado depois da coleta)
if EXTRA.exists(): exec(EXTRA.read_text(encoding='utf8'))

def render_all(force=False):
    tmp = H / '_el_html'; tmp.mkdir(exist_ok=True); jobs = []
    for name, html in EL.items():
        page = (f'<html><head><meta charset=utf8><base href="{D.as_uri()}/"><style>{CSS}html,body{{background:transparent!important}}</style></head>'
                f'<body>{html}</body></html>')
        hsh = hashlib.md5(page.encode()).hexdigest()[:10]; png = OUT / f'{name}.png'; stamp = OUT / f'{name}.md5'
        if not force and png.exists() and stamp.exists() and stamp.read_text() == hsh: continue
        f = tmp / f'{name}.html'; f.write_text(page, encoding='utf8'); jobs.append((f, png, stamp, hsh))
    if jobs:
        FR.render_many([(f, p) for f, p, _, _ in jobs], transparent=True)
        for f, p, st, h in jobs: st.write_text(h); print('el', p.stem, flush=True)

if __name__ == '__main__':
    render_all('--force' in sys.argv)
