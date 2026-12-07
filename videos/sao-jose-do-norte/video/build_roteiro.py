# ---------------- roteiro visual ----------------
SHOTS = []  # (t, fundo)
def shot(t, sh, sfx=None):
    SHOTS.append((t, sh))
    if sfx: SFX.append((t, sfx))
def cred(key, t0, t1):
    if (H / 'el' / f'cr_{key}.png').exists(): ev(f'cr_{key}', t0 + 0.15, t1, 'fade')

# mídia: preenchida depois da coleta no PC (glob relativo a midia/). (arquivo, início em s, crédito)
MID = json.load(open(H / 'midia_escolhida.json', encoding='utf8')) if (H / 'midia_escolhida.json').exists() else {}
def has(k): return k in MID and glob.glob(str(MI / MID[k][0]))
def BGV(k, kb=(1.0, 1.06), g='quente', pan=None, crop=None, dim_to=None):
    if not has(k): return Solid(VERDE if g == 'ameaca' else CREME)
    f, ss = MID[k][0], MID[k][1]
    if f.lower().endswith(('.jpg', '.jpeg', '.png', '.webp')):
        return S(vid(f), lambda d: [(0, kb[0], W / 2, HH / 2), (d, kb[1], W / 2, HH / 2)], g=g)
    return V(f, ss, kb=kb, g=g, pan=pan, crop=crop)
def TVk(k, box_w=900, top=330, crop=None):
    if not has(k): return Solid(VERDE)
    return TV(MID[k][0], MID[k][1], box_w=box_w, top=top, crop=crop)
def CR(k, t0, t1):
    if has(k): cred(MID[k][2], t0, t1)
MAPA = lambda n: R / 'mapa' / f'{n}.png'

