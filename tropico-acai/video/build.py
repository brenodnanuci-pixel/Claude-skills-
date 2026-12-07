# Gera index.html + compositions/*.html (estilo "Armazém Miolo", adaptado ao Trópico Açaí).
# Com narração: cada cena dura o que sua fala pede (mínimo em BASE). Rode de novo após mudar algo: python3 build.py
import json, subprocess, os, pathlib, math

ROOT = pathlib.Path(__file__).parent
os.chdir(ROOT)

def dur(p):
    return float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p]).decode().strip())

# ---- linha do tempo (segundos por cena) -------------------------------------
# Narração: uma tomada do ElevenLabs (sons/voz/narracao_full.mp3), cortada por cena.
# VCUT = início de cada fala (s) no arquivo, tirado dos timestamps de palavra.
VCUT = [0.0, 6.62, 8.16, 11.16, 14.88, 19.72, 22.06, 24.26, 27.38, 32.02, 35.24]
V_LEAD = 0.2  # a fala entra 0.2 s depois do corte da cena
BASE = [("gancho", 5.4), ("copo", 2.0), ("foodporn", 4.4), ("distribuidora", 3.7), ("acai", 4.6),
        ("polpas", 4.5), ("salgados", 4.6), ("cozinha", 4.5), ("tigela", 5.2), ("fim", 4.8)]
(ROOT / "sons/voz").mkdir(exist_ok=True)
VLEN, DUR = {}, []
for i, (sid, d) in enumerate(BASE):
    a, b = VCUT[i], VCUT[i + 1]
    out = f"sons/voz/{sid}.wav"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(a), "-to", str(b), "-i", "sons/voz/narracao_full.mp3",
                    "-af", "afade=t=in:d=0.02,areverse,afade=t=in:d=0.04,areverse", out], check=True)
    VLEN[sid] = dur(out)
    DUR.append((sid, round(max(d, V_LEAD + VLEN[sid] + 0.35), 2)))
scenes, t = [], 0.0
for sid, d in DUR:
    scenes.append((sid, round(t, 3), round(t + d, 3)))
    t += d
TOTAL = round(t, 2)
D_OF = {s: round(b - a, 3) for s, a, b in scenes}

ROXO, ROXO2, SOL, CREME, TINTA = "#4B1F5E", "#6A2C86", "#F2B705", "#F6EEDF", "#1A1614"

FONTS = """
@font-face{font-family:'Anton';src:url('assets/fonts/anton.woff2') format('woff2');}
@font-face{font-family:'ISerif';font-style:italic;src:url('assets/fonts/iserif-italic.woff2') format('woff2');}
@font-face{font-family:'Space Mono';font-weight:400;src:url('assets/fonts/spacemono.woff2') format('woff2');}
@font-face{font-family:'Space Mono';font-weight:700;src:url('assets/fonts/spacemono-bold.woff2') format('woff2');}
@font-face{font-family:'Inter';font-weight:400;src:url('assets/fonts/inter.woff2') format('woff2');}
@font-face{font-family:'Inter';font-weight:700;src:url('assets/fonts/inter-bold.woff2') format('woff2');}
"""
BASE_CSS = f"""
#root{{position:absolute;inset:0;color:{TINTA};font-family:'Space Mono',monospace;}}
.hdr{{position:absolute;left:120px;top:296px;font:700 21px 'Space Mono';letter-spacing:.08em;color:{TINTA};opacity:.8}}
.foot{{position:absolute;left:120px;right:192px;top:1232px;border-top:1.5px solid rgba(26,22,20,.35);padding-top:8px;font:400 16px 'Space Mono';letter-spacing:.06em;color:rgba(26,22,20,.55)}}
.sec{{position:absolute;left:120px;top:342px;font:700 22px 'Space Mono';letter-spacing:.1em;color:{ROXO}}}
.title{{position:absolute;left:116px;font-family:'Anton';font-size:156px;line-height:.92;letter-spacing:-.01em;text-transform:uppercase;color:{TINTA}}}
.kick{{position:absolute;font-family:'ISerif';font-style:italic;font-size:62px;line-height:1.05;color:{TINTA}}}
.card{{position:absolute;background:#fff;padding:14px 14px 46px;box-shadow:0 18px 40px rgba(0,0,0,.28)}}
.card .media{{position:relative;display:block;width:100%;overflow:hidden}}
.card .media video,.card .media img{{display:block;width:100%;height:100%;object-fit:cover}}
.card .cap{{position:absolute;left:16px;bottom:12px;font:400 15px 'Space Mono';color:#555;letter-spacing:.05em}}
.tape{{position:absolute;width:150px;height:44px;background:rgba(243,233,200,.78);box-shadow:0 1px 3px rgba(0,0,0,.12)}}
.chips{{position:absolute;display:flex;flex-direction:column;gap:14px;align-items:flex-start}}
.chip{{border:3px solid {TINTA};border-radius:40px;padding:8px 20px;font:700 21px 'Space Mono';letter-spacing:.04em;text-transform:uppercase;background:#ECE3D3}}
.chip.on{{background:{TINTA};color:{CREME}}}
.full{{position:absolute;left:0;top:0;width:1080px;height:1920px;object-fit:cover}}
.big{{position:absolute;left:0;right:0;text-align:center;font-family:'Anton';font-size:215px;line-height:.9;color:#fff;text-shadow:0 8px 40px rgba(0,0,0,.55),0 2px 6px rgba(0,0,0,.5)}}
svg.mark{{position:absolute;overflow:visible}}
svg.mark path{{fill:none;stroke:{SOL};stroke-width:9;stroke-linecap:round;stroke-linejoin:round}}
"""

