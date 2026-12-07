# Base visual "Um Cantinho Chamado" (mesmo CSS do Serra do Cipó) + render HTML -> PNG via Chromium (render.js).
import pathlib, subprocess, json, tempfile
D = pathlib.Path(__file__).parent; R = D.parent
CSS = """
@font-face{font-family:F;src:url('fonts/Fredoka-500.woff2');font-weight:500}
@font-face{font-family:F;src:url('fonts/Fredoka-600.woff2');font-weight:600}
@font-face{font-family:F;src:url('fonts/Fredoka-700.woff2');font-weight:700}
@font-face{font-family:H;src:url('fonts/Caveat.woff2')}
@font-face{font-family:B;src:url('fonts/Montserrat-SemiBold.woff2')}
@font-face{font-family:BX;src:url('fonts/Montserrat-ExtraBold.woff2')}
@font-face{font-family:MO;src:url('fonts/IBMPlexMono-Medium.woff2')}
:root{--creme:#FCEDD8;--verde:#143F21;--terra:#C04C1B;--most:#F29E17;--agua:#4E8FA3}
*{margin:0;padding:0;box-sizing:border-box}
body{width:1080px;height:1920px;overflow:hidden;background:var(--creme);font-family:B;color:var(--verde);position:relative}
.grao{position:absolute;inset:0;pointer-events:none;opacity:.10;mix-blend-mode:multiply;
 background-image:url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='300' height='300'%3E%3Cfilter id='n'%3E%3CfeTurbulence type='fractalNoise' baseFrequency='.85' numOctaves='3'/%3E%3C/filter%3E%3Crect width='300' height='300' filter='url(%23n)'/%3E%3C/svg%3E")}
.full{position:absolute;inset:0;background-size:cover;background-position:center}
.t{font-family:F;font-weight:700;text-transform:uppercase;line-height:.95;letter-spacing:.5px}
.arco{position:absolute;border-radius:999px 999px 0 0;overflow:hidden;background-size:cover;background-position:center;border:22px solid var(--terra)}
.chip{display:inline-block;font-family:F;font-weight:600;font-size:36px;padding:14px 30px;border-radius:999px;background:var(--creme);color:var(--verde);box-shadow:0 8px 24px #143F2140}
.card{position:absolute;background:var(--creme);border-radius:28px;padding:34px 40px;box-shadow:0 14px 40px #143F2155}
.mao{font-family:H;color:var(--terra);font-size:64px;line-height:1}
.marca{position:absolute;left:475px;top:70px;width:130px;height:130px;border-radius:50%;background:var(--creme) url(logo.png) center/96% no-repeat;box-shadow:0 6px 18px #143F2140}
"""
L, W = 140, 800
def bloco(top, html): return f'<div style="position:absolute;left:{L}px;width:{W}px;top:{top}px">{html}</div>'

def card_num(i, ic, n, tx, c, r, y0=380, dy=275):
    return bloco(y0 + i * dy, f'<div class="card" style="position:static;display:flex;align-items:center;gap:32px;padding:26px 34px;transform:rotate({r}deg)">'
                 f'<div style="flex:none;width:150px;height:150px;border-radius:50%;background:{c};display:flex;align-items:center;justify-content:center;font-size:80px">{ic}</div>'
                 f'<div><div class="t" style="font-size:84px;color:{c}">{n}</div><div style="font-family:F;font-weight:600;font-size:36px;line-height:1.1">{tx}</div></div></div>')

def carimbo(y, r, c, a, b, size=108):
    return bloco(y, f'<div style="text-align:center"><div style="display:inline-block;transform:rotate({r}deg);border:12px solid {c};border-radius:22px;padding:6px 36px;color:{c};background:#143F2160" class="t">'
                    f'<div style="font-size:38px">{a}</div><div style="font-size:{size}px">{b}</div></div></div>')

def render_many(items, transparent=False, base=None):
    """items: [(html_path, png_path)]"""
    jobs = [dict(html=str(h), png=str(p), transparent=transparent) for h, p in items]
    f = pathlib.Path(tempfile.mktemp(suffix='.json')); f.write_text(json.dumps(jobs))
    subprocess.run(['node', str(R / 'render.js'), str(f)], check=True, cwd=str(R))
