# Créditos e arcos que dependem da mídia coletada no PC. Executado por elementos.py.
# Chaves de crédito usadas no 3º campo de midia_escolhida.json.
CRED.update({
    'joao': 'João Alves - Imagens Aéreas', 'nata': 'Nata Abreu Imagens Aéreas', 'kevin': 'Kevin Strassburger',
    'borgmann': 'Alexandre Borgmann FPV', 'julio': 'Julio Couto Imagens', 'bandeiras': 'Lá Vêm as Bandeiras',
    'sul21': 'Jornal Sul21', 'tvclube': 'TV Clube SJN', 'amigas': 'Amigas da Terra Brasil', 'adufpel': 'ADUFPel',
    'catarse': 'Coletivo Catarse', 'mam': 'MAM Nacional', 'kombi': 'Se Nossa Kombi Falasse', 'pexels': 'Pexels',
})
# Fotos do Commons: crédito "Autor / Wikimedia Commons" (lido de midia/creditos.json, chave = nome do arquivo sem extensão)
import json as _j, pathlib as _p
_cj = H.parent / 'midia' / 'creditos.json'
if _cj.exists():
    _c = _j.load(open(_cj, encoding='utf8'))
    for _it in (_c if isinstance(_c, list) else _c.values()):
        _f = _p.Path(str(_it.get('arquivo') or _it.get('file') or '')).stem
        _a = _it.get('autor') or _it.get('author') or ''
        if _f and _a: CRED[f'c_{_f}'[:60]] = f'{_a} / Wikimedia Commons'
EL.update({f'cr_{k}': cred(v).replace('Imagens: ', '') if k == 'mapa' else cred(v) for k, v in CRED.items()})
# Bloco 8 "o que está em jogo": 4 arcos 2x2 com foto (caminhos relativos a midia/, imagens paradas)
_MID = _j.load(open(H / 'midia_escolhida.json', encoding='utf8')) if (H / 'midia_escolhida.json').exists() else {}
for _i, (_k, _n, _x, _y, _b) in enumerate([('b8_agua', 'água', 170, 430, 'var(--agua)'), ('b8_pesca', 'pesca', 570, 430, 'var(--terra)'),
                                           ('b8_cebola', 'cebola', 170, 1010, 'var(--most)'), ('b8_quilombo', 'quilombo', 570, 1010, 'var(--terra)')]):
    if _k in _MID: EL[f'b8_a{_i}'] = arco_fig(_x, _y, _MID[_k][0].replace('\\', '/'), _n, _b)