def scene(sid, dur_s, body, js, extra_css=""):
    return f"""<template>
  <style>{FONTS}{BASE_CSS}{extra_css}</style>
  <div id="root" data-composition-id="{sid}" data-width="1080" data-height="1920" data-layout-allow-overlap>
{body}
  </div>
  <script>
    const tl = gsap.timeline({{ paused: true }});
    const draw = (sel, at, d = 0.5) => {{ tl.set(sel, {{ opacity: 0 }}, 0); tl.set(sel, {{ opacity: 1 }}, at); tl.fromTo(sel, {{ strokeDashoffset: 1 }}, {{ strokeDashoffset: 0, duration: d, ease: "power2.inOut", immediateRender: false }}, at); }};
    const rise = (sel, at, d = 0.38) => tl.fromTo(sel, {{ opacity: 0, y: 40, filter: "blur(8px)" }}, {{ opacity: 1, y: 0, filter: "blur(0px)", duration: d, ease: "power3.out" }}, at);
    const slap = (sel, at, rot) => tl.fromTo(sel, {{ opacity: 0, scale: 0.9, rotation: rot + 7 }}, {{ opacity: 1, scale: 1, rotation: rot, duration: 0.42, ease: "back.out(1.5)" }}, at);
    const pop = (sel, at, st = 0.09) => tl.fromTo(sel, {{ opacity: 0, scale: 0.6 }}, {{ opacity: 1, scale: 1, duration: 0.28, ease: "back.out(2)", stagger: st }}, at);
    const kb = (sel, at, d, s0 = 1.0, s1 = 1.14) => tl.fromTo(sel, {{ scale: s0 }}, {{ scale: s1, duration: d, ease: "none" }}, at);
    tl.set({{}}, {{}}, {dur_s});
{js}
    window.__timelines["{sid}"] = tl;
  </script>
</template>
"""

def hdr(fig, foot):
    return f'<div class="hdr" data-layout-ignore>● TRÓPICO AÇAÍ · FIG. {fig}</div>\n<div class="foot" data-layout-ignore>{foot}</div>'

def media(mid, src, h, vstart=0, vdur=99, media_start=0):
    if src.startswith("p_"):  # foto
        return f'<div class="media" style="height:{h}px"><img id="{mid}" src="assets/img/{src}.jpg"></div>'
    return f'<div class="media" style="height:{h}px"><video id="{mid}" class="clip" src="assets/footage/{src}.mp4" muted playsinline data-start="{vstart}" data-duration="{vdur}" data-media-start="{media_start}"></video></div>'