# 1. GANCHO -------------------------------------------------------------
t_so = T('Só que essa areia')
shot(0.0, Arco(BGV('drone_sjn', g='quente'), [(0, *FULL), (0.5, *FULL), (1.1, *ARCO), (99, *ARCO)]))
SFX += [(0.45, 'whoosh_grave')]
ev('b1_tit_a', 1.2, t_so, 'title', sfx=None); ev('b1_tit_b', 1.45, t_so, 'slam')
ev('b1_chip0', T('Lagoa dos Patos'), t_so, 'pop'); ev('b1_chip1', T('mar'), t_so, 'pop', sfx='pop3')
CR('drone_sjn', 0.0, T('De um lado'))
shot(T('De um lado') - 0.05, Arco(BGV('drone_lagoa', g='quente'), [(0, *ARCO), (99, *ARCO)]), 'whoosh_swipe'); CR('drone_lagoa', T('De um lado'), T('No meio'))
shot(T('No meio') - 0.05, Arco(BGV('cebola', g='quente'), [(0, *ARCO), (99, *ARCO)]), 'whoosh_swipe'); CR('cebola', T('No meio'), t_so)
ev('b1_chip2', T('cebola'), t_so, 'pop'); ev('b1_chip3', T('poço'), t_so, 'pop', sfx='pop3')
for k in ('b1_tit_a', 'b1_tit_b', 'b1_chip0', 'b1_chip1'): pass
# 2. VIRADA ----------------------------------------------------------
t_gente = T('A gente tá')
shot(t_so - 0.05, Arco(BGV('draga', kb=(1.0, 1.08), g='ameaca'), [(0, *ARCO), (0.25, *ARCO), (0.75, *FULL), (99, *FULL)]), 'rasgo_papel')
SFX.append((t_so + 0.25, 'whoosh_boom')); CR('draga', t_so + 0.8, t_gente - 0.1)
ev('b2_txt', t_so + 0.4, t_gente - 0.1, 'rise')
ev('b2_card', T('licença'), t_gente - 0.1, 'stamp', sfx='impacto_grave'); SFX.append((T('licença'), 'carimbo'))
# 3. MAPA ------------------------------------------------------------
t_sjn, t_area, t_rgm = T('São José do Norte fica'), T('A área do projeto'), T('A Rio Grande Mineração')
shot(t_gente - 0.05, S(MAPA('mapa_1_brasil_rs'), lambda d: [(0, 1.0, 540, 900), (d, 1.25, 480, 1150)]), 'whoosh_swipe')
SFX.append((t_gente + 0.4, 'ping')); ev('b3_rs', T('extremo sul'), t_sjn - 0.1, 'pop'); cred('mapa', t_gente, t_rgm - 0.05)
shot(t_sjn - 0.1, S(MAPA('mapa_2_regiao'), lambda d: [(0, 1.0, 540, 900), (d, 1.2, 620, 860)]), 'whoosh_swipe')
SFX += [(t_sjn + 0.1, 'ping')]; ev('b3_frente', T('Rio Grande'), t_area - 0.1, 'pop')
shot(t_area - 0.1, S(MAPA('mapa_3_faixa'), lambda d: [(0, 1.15, 700, 700), (d, 1.0, 540, 900)]), 'whoosh_swipe')
ev('b3_card', T('trinta quilômetros'), t_rgm - 0.05, 'slam'); SFX.append((T('trinta quilômetros') - 0.15, 'trena'))
ev('b3_mao', T('largura'), t_rgm - 0.05, 'wipe', sfx='marcador')
# 4. NÚMEROS ----------------------------------------------------------
t_ali = T('Só que ali do lado')
shot(t_rgm - 0.1, Solid(VERDE, BGV('pinus', kb=(1.0, 1.1), g='ameaca'), 0.32), 'rasgo_papel2')
ev('b4_tit', t_rgm, t_ali, 'title'); CR('pinus', t_rgm, t_ali)
ev('b4_c0', T('mil e oitocentos'), t_ali, 'rise', sfx='impacto_grave'); SFX.append((T('mil e oitocentos'), 'whoosh_curto'))
ev('b4_c1', T('vinte e três'), t_ali, 'rise', sfx='impacto_grave'); SFX.append((T('vinte e três'), 'whoosh_curto'))
ev('b4_c2', T('durante onze'), t_ali, 'rise', sfx='whoosh_curto'); SFX.append((T('trinta e cinco'), 'tic'))
ev('b4_c3', T('O investimento'), t_ali, 'slam', sfx='impacto_grave')
# 5. PESSOAS ---------------------------------------------------------
t_van, t_eli, t_agua = T('A Vanuza'), T('E a Elisete'), T('E tem a água')
shot(t_ali - 0.1, TVk('quilombo1', box_w=900, top=560), 'obturador'); CR('quilombo1', t_ali, t_van - 0.05)
ev('b5_tit', T('Quilombo Vila Nova'), t_van - 0.05, 'pop')
ev('b5_vn0', T('duzentos anos'), t_van - 0.05, 'pop'); ev('b5_vn1', T('famílias'), t_van - 0.05, 'pop', sfx='pop3')
shot(t_van - 0.1, TVk('quilombo2', box_w=640, top=300), 'whoosh_swipe'); CR('quilombo2', t_van, t_agua - 0.05)
ev('b5_q1', T('Nós, quilombolas'), t_eli - 0.05, 'rise')
ev('b5_q2', T('Mineração para quem'), t_agua - 0.05, 'rise', sfx='impacto_grave')
# 6. ÁGUA ------------------------------------------------------------
t_pref, t_sabe = T('Até o prefeito'), T('E sabe quem')
shot(t_agua - 0.1, BGV('agua', kb=(1.0, 1.08)), 'whoosh_medio'); CR('agua', t_agua, t_pref - 0.05)
ev('b6_faixa', T('A cidade bebe'), t_sabe - 0.05, 'slam'); SFX.append((T('A cidade bebe'), 'rio_perto'))
ev('b6_lencol', T('lençol freático'), t_pref - 0.05, 'pop')
shot(t_pref - 0.1, Solid(VERDE, BGV('lagoa_foto', kb=(1.0, 1.05)), 0.45), 'whoosh_swipe'); CR('lagoa_foto', t_pref, t_sabe - 0.05)
ev('b6_pref', T('Meu maior medo'), t_sabe - 0.05, 'rise')
# 7. LICENÇA ---------------------------------------------------------
t_por, t_ent = T('Por isso o Ministério'), T('Então o que tá')
shot(t_sabe - 0.1, BGV('pescador', kb=(1.0, 1.07)), 'whoosh_medio'); CR('pescador', t_sabe, t_por - 0.05)
ev('b7_perg', t_sabe + 0.1, t_por - 0.05, 'rise'); ev('b7_pesc', T('Os pescadores'), t_por - 0.05, 'stamp', sfx='impacto_grave')
shot(t_por - 0.1, Solid(VERDE), 'papel_desliza')
ev('b7_doc', t_por, t_ent - 0.05, 'slide', sfx=None); SFX.append((t_por + 0.3, 'maquina_escrever'))
ev('b7_hl1', T('foi à Justiça e pediu'), t_ent - 0.05, 'wipe'); ev('b7_hl2', T('anulação'), t_ent - 0.05, 'wipe')
ev('b7_mao', T('E o Ibama', 2), t_ent - 0.05, 'wipe', sfx='sublinhado'); ev('b7_lib', T('liberou'), t_ent - 0.05, 'stamp'); SFX.append((T('liberou'), 'impacto_grave'))
# 8. EM JOGO ---------------------------------------------------------
t_nao = T('E não é a primeira')
shot(t_ent - 0.1, Solid(CREME), 'rasgo_papel')
ev('b8_tit', t_ent, t_nao, 'title')
for i, w in enumerate(['água que a cidade', 'pesca artesanal', 'lavouras de cebola', 'território quilombola']):
    if (H / 'el' / f'b8_a{i}.png').exists(): ev(f'b8_a{i}', T(w), t_nao, 'pop', sfx='whoosh_curto'); SFX.append((T(w), ['pop', 'pop3'][i % 2]))
