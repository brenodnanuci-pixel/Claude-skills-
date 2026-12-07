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