def card(cid, src, x, y, w, h, cap, vstart=0, vdur=99, media_start=0):
    return f"""<div id="{cid}" class="card" style="left:{x}px;top:{y}px;width:{w}px;height:{h}px">
  {media(cid + "-m", src, h - 60, vstart, vdur, media_start)}
  <div class="cap" data-layout-ignore>{cap}</div>
  <div class="tape" style="left:-44px;top:-14px;transform:rotate(-38deg)"></div>
  <div class="tape" style="right:-44px;top:-14px;transform:rotate(36deg)"></div>
</div>"""

def full(vid, src, start, d, media_start=0):
    if src.startswith("p_"):
        return f'<div id="{vid}" class="clip" data-start="{start}" data-duration="{d}" style="position:absolute;inset:0;overflow:hidden;z-index:20"><img id="{vid}-i" class="full" src="assets/img/{src}.jpg"></div>'
    return f'<video id="{vid}" class="clip full" src="assets/footage/{src}.mp4" muted playsinline data-start="{start}" data-duration="{d}" data-media-start="{media_start}" style="z-index:20"></video>'

def circle_svg(sid, x, y, w, h):
    return f'<svg id="{sid}" class="mark" style="left:{x}px;top:{y}px;width:{w}px;height:{h}px" viewBox="0 0 100 60" preserveAspectRatio="none"><path pathLength="1" stroke-dasharray="1" d="M58 4 C 26 1, 3 12, 4 30 C 5 49, 34 58, 60 56 C 86 54, 98 42, 96 27 C 94 12, 74 3, 44 6"/></svg>'

def arrow_svg(sid, x, y, w, h):
    return f'<svg id="{sid}" class="mark" style="left:{x}px;top:{y}px;width:{w}px;height:{h}px" viewBox="0 0 100 100"><path pathLength="1" stroke-dasharray="1" d="M92 8 C 78 40, 52 70, 12 88"/><path pathLength="1" stroke-dasharray="1" d="M30 70 L 12 88 L 36 94"/></svg>'

def underline_svg(sid, x, y, w):
    return f'<svg id="{sid}" class="mark" style="left:{x}px;top:{y}px;width:{w}px;height:40px" viewBox="0 0 100 20" preserveAspectRatio="none"><path pathLength="1" stroke-dasharray="1" d="M2 8 C 30 4, 60 5, 98 7"/><path pathLength="1" stroke-dasharray="1" d="M8 16 C 40 12, 70 13, 92 15"/></svg>'

files = {}

# ---------------------------------------------------------------- 1 GANCHO
D = D_OF["gancho"]
body = f"""{hdr("01", "FIG. 01 — UBATUBA · LITORAL NORTE · SP")}
<div id="g-tag" class="sec" style="background:{ROXO};color:{CREME};padding:4px 12px;top:338px">PARTE 1 DE 2 · O CANTINHO</div>
<div id="g-kick" class="kick" style="left:120px;top:392px">Existe um cantinho<br>em Ubatuba chamado</div>
<div id="g-title" class="title" style="top:555px;font-size:158px;line-height:1">TRÓPICO<br>AÇAÍ.</div>
{circle_svg("g-circle", 70, 700, 470, 200)}
{card("g-card", "f_hook", 150, 895, 360, 360, "AMOSTRA 01 — AÇAÍ NA TIGELA", 0, D)}
{arrow_svg("g-arrow", 600, 880, 180, 150)}
<div id="g-stamp" style="position:absolute;left:570px;top:1030px;width:330px;border:5px solid {ROXO};color:{ROXO};font:400 44px 'Anton';line-height:1;padding:12px 14px;text-transform:uppercase">É DELE QUE SAI O AÇAÍ QUE NÃO FALTA NO SEU CONGELADOR.</div>
"""
js = f"""
    tl.fromTo("#g-tag", {{ opacity: 0 }}, {{ opacity: 1, duration: 0.2 }}, 0.1);
    rise("#g-kick", 0.1, 0.35);
    tl.fromTo("#g-title", {{ opacity: 0, y: 30 }}, {{ opacity: 1, y: 0, duration: 0.3, ease: "power3.out" }}, 1.2);
    draw("#g-circle path", 1.6, 0.55);
    slap("#g-card", 0.3, -3);
    draw("#g-arrow path", 2.4, 0.45);
    slap("#g-stamp", 3.5, -6);
"""
files["gancho"] = scene("gancho", D, body, js)

