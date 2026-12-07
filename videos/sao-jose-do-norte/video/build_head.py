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

