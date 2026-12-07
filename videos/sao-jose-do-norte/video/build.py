# Monta o Reel "Um cantinho chamado São José do Norte" (mesmo pipeline do Serra do Cipó): fundos (vídeo/foto/mapa/janela de TV/arco) + elementos animados + SFX + trilha + narração.
# uso: python build.py                 -> vídeo final com som
#      python build.py t0 t1           -> prévia de um trecho (com som)
#      python build.py frames t1 t2..  -> jpgs de conferência (tmp/f_*.jpg) e prancha com a área segura
import json, re, sys, math, subprocess, pathlib, unicodedata, glob
import numpy as np, cv2

H = pathlib.Path(__file__).parent; R = H.parent; MI = R / 'midia'; AU = R / 'audio'
W, HH, FPS = 1080, 1920, 30
def bgr(h): h = h.lstrip('#'); return tuple(int(h[i:i + 2], 16) for i in (4, 2, 0))
CREME, VERDE, TERRA, MOST = bgr('FCEDD8'), bgr('143F21'), bgr('C04C1B'), bgr('F29E17')

# ---------------- tempos da narração ----------------
TOK = json.load(open(R / 'locucao' / 'palavras.json', encoding='utf8'))
def norm(w): w = unicodedata.normalize('NFKD', w.lower()); return re.sub(r'[^a-z0-9]', '', ''.join(c for c in w if not unicodedata.combining(c)))
NT = [norm(x['w']) for x in TOK]
def _find(ph, occ=1):
    ws = [norm(w) for w in ph.split()]; n = 0
    for i in range(len(NT) - len(ws) + 1):
        if NT[i:i + len(ws)] == ws:
            n += 1
            if n == occ: return i, i + len(ws) - 1
    raise KeyError(ph)
def T(ph, occ=1): return TOK[_find(ph, occ)[0]]['s']
def E(ph, occ=1): return TOK[_find(ph, occ)[1]]['e']
END = round(TOK[-1]['e'] + 1.6, 2)

def ease(x): x = min(max(x, 0.0), 1.0); return x * x * (3 - 2 * x)
def eout(x): x = min(max(x, 0.0), 1.0); return 1 - (1 - x) ** 3
def back(x): x = min(max(x, 0.0), 1.0); c = 1.9; return 1 + (c + 1) * (x - 1) ** 3 + c * (x - 1) ** 2

# ---------------- composição ----------------
def blend(fr, ov, x, y, a=1.0):
    if a <= 0.003: return
    h, w = ov.shape[:2]; x, y = int(round(x)), int(round(y))
    x0, y0, x1, y1 = max(x, 0), max(y, 0), min(x + w, W), min(y + h, HH)
    if x1 <= x0 or y1 <= y0: return
    o = ov[y0 - y:y1 - y, x0 - x:x1 - x]
    al = o[..., 3:4].astype(np.float32) * (a / 255.0)
    roi = fr[y0:y1, x0:x1]; roi[:] = (roi * (1 - al) + o[..., :3] * al).astype(np.uint8)

yy, xx = np.mgrid[0:HH, 0:W].astype(np.float32)
_r = np.sqrt(((xx - W / 2) / (W / 2)) ** 2 * 0.8 + ((yy - HH / 2) / (HH / 2)) ** 2)
VIG = (1 - 0.75 * np.clip(_r - 0.45, 0, 1) ** 1.6)[..., None].astype(np.float32)
GRAIN = [np.random.default_rng(i).normal(0, 7, (HH, W, 1)).astype(np.float32) for i in range(4)]
del yy, xx, _r

def grade(fr, g):
    """g: 'quente' (beleza), 'ameaca' (dessaturado + vinheta verde), 'tv' (neutro), None"""
    if g == 'quente':
        f = fr.astype(np.float32); f[..., 2] *= 1.04; f[..., 0] *= 0.95
        return np.clip(f, 0, 255).astype(np.uint8)
    if g == 'ameaca':
        gray = cv2.cvtColor(cv2.cvtColor(fr, cv2.COLOR_BGR2GRAY), cv2.COLOR_GRAY2BGR)
        f = cv2.addWeighted(fr, 0.55, gray, 0.45, 0).astype(np.float32) * VIG
        f = f * 0.88 + np.float32(VERDE) * 0.12
        return np.clip(f, 0, 255).astype(np.uint8)
    return fr