# ---------------------------------------------------------------- 2 COPO
D = D_OF["copo"]
body = f"""{hdr("02", "FIG. 02 — O QUE O CLIENTE LEMBRA")}
<div id="p-title" class="title" style="top:520px;font-size:170px">NINGUÉM<br>LEMBRA<br>DO COPO.</div>
<svg id="p-x" class="mark" style="left:330px;top:850px;width:330px;height:130px" viewBox="0 0 100 40" preserveAspectRatio="none"><path pathLength="1" stroke-dasharray="1" d="M4 34 C 30 24, 62 14, 96 4"/></svg>
"""
js = f"""
    rise("#p-title", 0.0, 0.32);
    draw("#p-x path", {round(D - 0.75, 2)}, 0.3);
"""
files["copo"] = scene("copo", D, body, js)

# ---------------------------------------------------------------- 3 FOODPORN (cremoso / gelado / crocante)
D = D_OF["foodporn"]
a, b, c, c2 = 0, 1.45, 2.25, 3.5
body = f"""{full("fp-v1", "f_cremoso", a, b - a, 2.0)}
{full("fp-v2", "p_15048305", b, round(c - b, 3))}
{full("fp-v3", "p_14167805", c, round(c2 - c, 3))}
{full("fp-v4", "f_bowl", c2, round(D - c2, 3), 1.0)}
<div id="fp-w1" class="big" style="top:1010px;z-index:30;opacity:0">CREMOSO.</div>
<div id="fp-w2" class="big" style="top:1010px;z-index:30;opacity:0">GELADO.</div>
<div id="fp-w3" class="big" style="top:1010px;z-index:30;opacity:0">CROCANTE.</div>
<div id="fp-lbl" style="position:absolute;left:120px;top:300px;z-index:30;font:700 21px 'Space Mono';letter-spacing:.08em;color:#fff;text-shadow:0 2px 8px rgba(0,0,0,.6)">● O QUE ELE LEMBRA</div>
"""
js = f"""
    const word = (sel, at, out) => {{
      tl.fromTo(sel, {{ opacity: 0, scale: 1.25 }}, {{ opacity: 1, scale: 1, duration: 0.22, ease: "power4.out" }}, at);
      tl.to(sel, {{ opacity: 0, duration: 0.01 }}, out);
    }};
    word("#fp-w1", {a + 0.3}, {b - 0.02});
    word("#fp-w2", {b + 0.12}, {c - 0.02});
    word("#fp-w3", {c + 0.12}, {c2 - 0.02});
    kb("#fp-v2-i", {b}, {round(c - b, 2)}, 1.05, 1.2);
    kb("#fp-v3-i", {c}, {round(c2 - c, 2)}, 1.25, 1.08);
    tl.fromTo("#fp-lbl", {{ opacity: 0 }}, {{ opacity: 1, duration: 0.2 }}, 0.05);
"""
files["foodporn"] = scene("foodporn", D, body, js)

# ---------------------------------------------------------------- 4 DISTRIBUIDORA (parte 2)
D = D_OF["distribuidora"]
body = f"""{hdr("03", "FIG. 03 — DISTRIBUIDORA DE CONGELADOS · UBATUBA")}
<svg id="a-fio" class="mark" style="left:-40px;top:300px;width:1160px;height:1000px" viewBox="0 0 116 100" preserveAspectRatio="none"><path pathLength="1" stroke-dasharray="1" style="stroke:{ROXO2};stroke-width:3.2;opacity:.7" d="M-2 8 C 40 0, 70 30, 60 48 C 52 62, 20 60, 30 76 C 40 92, 90 86, 118 98"/></svg>
<div id="a-box" style="position:absolute;left:150px;top:520px;background:{ROXO};padding:22px 34px 18px;color:{CREME}">
  <div style="font:400 170px 'Anton';line-height:.9">PARTE 2</div>
  <div style="font:700 22px 'Space Mono';letter-spacing:.12em;margin-top:6px">DE 2 · A DISTRIBUIDORA</div>
</div>
<div id="a-label" style="position:absolute;left:170px;top:830px;background:#fff;padding:18px 26px;box-shadow:0 10px 26px rgba(0,0,0,.18)">
  <div class="kick" style="position:relative;font-size:56px">O açaí dá nome à marca.<br>Mas o pedido vai além.</div>
</div>
{underline_svg("a-ul", 420, 975, 360)}
"""
js = f"""
    draw("#a-fio path", 0, 1.1);
    slap("#a-box", 0.15, -2);
    slap("#a-label", 0.55, 1.5);
    draw("#a-ul path", {round(D - 1.1, 2)}, 0.5);
"""
files["distribuidora"] = scene("distribuidora", D, body, js)

