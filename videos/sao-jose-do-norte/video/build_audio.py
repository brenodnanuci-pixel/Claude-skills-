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
    amb('drone_tenso', T('Só que essa areia'), T('A gente tá'), 0.18, 0.2, 0.6)
    amb('rio', T('E tem a água'), T('Até o prefeito'), 0.14, 0.5, 0.8)
    amb('drone_tenso', T('E não é a primeira') - 0.3, T('Mas São José'), 0.18, 1.0, 0.8)
    amb('multidao', T('Mas São José'), T('E em dois mil e vinte e cinco, o Quilombo'), 0.14, 0.5, 0.6)
    amb('relogio', T('Em dois mil e vinte e seis'), T('E o plano'), 0.22, 0.2, 0.5)
    amb('vento', t_tit, END, 0.12, 1.5, 2.0); amb('passaros', t_tit, END, 0.10, 1.5, 2.0)
    cache = {}
    for t, nm in sorted(SFX):
        if nm not in cache:
            a = aload(S_ / f'{nm}.mp3'); pk = float(np.abs(a).max()) or 1
            if nm in MAXLEN: a = a[:int(MAXLEN[nm] * SR)] * env([(0, 1), (MAXLEN[nm] - 0.4, 1), (MAXLEN[nm], 0)], int(MAXLEN[nm] * SR))[:len(a)]
            cache[nm] = (a, pk)
        a, pk = cache[nm]; place(mix, a, t - 0.03, 0.30 * LVL.get(nm, 0.3) / pk)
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