# ---------------- fundos ----------------
_dims = {}
def vdims(src):
    if src not in _dims:
        o = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=width,height:format=duration', '-of', 'json', str(src)], capture_output=True, text=True).stdout
        j = json.loads(o); _dims[src] = (j['streams'][0]['width'], j['streams'][0]['height'], float(j['format']['duration']))
    return _dims[src]
def vid(pat):
    fs = sorted(glob.glob(str(MI / pat)));  assert fs, pat; return pathlib.Path(fs[0])

class Pipe:
    """lê quadros de um vídeo já no tamanho (w,h) pedido; crop opcional em frações (x0,y0,x1,y1); 'cover' recorta para preencher"""
    def __init__(self, src, ss, w, h, crop=None, pan=None):
        self.src, self.ss, self.w, self.h, self.crop, self.pan = src, ss, w, h, crop, pan
    def open(self, dur):
        sw, sh, d = vdims(self.src); n = int(round(dur * FPS)) + 3
        k = max(1.0, (dur + 0.2) / max(d - self.ss - 0.1, 0.5))  # câmera lenta se o trecho for curto
        vf = [f'setpts={k:.4f}*PTS', 'fps=30'] if k > 1.01 else ['fps=30']
        if self.crop:
            x0, y0, x1, y1 = self.crop; vf.append(f'crop={int(sw * (x1 - x0)) // 2 * 2}:{int(sh * (y1 - y0)) // 2 * 2}:{int(sw * x0)}:{int(sh * y0)}')
            sw, sh = int(sw * (x1 - x0)) // 2 * 2, int(sh * (y1 - y0)) // 2 * 2
        if sw / sh > self.w / self.h + 0.01:  # mais largo: recorta laterais (com pan)
            cw = int(sh * self.w / self.h) // 2 * 2; p0, p1 = self.pan or (0.5, 0.5)
            vf.append(f"crop={cw}:{sh}:'({sw}-{cw})*({p0}+({p1 - p0})*min(t/{dur:.3f},1))':0")
        elif sw / sh < self.w / self.h - 0.01:
            ch = int(sw * self.h / self.w) // 2 * 2; vf.append(f'crop={sw}:{ch}:0:({sh}-{ch})/2')
        vf.append(f'scale={self.w}:{self.h}:flags=lanczos')
        self.p = subprocess.Popen(['ffmpeg', '-v', 'error', '-ss', f'{self.ss:.3f}', '-i', str(self.src), '-vf', ','.join(vf), '-frames:v', str(n),
                                   '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'], stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
        self.last = np.zeros((self.h, self.w, 3), np.uint8)
    def read(self):
        b = self.p.stdout.read(self.w * self.h * 3)
        if len(b) == self.w * self.h * 3: self.last = np.frombuffer(b, np.uint8).reshape(self.h, self.w, 3)
        return self.last
    def close(self):
        try: self.p.stdout.close(); self.p.kill()
        except Exception: pass

class V:  # vídeo em tela cheia com zoom lento
    def __init__(self, pat, ss=0.0, pan=None, kb=(1.0, 1.06), g=None, crop=None):
        self.src, self.ss, self.pan, self.kb, self.g, self.crop = vid(pat), ss, pan, kb, g, crop
    def open(self, t0, t1): self.t0, self.t1 = t0, t1; self.pp = Pipe(self.src, self.ss, W, HH, self.crop, self.pan); self.pp.open(t1 - t0)
    def frame(self, t):
        f = self.pp.read(); z = self.kb[0] + (self.kb[1] - self.kb[0]) * (t - self.t0) / max(self.t1 - self.t0, 0.01)
        if abs(z - 1) > 0.002:
            M = np.float32([[z, 0, W / 2 * (1 - z)], [0, z, HH / 2 * (1 - z)]]); f = cv2.warpAffine(f, M, (W, HH), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
        return grade(f, self.g)
    def close(self): self.pp.close()

_imgs = {}
def load_img(path):
    if path not in _imgs:
        im = cv2.imdecode(np.fromfile(str(path), np.uint8), cv2.IMREAD_COLOR)
        s = max(W / im.shape[1], HH / im.shape[0]) * 1.6
        if s < 1: im = cv2.resize(im, None, fx=s, fy=s, interpolation=cv2.INTER_AREA)
        _imgs[path] = im
    return _imgs[path]

class S:  # foto/mapa com movimento de câmera. kf: [(t_rel, zoom, cx, cy)] em coordenadas 1080x1920 da imagem "coberta"
    def __init__(self, path, kf=None, g=None, dim=0.0):
        self.path, self.kf0, self.g, self.dim = pathlib.Path(path), kf, g, dim
    def open(self, t0, t1):
        self.img = load_img(self.path); ih, iw = self.img.shape[:2]; self.k = max(W / iw, HH / ih); self.dw, self.dh = iw * self.k, ih * self.k
        self.t0 = t0; d = t1 - t0
        self.kf = self.kf0(d) if callable(self.kf0) else (self.kf0 or [(0, 1.0, self.dw / 2, self.dh / 2), (d, 1.07, self.dw / 2, self.dh / 2)])
    def frame(self, t):
        tr = t - self.t0; kf = self.kf; z, cx, cy = kf[-1][1:]
        if tr <= kf[0][0]: z, cx, cy = kf[0][1:]
        for a, b in zip(kf, kf[1:]):
            if a[0] <= tr <= b[0]: e = ease((tr - a[0]) / (b[0] - a[0])); z, cx, cy = (a[i] + (b[i] - a[i]) * e for i in (1, 2, 3)); break
        cx = min(max(cx, W / 2 / z), self.dw - W / 2 / z); cy = min(max(cy, HH / 2 / z), self.dh - HH / 2 / z)
        M = np.float32([[self.k * z, 0, W / 2 - cx * z], [0, self.k * z, HH / 2 - cy * z]])
        f = cv2.warpAffine(self.img, M, (W, HH), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
        if self.dim: f = cv2.addWeighted(f, 1 - self.dim, np.full_like(f, VERDE), self.dim, 0)
        return grade(f, self.g)
    def close(self): pass

class Solid:
    def __init__(self, c, under=None, a=0.0): self.c, self.under, self.a = c, under, a
    def open(self, t0, t1):
        if self.under: self.under.open(t0, t1)
    def frame(self, t):
        f = np.empty((HH, W, 3), np.uint8); f[:] = self.c
        if self.under: f = cv2.addWeighted(self.under.frame(t), self.a, f, 1 - self.a, 0)
        return f
    def close(self):
        if self.under: self.under.close()

def rrect_mask(w, h, r):
    m = np.zeros((h, w), np.uint8); r = int(min(r, w // 2, h // 2))
    cv2.rectangle(m, (r, 0), (w - r - 1, h - 1), 255, -1); cv2.rectangle(m, (0, r), (w - 1, h - r - 1), 255, -1)
    for cx, cy in ((r, r), (w - r - 1, r), (r, h - r - 1), (w - r - 1, h - r - 1)): cv2.circle(m, (cx, cy), r, 255, -1, cv2.LINE_AA)
    return m

class TV:
    """janela de reportagem: vídeo nítido numa moldura creme arredondada sobre o próprio vídeo desfocado (tarja da emissora fica visível)"""
    def __init__(self, pat, ss, box_w=880, top=320, crop=None, g='tv'):
        self.src, self.ss, self.bw, self.top, self.crop, self.g = vid(pat), ss, box_w, top, crop, g
    def open(self, t0, t1):
        sw, sh, _ = vdims(self.src)
        if self.crop: sw, sh = sw * (self.crop[2] - self.crop[0]), sh * (self.crop[3] - self.crop[1])
        self.w = self.bw // 2 * 2; self.h = int(self.bw * sh / sw) // 2 * 2
        if self.h > 1100: self.h = 1100; self.w = int(1100 * sw / sh) // 2 * 2
        self.x = (W - self.w) // 2; self.t0, self.t1 = t0, t1
        self.pp = Pipe(self.src, self.ss, self.w, self.h, self.crop); self.pp.open(t1 - t0)
        self.mask = (rrect_mask(self.w, self.h, 26).astype(np.float32) / 255)[..., None]
        self.frame_m = rrect_mask(self.w + 20, self.h + 20, 34)
    def frame(self, t):
        f = self.pp.read()
        small = cv2.resize(f, (108, int(108 * self.h / self.w) or 1), interpolation=cv2.INTER_AREA)
        s = max(W / small.shape[1], HH / small.shape[0]); bg = cv2.resize(small, None, fx=s, fy=s, interpolation=cv2.INTER_LINEAR)
        oy, ox = (bg.shape[0] - HH) // 2, (bg.shape[1] - W) // 2; bg = cv2.GaussianBlur(bg[oy:oy + HH, ox:ox + W], (0, 0), 6)
        bg = cv2.addWeighted(bg, 0.45, np.full_like(bg, VERDE), 0.55, 0)
        tr = t - self.t0; a = eout(tr / 0.35); sc = 0.92 + 0.08 * a; yo = self.top + 40 * (1 - a)
        fm = np.zeros((self.h + 20, self.w + 20, 4), np.uint8); fm[..., :3] = CREME; fm[..., 3] = self.frame_m
        win = (f * self.mask + np.float32(CREME) * (1 - self.mask)).astype(np.uint8); fm[10:-10, 10:-10, :3] = win
        if abs(sc - 1) > 0.002: fm = cv2.resize(fm, None, fx=sc, fy=sc, interpolation=cv2.INTER_LINEAR)
        sh_ = np.zeros_like(fm); sh_[..., 3] = (fm[..., 3] * 0.35).astype(np.uint8)
        cx = (W - fm.shape[1]) / 2; blend(bg, cv2.GaussianBlur(sh_, (0, 0), 14), cx, yo + 18, a); blend(bg, fm, cx, yo, a)
        return bg
    def close(self): self.pp.close()

class Arco:
    """o arco do logo como janela: caixa (x,y,w,h) animada; rad=1 vira arco (topo semicircular), 0 = retângulo. fora do arco: creme"""
    def __init__(self, inner, kf, bg=CREME, borda=TERRA, bw=22):
        self.inner, self.kf0, self.bg, self.borda, self.bw = inner, kf, bg, borda, bw
    def open(self, t0, t1): self.inner.open(t0, t1); self.t0 = t0; self.kf = self.kf0
    def box(self, tr):
        kf = self.kf; v = kf[-1][1:]
        if tr <= kf[0][0]: v = kf[0][1:]
        for a, b in zip(kf, kf[1:]):
            if a[0] <= tr <= b[0]: e = ease((tr - a[0]) / (b[0] - a[0])); v = tuple(a[i] + (b[i] - a[i]) * e for i in range(1, 6)); break
        return v
    def frame(self, t):
        f = self.inner.frame(t); x, y, w, h, rad = self.box(t - self.t0)
        if w >= W - 1 and h >= HH - 1 and rad < 0.01: return f
        out = np.empty_like(f); out[:] = self.bg
        x, y, w, h = int(x), int(y), int(w), int(h); r = int(rad * w / 2)
        def shape(x, y, w, h, r):
            m = np.zeros((HH, W), np.uint8); r = min(r, w // 2)
            cv2.rectangle(m, (x, y + r), (x + w, y + h), 255, -1); cv2.rectangle(m, (x + r, y), (x + w - r, y + r), 255, -1)
            cv2.circle(m, (x + r, y + r), r, 255, -1, cv2.LINE_AA); cv2.circle(m, (x + w - r, y + r), r, 255, -1, cv2.LINE_AA); return m
        bwid = int(self.bw * min(1, rad * 3 + 0.0))
        mo = shape(x - bwid, y - bwid, w + 2 * bwid, h + 2 * bwid, r + bwid).astype(np.float32)[..., None] / 255
        mi = shape(x, y, w, h, r).astype(np.float32)[..., None] / 255
        s = max(w / W, h / HH); img = cv2.resize(f, (int(W * s) + 2, int(HH * s) + 2), interpolation=cv2.INTER_AREA)
        ox, oy = (img.shape[1] - w) // 2, (img.shape[0] - h) // 2
        canvas = np.zeros_like(f); x0, y0 = max(x, 0), max(y, 0); x1, y1 = min(x + w, W), min(y + h, HH)
        canvas[y0:y1, x0:x1] = img[oy + (y0 - y):oy + (y1 - y), ox + (x0 - x):ox + (x1 - x)]
        out = out * (1 - mo) + np.float32(self.borda) * mo
        out = out * (1 - mi) + canvas * mi
        return out.astype(np.uint8)
    def close(self): self.inner.close()

FULL = (0, 0, W, HH, 0.0); ARCO = (215, 300, 650, 760, 1.0); ARCO_FIM = (240, 330, 600, 700, 1.0)

# ---------------- elementos animados ----------------
_el = {}
def el(name):
    if name not in _el:
        im = cv2.imdecode(np.fromfile(str(H / 'el' / f'{name}.png'), np.uint8), cv2.IMREAD_UNCHANGED)
        ys, xs = np.nonzero(im[..., 3] > 0)
        _el[name] = (im[ys.min():ys.max() + 1, xs.min():xs.max() + 1].copy(), int(xs.min()), int(ys.min()))
    return _el[name]

ANIM_SFX = {'rise': 'whoosh_curto', 'pop': 'pop', 'stamp': 'carimbo2', 'slam': 'impacto_grave', 'wipe': 'marcador', 'drop': 'ping',
            'slide': 'papel_desliza', 'title': 'whoosh_medio', 'fade': None, 'none': None, 'zoom': 'whoosh_grave'}
EV, SFX, SHAKE, FLASH = [], [], [], []
def ev(name, t0, t1, anim='rise', sfx='auto', fo=0.22):
    EV.append(dict(n=name, t0=t0, t1=t1, a=anim, fo=fo))
    s = ANIM_SFX.get(anim) if sfx == 'auto' else sfx
    if s: SFX.append((t0, s))

def draw_ev(fr, e, t):
    img, ox, oy = el(e['n']); tr = t - e['t0']; a = 1.0; dx = dy = 0.0; sc = 1.0; rot = 0.0; wipe = 1.0; an = e['a']
    if an == 'rise': k = eout(tr / 0.4); a = k; dy = 46 * (1 - k)
    elif an == 'title': k = eout(tr / 0.55); a = k; dy = 30 * (1 - k); sc = 0.96 + 0.04 * k
    elif an == 'fade': a = ease(tr / 0.4)
    elif an == 'pop': sc = back(tr / 0.32); a = min(1, tr / 0.08)
    elif an == 'slam': k = eout(tr / 0.22); sc = 1.25 - 0.25 * k; a = min(1, tr / 0.06)
    elif an == 'stamp': k = eout(tr / 0.16); sc = 1.6 - 0.6 * k; a = min(1, tr / 0.05); dx = (3 * math.sin(tr * 90) * max(0, 1 - tr / 0.35)) if tr > 0.16 else 0
    elif an == 'drop': k = back(tr / 0.4); dy = -80 * (1 - k); a = min(1, tr / 0.1)
    elif an == 'slide': k = eout(tr / 0.6); dy = 900 * (1 - k); rot = 3 * (1 - k)
    elif an == 'wipe': wipe = ease(tr / 0.55)
    elif an == 'zoom': k = eout(tr / 0.5); sc = 0.85 + 0.15 * k; a = k
    a *= max(0.0, min(1.0, (e['t1'] - t) / e['fo'])) if e['fo'] else 1.0
    if a <= 0.003: return
    if wipe < 1:
        img = img.copy(); cut = int(img.shape[1] * wipe); img[:, cut:, 3] = 0
    if abs(sc - 1) < 0.003 and abs(rot) < 0.01:
        blend(fr, img, ox + dx, oy + dy, a); return
    h, w = img.shape[:2]; cx, cy = ox + w / 2 + dx, oy + h / 2 + dy
    M = cv2.getRotationMatrix2D((w / 2, h / 2), rot, sc); M[0, 2] += cx - w / 2; M[1, 2] += cy - h / 2
    pts = np.float32([[0, 0, 1], [w, 0, 1], [0, h, 1], [w, h, 1]]) @ M.T
    x0, y0 = max(int(pts[:, 0].min()) - 2, 0), max(int(pts[:, 1].min()) - 2, 0); x1, y1 = min(int(pts[:, 0].max()) + 3, W), min(int(pts[:, 1].max()) + 3, HH)
    if x1 <= x0 or y1 <= y0: return
    M[0, 2] -= x0; M[1, 2] -= y0
    wp = cv2.warpAffine(img, M, (x1 - x0, y1 - y0), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=(0, 0, 0, 0))
    blend(fr, wp, x0, y0, a)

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

# ---------------- render ----------------
def render(out, t_a=0.0, t_b=END):
    shots = [(s, SHOTS[i + 1][0] if i + 1 < len(SHOTS) else END, sh) for i, (s, sh) in enumerate(SHOTS)]
    enc = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{HH}', '-r', str(FPS), '-i', '-',
                            '-c:v', 'libx264', '-preset', 'medium', '-crf', '18', '-pix_fmt', 'yuv420p', str(out)], stdin=subprocess.PIPE)
    cur = None; n0 = int(round(t_a * FPS)); n1 = max(n0 + 1, int(round(t_b * FPS)))
    for n in range(n0, n1):
        t = n / FPS
        idx = max(i for i, s in enumerate(shots) if s[0] <= t + 1e-6)
        if cur != idx:
            if cur is not None: shots[cur][2].close()
            s0, s1, sh = shots[idx]; sh.open(s0, s1); cur = idx
            for _ in range(int((t - s0) * FPS)): sh.frame(s0)  # prévia que começa no meio do plano
        fr = np.ascontiguousarray(shots[cur][2].frame(t))
        for e in EV:
            if e['t0'] <= t <= e['t1']: draw_ev(fr, e, t)
        for ts, d in SHAKE:
            if ts <= t <= ts + d:
                k = 1 - (t - ts) / d; M = np.float32([[1, 0, 14 * k * math.sin(t * 95)], [0, 1, 10 * k * math.cos(t * 77)]])
                fr = cv2.warpAffine(fr, M, (W, HH), borderMode=cv2.BORDER_REFLECT)
        for ts in FLASH:
            if ts <= t <= ts + 0.25: fr = cv2.addWeighted(fr, 1.0, np.full_like(fr, CREME), 0.55 * (1 - (t - ts) / 0.25), 0)
        if t > END - 0.6: k = ease((t - END + 0.6) / 0.6); fr = cv2.addWeighted(fr, 1 - k, np.full_like(fr, CREME), k, 0)
        fr = np.clip(fr.astype(np.float32) + GRAIN[n % 4], 0, 255).astype(np.uint8)
        enc.stdin.write(fr.tobytes())
        if n % 150 == 0: print(f'{t:6.1f}s', flush=True)
    shots[cur][2].close(); enc.stdin.close(); enc.wait()

# ---------------- áudio ----------------
SR = 48000

def aload(f):
    b = subprocess.run(['ffmpeg', '-v', 'error', '-i', str(f), '-ac', '2', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True).stdout
    return np.frombuffer(b, np.float32).reshape(-1, 2).copy()
def env(points, n): ts = np.arange(n) / SR; xs, ys = zip(*points); return np.interp(ts, xs, ys).astype(np.float32)[:, None]
def place(mix, a, t, gain=1.0):
    i = int(t * SR)
    if i < 0: a, i = a[-i:], 0
    j = min(len(mix), i + len(a)); mix[i:j] += a[:j - i] * gain
def loop_to(a, n): return np.tile(a, (n // len(a) + 1, 1))[:n]
def rms(a): return float(np.sqrt((a[np.abs(a) > 0.005] ** 2).mean()))
LVL = {'whoosh_curto': .30, 'whoosh_swipe': .28, 'whoosh_medio': .30, 'whoosh_grave': .40, 'whoosh_boom': .50, 'rasgo_papel': .45, 'rasgo_papel2': .45,
       'impacto_grave': .62, 'kick': .55, 'pop': .35, 'pop2': .30, 'pop3': .35, 'carimbo': .55, 'carimbo2': .50, 'explosao': .85, 'ping': .30, 'ping2': .25,
       'trena': .35, 'obturador': .40, 'marcador': .35, 'sublinhado': .40, 'papel_desliza': .40, 'maquina_escrever': .25, 'ding': .30, 'riser': .40,
       'rio_perto': .22, 'tic': .3}
MAXLEN = {'rio_perto': 2.5, 'maquina_escrever': 1.6, 'explosao': 3.5, 'marcador': 1.2, 'riser': 2.2}

def mix_audio(out):
    S_ = AU / 'sfx'; N = int(END * SR); mix = np.zeros((N, 2), np.float32)
    narr = aload(R / 'locucao' / 'narracao.mp3'); place(mix, narr, 0.0); nr = rms(narr)
    # duck da trilha sob a voz
    blk = SR // 10; nb = len(narr) // blk; v = np.abs(narr[:nb * blk, 0]).reshape(nb, blk).mean(1); v = np.convolve(v, np.ones(4) / 4, 'same')
    duck = np.interp(np.arange(N) / SR, (np.arange(nb) + 0.5) / 10, 1 - 0.35 * np.clip(v / (nr * 0.6), 0, 1), right=1.0).astype(np.float32)[:, None]
    # trilha 1 (piano grave) por baixo de tudo; some no "só que" da reviravolta; trilha 2 (esperança) entra na frase final
    m1 = aload(AU / 'trilha' / 'forgotten_promise.mp3'); g1 = nr * 0.32 / rms(m1)
    t_soq, t_tit = T('Só que a Justiça'), T('Titânio se tira')
    e1 = env([(0, g1 * 0.7), (8, g1 * 0.7), (T('Só que essa areia'), g1), (t_soq - 0.6, g1), (t_soq + 0.4, g1 * 0.25), (T('E o plano'), g1 * 0.6),
              (t_tit - 0.8, g1 * 0.6), (t_tit + 0.6, 0), (END, 0)], N)
    mus = np.zeros_like(mix); place(mus, loop_to(m1, N), 0.0); mus *= e1
    m2 = aload(AU / 'trilha' / 'heart_strings.mp3'); g2 = nr * 0.36 / rms(m2); t_m = t_tit - 1.0
    seg = m2[int(8 * SR):]; e2 = env([(0, 0), (t_m, 0), (t_m + 1.5, g2), (END - 2.5, g2 * 1.15), (END, 0)], N)
    m2b = np.zeros_like(mix); place(m2b, seg, t_m); mus += m2b * e2
    mus *= duck; mix += mus
    def amb(name, t0, t1, lvl, fi=0.8, fo=1.2):
        a = aload(S_ / f'{name}.mp3'); n = int((t1 - t0) * SR); seg = loop_to(a, n) * (nr * lvl / rms(a))
        place(mix, seg * env([(0, 0), (fi, 1), (t1 - t0 - fo, 1), (t1 - t0, 0)], n), t0)
    amb('vento', 0, T('Só que essa areia') - 0.2, 0.16, 0.5, 0.6); amb('passaros', 0, T('Só que essa areia') - 0.2, 0.12, 0.5, 0.6)
    cache = {}
    KEEP = ('whoosh', 'impacto', 'rasgo', 'kick')  # Breno: SFX só impacto e whoosh, mais baixos
    for t, nm in sorted(SFX):
        if not nm.startswith(KEEP): continue
        if nm not in cache:
            a = aload(S_ / f'{nm}.mp3'); pk = float(np.abs(a).max()) or 1
            if nm in MAXLEN: a = a[:int(MAXLEN[nm] * SR)] * env([(0, 1), (MAXLEN[nm] - 0.4, 1), (MAXLEN[nm], 0)], int(MAXLEN[nm] * SR))[:len(a)]
            cache[nm] = (a, pk)
        a, pk = cache[nm]; place(mix, a, t - 0.03, 0.18 * LVL.get(nm, 0.3) / pk)
    mix *= env([(0, 1), (END - 0.8, 1), (END, 0)], N)
    tmp = H / 'tmp' / 'mix.f32'; mix.astype(np.float32).tofile(tmp)
    meas = subprocess.run(['ffmpeg', '-v', 'info', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', str(tmp), '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json', '-f', 'null', '-'],
                          capture_output=True, text=True).stderr
    j = json.loads(meas[meas.rfind('{'):meas.rfind('}') + 1])
    af = (f"loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={j['input_i']}:measured_TP={j['input_tp']}:measured_LRA={j['input_lra']}"
          f":measured_thresh={j['input_thresh']}:offset={j['target_offset']}:linear=true")
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', str(tmp), '-af', af, '-ar', str(SR), '-c:a', 'pcm_s16le', str(out)], check=True)
    # stems (mesmo ganho): narração, trilha, sfx
    gain = 10 ** ((-14 - float(j['input_i'])) / 20); (H / 'stems').mkdir(exist_ok=True)
    narr_t = np.zeros_like(mix); place(narr_t, narr, 0.0)
    for a, nm in ((narr_t, '3_narracao'), (mus, '2_trilha'), (mix - narr_t - mus, '1_sfx')):
        f = H / 'tmp' / 'stem.f32'; (a * gain).astype(np.float32).tofile(f)
        subprocess.run(['ffmpeg', '-y', '-v', 'error', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', str(f), '-c:a', 'libmp3lame', '-b:a', '320k', str(H / 'stems' / f'{nm}.mp3')], check=True)
    print('audio', j['input_i'], '-> -14 LUFS')

if __name__ == '__main__':
    (H / 'tmp').mkdir(exist_ok=True)
    if len(sys.argv) > 2 and sys.argv[1] == 'frames':
        outs = []
        for ts in map(float, sys.argv[2:]):
            render(H / 'tmp' / 'one.mp4', ts, ts + 1 / FPS); o = H / 'tmp' / f'f_{ts:06.2f}.jpg'
            subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', str(H / 'tmp' / 'one.mp4'), '-frames:v', '1', str(o)]); outs.append(str(o))
        subprocess.run([sys.executable, str(R / 'design' / 'safezone.py'), str(H / 'tmp' / '_frames_guia.jpg')] + outs)
        print('ok'); sys.exit()
    t_a, t_b = (float(sys.argv[1]), float(sys.argv[2])) if len(sys.argv) > 2 else (0.0, END)
    full = t_a == 0 and t_b == END
    vidf, aud = H / 'tmp' / 'video.mp4', H / 'tmp' / 'mix.wav'
    if full or not aud.exists() or '--audio' in sys.argv: mix_audio(aud)
    render(vidf, t_a, t_b)
    final = H / ('sao_jose_do_norte_final.mp4' if full else 'tmp/previa.mp4')
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', str(vidf), '-ss', str(t_a), '-t', str(t_b - t_a), '-i', str(aud), '-map', '0:v', '-map', '1:a',
                    '-c:v', 'copy', '-c:a', 'aac', '-b:a', '256k', '-movflags', '+faststart', '-shortest', str(final)], check=True)
    print('ok', final)