# ---------------------------------------------------------------- frentes
def frente(sid, fig, num, nome, marca, title_html, card_src, card_cap, chips, insert_src, insert_ms=0,
           extra_body="", extra_js="", foot="", title_size=156):
    Dd = D_OF[sid]
    ins = round(Dd - 1.05, 3)  # inserção full-bleed no fim
    chips_html = "".join(f'<div class="chip{" on" if k == len(chips) - 1 else ""}">{c}</div>' for k, c in enumerate(chips))
    body = f"""{hdr(fig, foot)}
<div id="{sid}-sec" class="sec">{num} / {nome} — {marca}</div>
<div id="{sid}-title" class="title" style="top:388px;font-size:{title_size}px">{title_html}</div>
{card(sid + "-card", card_src, 132, 720, 400, 500, card_cap, 0, ins)}
<div id="{sid}-chips" class="chips" style="left:575px;top:790px">{chips_html}</div>
{extra_body}
{full(sid + "-ins", insert_src, ins, round(Dd - ins, 3), insert_ms)}
"""
    kbs = f'    kb("#{sid}-card-m", 0, {ins}, 1.0, 1.12);\n' if card_src.startswith("p_") else ""
    kbs += f'    kb("#{sid}-ins-i", {ins}, {round(Dd - ins, 2)}, 1.1, 1.22);\n' if insert_src.startswith("p_") else ""
    js = f"""
    rise("#{sid}-sec", 0.0, 0.3);
    rise("#{sid}-title", 0.08);
    slap("#{sid}-card", 0.3, -2.5);
    pop("#{sid}-chips .chip", 0.9, 0.16);
{kbs}{extra_js}
"""
    return scene(sid, Dd, body, js)

def seal(sid, html, top=520, fs=30):
    return f'<div id="{sid}" style="position:absolute;left:690px;top:{top}px;width:190px;height:190px;border-radius:50%;border:5px solid {SOL};color:#B27F00;display:flex;align-items:center;justify-content:center;text-align:center;font:400 {fs}px Anton;line-height:1.02">{html}</div>'

files["acai"] = frente(
    "acai", "04", "01", "AÇAÍ", "PRONTO", "DO COPO<br>AO BALDE.",
    "p_37789425", "AMOSTRA 02 — AÇAÍ COM GRANOLA", ["COPO 400 ML", "POTE 1 L · 2 L", "BALDE 5 L · 10 L"],
    "p_7936986",
    extra_body=seal("acai-seal", "NATURAL<br>BANANA<br>MORANGO", 540, 28),
    extra_js='    slap("#acai-seal", 1.6, -12);',
    foot="FIG. 04 — AÇAÍ PRONTO · TRÊS SABORES")
files["polpas"] = frente(
    "polpas", "05", "02", "POLPAS", "POR QUILO", "32 SABORES<br>DE POLPA.",
    "f_polpa", "AMOSTRA 03 — SUCO DE POLPA", ["ACEROLA", "MARACUJÁ", "CUPUAÇU", "FRAMBOESA"],
    "f_morango", 0.5, foot="FIG. 05 — POLPAS · FRUTAS CONGELADAS", title_size=146)