# 9. HISTÓRICO -------------------------------------------------------
t_mas = T('Mas São José')
class Cinza(S):
    def frame(self, t): f = S.frame(self, t); g = cv2.cvtColor(cv2.cvtColor(f, cv2.COLOR_BGR2GRAY), cv2.COLOR_GRAY2BGR); return (g * 0.5 + np.float32(VERDE) * 0.15).astype(np.uint8)
if has('hist_foto'): shot(t_nao - 0.1, Cinza(vid(MID['hist_foto'][0]), lambda d: [(0, 1.0, 540, 960), (d, 1.08, 540, 960)]), 'whoosh_grave'); CR('hist_foto', t_nao, t_mas - 0.05)
else: shot(t_nao - 0.1, Solid(VERDE), 'whoosh_grave')
ev('b9_tit', t_nao, t_mas - 0.05, 'title')
ev('b9_m0', T('Nos anos noventa'), t_mas - 0.05, 'rise'); ev('b9_s0', T('engavetado'), t_mas - 0.05, 'stamp'); SFX.append((T('engavetado'), 'impacto_grave'))
ev('b9_m1', T('dezessete'), t_mas - 0.05, 'rise'); ev('b9_m2', T('dezoito'), t_mas - 0.05, 'rise')
ev('b9_m3', T('E em dois mil'), t_mas - 0.05, 'rise'); ev('b9_s3', T('instalação', 2), t_mas - 0.05, 'stamp'); SFX.append((T('instalação', 2), 'impacto_grave'))
SFX.append((T('dezessete'), 'tic')); SFX.append((T('dezoito'), 'tic'))
# 10. REAÇÃO ---------------------------------------------------------
t_quil, t_soq = T('E em dois mil e vinte e cinco, o Quilombo'), T('Só que a Justiça')
shot(t_mas - 0.1, TVk('carreata', box_w=900, top=330), 'obturador'); CR('carreata', t_mas, t_quil - 0.05)
ev('b10_calada', t_mas + 0.2, T('Em abril') - 0.05, 'rise')
ev('b10_carr', T('carreata'), t_quil - 0.05, 'rise', sfx='impacto_grave'); ev('b10_km', T('cem quilômetros'), t_quil - 0.05, 'pop')
shot(t_quil - 0.1, TVk('protocolo', box_w=900, top=330), 'obturador'); CR('protocolo', t_quil, t_soq - 0.05)
ev('b10_prot', T('protocolo'), t_soq - 0.05, 'rise', sfx='whoosh_curto'); SFX.append((T('ninguém entra'), 'impacto_grave'))
# 11. REVIRAVOLTA ----------------------------------------------------
t_26, t_plano, t_tit = T('Em dois mil e vinte e seis'), T('E o plano'), T('Titânio se tira')
shot(t_soq - 0.1, Solid(VERDE), 'whoosh_swipe'); SFX.append((t_soq - 0.8, 'riser'))
ev('b11_soq', t_soq, t_26 - 0.05, 'wipe', sfx='sublinhado'); ev('b11_just', T('a Justiça Federal'), t_26 - 0.05, 'rise')
ev('b11_fav', T('deu ganho'), t_26 - 0.05, 'stamp'); SFX.append((T('deu ganho'), 'impacto_grave'))
shot(t_26 - 0.1, Solid(VERDE, BGV('draga2', kb=(1.0, 1.06), g='ameaca'), 0.4), 'papel_desliza'); CR('draga2', t_26, t_plano - 0.05)
ev('b11_2026', t_26, t_plano - 0.05, 'rise'); SFX.append((T('não tem data'), 'relogio'))
shot(t_plano - 0.1, Solid(VERDE, S(MAPA('mapa_3_faixa'), lambda d: [(0, 1.0, 540, 900), (d, 1.1, 640, 760)]), 0.25), 'whoosh_swipe'); cred('mapa', t_plano, t_tit - 0.05)
ev('b11_fatias', t_plano + 0.1, t_tit - 0.05, 'slam')
ev('b11_f0', T('Retiro Central', 2), t_tit - 0.05, 'pop'); ev('b11_f1', T('Bojuru', 2), t_tit - 0.05, 'pop', sfx='pop3'); ev('b11_f2', T('Capão'), t_tit - 0.05, 'pop')
# 12. FRASE ----------------------------------------------------------
t_voce, t_segue = T('E pra você'), T('E segue a gente')
shot(t_tit - 0.1, BGV('drone_fim', kb=(1.0, 1.07)), 'whoosh_grave'); CR('drone_fim', t_tit, t_voce - 0.05)
ev('b12_a', t_tit + 0.1, t_voce - 0.05, 'rise'); ev('b12_b', T('A água dessa'), t_voce - 0.05, 'title', sfx='whoosh_grave')
# 13. ENQUETE + CTA --------------------------------------------------
shot(t_voce - 0.1, BGV('drone_sjn2', kb=(1.0, 1.06)), 'whoosh_swipe'); CR('drone_sjn2', t_voce, t_segue - 0.05)
ev('b13_poll', T('o que vale mais'), T('Compartilha') - 0.05, 'rise'); ev('b13_tit', T('O titânio ou'), T('Compartilha') - 0.05, 'pop', sfx='pop')
ev('b13_agua', T('ou a água') + 0.15, T('Compartilha') - 0.05, 'pop', sfx='pop3'); ev('b13_comenta', T('Responde'), T('Compartilha') - 0.05, 'pop', sfx='ding')
ev('b13_comp', T('Compartilha'), t_segue - 0.05, 'stamp', sfx='whoosh_boom')
shot(t_segue - 0.1, Arco(BGV('drone_fim', kb=(1.04, 1.0)), [(0, *FULL), (0.15, *FULL), (1.0, *ARCO_FIM), (99, *ARCO_FIM)]), 'whoosh_grave')
ev('fim_logo', t_segue + 0.3, END, 'zoom', fo=0); ev('fim_segue', T('segue a gente') + 0.2, END, 'pop', fo=0); SFX.append((T('segue a gente'), 'ding'))
EV.insert(0, dict(n='marca', t0=0, t1=t_segue + 0.3, a='none', fo=0.3))