files["salgados"] = frente(
    "salgados", "06", "03", "SALGADOS", "VITRINE", "VITRINE<br>CHEIA.",
    "f_frito", "AMOSTRA 04 — SALGADOS", ["COXINHA", "ESFIHA", "PÃO DE QUEIJO", "PACOTE C/ 10"],
    "f_batata", 2.0,
    extra_body=f'''<div id="salgados-order" style="position:absolute;left:560px;top:1080px;width:330px;background:#fff;border-radius:18px;padding:16px 18px;box-shadow:0 12px 30px rgba(0,0,0,.2);font-family:Inter">
  <div style="display:flex;gap:10px;align-items:center"><span style="background:#2E9E5B;color:#fff;font:700 13px Inter;padding:3px 8px;border-radius:6px">NOVO PEDIDO</span><span style="font:400 14px Inter;color:#777">agora</span></div>
  <div style="font:700 22px Inter;margin-top:8px">Lanchonete · Centro</div>
  <div style="font:400 18px Inter;color:#444">5 pct coxinha · 1 balde pão de queijo</div>
  <div style="font:700 15px Inter;color:#2E9E5B;margin-top:6px">✓ entrega rápida em Ubatuba</div>
</div>''',
    extra_js='    slap("#salgados-order", 1.7, 2);',
    foot="FIG. 06 — LANCHONETES · PADARIAS · VITRINES")
files["cozinha"] = frente(
    "cozinha", "07", "04", "COZINHA", "PIZZARIAS & LANCHES", "DO ALIMENTO<br>À EMBALAGEM.",
    "f_batata", "AMOSTRA 05 — BATATA FRITA", ["LEGUMES E BATATA", "SACHÊS E GALÕES", "COPOS E TAMPAS"],
    "f_burger", 0.5, foot="FIG. 07 — PIZZARIAS · HAMBURGUERIAS · COZINHAS", title_size=128)

# ---------------------------------------------------------------- TIGELA (a "roda" do Miolo virou tigela de açaí vista de cima)
D = D_OF["tigela"]
cx, cy, r, r0 = 540, 800, 230, 74
wedges, labels = "", ""
names = [("AÇAÍ", ROXO, CREME), ("POLPAS", CREME, TINTA), ("SALGADOS", ROXO, CREME), ("COZINHA", CREME, TINTA)]
for k, (nm, col, txt) in enumerate(names):
    a0, a1 = math.radians(-90 + k * 90 + 3), math.radians(-90 + (k + 1) * 90 - 3)
    p = lambda ang, rr: (cx + rr * math.cos(ang), cy + rr * math.sin(ang))
    x0, y0 = p(a0, r0); x1, y1 = p(a0, r); x2, y2 = p(a1, r); x3, y3 = p(a1, r0)
    wedges += f'<path id="rw{k}" d="M{x0:.1f} {y0:.1f} L{x1:.1f} {y1:.1f} A{r} {r} 0 0 1 {x2:.1f} {y2:.1f} L{x3:.1f} {y3:.1f} A{r0} {r0} 0 0 0 {x0:.1f} {y0:.1f} Z" fill="{col}" stroke="{TINTA}" stroke-width="5"/>'
    am = (a0 + a1) / 2
    lx, ly = p(am, (r + r0) / 2)
    labels += f'<div id="rl{k}" style="position:absolute;left:{lx-90:.0f}px;top:{ly-22:.0f}px;width:180px;text-align:center;font:400 36px Anton;color:{txt}">{nm}</div>'
# rodelas de banana no lugar dos furos do queijo
slices = "".join(f'<g><circle cx="{cx + rr*math.cos(math.radians(ang)):.0f}" cy="{cy + rr*math.sin(math.radians(ang)):.0f}" r="{rad}" fill="#F7E7B4" stroke="{TINTA}" stroke-width="3"/><circle cx="{cx + rr*math.cos(math.radians(ang)):.0f}" cy="{cy + rr*math.sin(math.radians(ang)):.0f}" r="{rad*0.25:.1f}" fill="#C9A24A"/></g>' for rr, ang, rad in [(205, -20, 14), (200, 70, 12), (205, 160, 13), (205, 250, 12)])
body = f"""{hdr("08", "FIG. 08 — TRÓPICO AÇAÍ · UBATUBA")}
<div id="r-title" class="title" style="top:330px;font-size:120px">UM PEDIDO.<br><span style="color:{ROXO2}">QUATRO FRENTES.</span></div>
<svg id="r-wheel" style="position:absolute;left:0;top:0;width:1080px;height:1920px;overflow:visible"><circle cx="{cx}" cy="{cy}" r="{r+16}" fill="none" stroke="{TINTA}" stroke-width="5"/>{wedges}{slices}</svg>
{labels}
<div id="r-center" style="position:absolute;left:{cx-66}px;top:{cy-66}px;width:132px;height:132px;border-radius:50%;background:{SOL};color:{TINTA};display:flex;align-items:center;justify-content:center;font:400 28px Anton;text-align:center;line-height:1">TRÓPICO</div>
<div id="r-stats" style="position:absolute;left:120px;top:1066px;width:768px;display:flex;justify-content:space-between;align-items:flex-end">
  <div><div style="font:700 15px 'Space Mono';letter-spacing:.1em">POLPAS</div><div style="font:400 84px Anton;line-height:.95">32</div></div>
  <div><div style="font:700 15px 'Space Mono';letter-spacing:.1em">AÇAÍ ATÉ</div><div style="font:400 84px Anton;line-height:.95">10 L</div></div>
  <div><div style="font:700 15px 'Space Mono';letter-spacing:.1em;margin-bottom:14px">ENTREGAS</div><div style="font:400 84px Anton;line-height:.95;color:{ROXO2}">RÁPIDAS</div></div>
</div>
<div id="r-chips" style="position:absolute;left:120px;top:1180px;width:780px;display:flex;flex-wrap:wrap;gap:10px">
  <div class="chip" style="font-size:22px;padding:6px 16px">LANCHONETES</div><div class="chip" style="font-size:22px;padding:6px 16px">PIZZARIAS</div><div class="chip" style="font-size:22px;padding:6px 16px">COZINHAS</div><div class="chip on" style="font-size:22px;padding:6px 16px">SUA CASA</div>
</div>
"""
js = f"""
    rise("#r-title", 0.0);
    tl.fromTo("#r-wheel > *", {{ opacity: 0, scale: 0.6, transformOrigin: "{cx}px {cy}px" }}, {{ opacity: 1, scale: 1, duration: 0.4, ease: "back.out(1.6)", stagger: 0.08 }}, 0.25);
    pop("[id^=rl]", 0.6, 0.1);
    pop("#r-center", 0.95);
    tl.fromTo("#r-stats > div", {{ opacity: 0, y: 30 }}, {{ opacity: 1, y: 0, duration: 0.3, stagger: 0.35, ease: "power3.out" }}, 1.2);
    pop("#r-chips .chip", {round(D * 0.55, 2)}, 0.12);
"""
files["tigela"] = scene("tigela", D, body, js)

# ---------------------------------------------------------------- FIM
D = D_OF["fim"]
body = f"""<div style="position:absolute;inset:0;background:#FBF8F2"></div>
<div id="f-hdr" style="position:absolute;left:120px;top:300px;font:700 21px 'Space Mono';letter-spacing:.1em;color:{ROXO}">▶▶ PEÇA PELO WHATSAPP</div>
<img id="f-logo" src="assets/img/logo_tropico.png" style="position:absolute;left:170px;top:450px;width:740px">
<div id="f-tag" class="kick" style="left:120px;width:840px;text-align:center;top:900px;font-size:72px">Prove o melhor.</div>
<div id="f-ct" style="position:absolute;left:120px;width:840px;text-align:center;top:1060px;font:700 24px 'Space Mono';letter-spacing:.06em;color:{TINTA};line-height:1.7">WHATSAPP (12) 99788-9748<br><span style="font-weight:400;font-size:21px">TEL. (12) 3833-2010 · 3833-1543 · @TROPICO_ACAI</span></div>
"""
js = f"""
    tl.fromTo("#f-hdr", {{ opacity: 0 }}, {{ opacity: 1, duration: 0.2 }}, 0.1);
    tl.fromTo("#f-logo", {{ opacity: 0, scale: 0.92 }}, {{ opacity: 1, scale: 1, duration: 0.45, ease: "power3.out" }}, 0.05);
    tl.fromTo("#f-tag", {{ opacity: 0, clipPath: "inset(0 100% 0 0)" }}, {{ opacity: 1, clipPath: "inset(0 0% 0 0)", duration: 0.9, ease: "power2.inOut" }}, 0.9);
    rise("#f-ct", 1.9);
"""
files["fim"] = scene("fim", D, body, js)

# ---------------------------------------------------------------- escrever cenas
os.makedirs("compositions", exist_ok=True)
for k, v in files.items():
    (ROOT / "compositions" / f"{k}.html").write_text(v, encoding="utf-8")

hosts = "\n".join(
    f'      <div id="{sid}" data-composition-id="{sid}" data-composition-src="compositions/{sid}.html" data-start="{a}" data-duration="{round(b-a,3)}" data-track-index="1" data-width="1080" data-height="1920" style="z-index:2"></div>'
    for sid, a, b in scenes)
# whoosh em cada corte, pop nos chips/selos, impacto no logo
sfx, takes = [], ["whoosh", "whoosh2"]
start = {s: a for s, a, _ in scenes}
for k, (sid, a, b) in enumerate(scenes[1:], 1):
    sfx.append(("impacto", a, 0.35) if sid == "fim" else (takes[k % 2], max(0, a - 0.12), 0.3))
for sid in ("acai", "polpas", "salgados", "cozinha"):
    sfx.append(("pop", start[sid] + 0.9, 0.25))
sfx += [("pop", start["gancho"] + 3.5, 0.25), ("pop", start["tigela"] + 0.95, 0.25)]
voice_html = "\n".join(
    f'      <audio id="voz-{sid}" class="clip" src="sons/voz/{sid}.wav" data-start="{round(a + V_LEAD, 3)}" data-duration="{VLEN[sid]}" data-track-index="8" data-volume="1"></audio>'
    for sid, a, _ in scenes)
sfx_html = "\n".join(
    f'      <audio id="sfx{j}" class="clip" src="sons/{f}.mp3" data-start="{round(st,3)}" data-duration="{dur(f"sons/{f}.mp3")}" data-track-index="7" data-volume="{vol}"></audio>'
    for j, (f, st, vol) in enumerate(sfx))

index = f"""<!doctype html>
<html lang="pt-BR" data-resolution="portrait">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=1080, height=1920" />
    <script src="assets/lib/gsap.min.js"></script>
    <style>
      * {{ margin: 0; padding: 0; box-sizing: border-box; }}
      html, body {{ margin: 0; width: 1080px; height: 1920px; overflow: hidden; background: #ECE3D3; }}
      #root {{ position: relative; width: 1080px; height: 1920px; }}
      #paper {{ position: absolute; left: 0; top: 0; width: 1080px; height: 1920px; object-fit: cover; z-index: 0; }}
    </style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="{TOTAL}" data-width="1080" data-height="1920">
      <img id="paper" class="clip" src="assets/img/paper.jpg" data-start="0" data-duration="{TOTAL}" data-track-index="0" />
{hosts}
      <audio id="bgm" class="clip" src="sons/trilha_corte.wav" data-start="0" data-duration="{TOTAL}" data-track-index="6" data-volume="BGM_VOL" data-fade-in="0.3" data-fade-out="1.5"></audio>
{sfx_html}
{voice_html}
    </div>
    <script>
      window.__timelines = window.__timelines || {{}};
      window.__timelines["main"] = gsap.timeline({{ paused: true }});
    </script>
  </body>
</html>
"""
BGM_VOL = 0.12  # trilha por baixo da voz
(ROOT / "index.html").write_text(index.replace("BGM_VOL", str(BGM_VOL)), encoding="utf-8")
json.dump({"total": TOTAL, "scenes": scenes}, open("timing.json", "w"), indent=1)
assert abs(TOTAL - sum(d for _, d in DUR)) < 0.01
print("TOTAL", TOTAL)
for s in scenes:
    print(s)
