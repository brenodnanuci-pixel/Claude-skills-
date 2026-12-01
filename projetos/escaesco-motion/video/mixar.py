"""Mix voice-over + SFX from video/filme.json and mux with the rendered picture.

Usage: python3 video/mixar.py [--vo-dir DIR]   (default DIR: video/audio/vo)
Output: video/saida/audio.wav and video/saida/escaesco-a-fita.mp4
No music by design: voice + sound effects only.
"""
import json
import re
import subprocess
import sys
from pathlib import Path

import numpy as np

DIR = Path(__file__).resolve().parent
RAIZ = DIR.parent
SR = 48000
F = json.loads((DIR / "filme.json").read_text())
vo_dir = Path(sys.argv[sys.argv.index("--vo-dir") + 1]) if "--vo-dir" in sys.argv else DIR / "audio" / "vo"


def decode(path, ini=None, fim=None, filtros=None):
    af = []
    if ini is not None:
        af.append(f"atrim={ini}:{fim},asetpts=PTS-STARTPTS")
    if filtros:
        af.append(filtros)
    cmd = ["ffmpeg", "-v", "error", "-i", str(path)] + (["-af", ",".join(af)] if af else []) + ["-ac", "1", "-ar", str(SR), "-f", "f32le", "-"]
    return np.frombuffer(subprocess.run(cmd, capture_output=True, check=True).stdout, np.float32).copy()


def fades(x, fi=0.004, fo=0.03):
    n1, n2 = int(fi * SR), int(fo * SR)
    if len(x) > n1 + n2:
        x[:n1] *= np.linspace(0, 1, n1); x[-n2:] *= np.linspace(1, 0, n2)
    return x


ini = {}
t = 0.0
for c in F["cenas"]:
    ini[c["id"]] = t; t += c["dur"]
total = t + 0.5
vo = np.zeros(int(total * SR), np.float32)
fx = np.zeros_like(vo)


def soma(buf, x, t0, ganho=1.0):
    a = int(round(t0 * SR))
    if a < 0:
        x, a = x[-a:], 0
    b = min(len(buf), a + len(x))
    buf[a:b] += x[: b - a] * ganho


# voice: light cleanup, consistent level per line
for c in F["cenas"]:
    p = vo_dir / c["vo"]["arquivo"]
    x = decode(p, filtros="highpass=f=60,lowpass=f=14000,acompressor=threshold=-22dB:ratio=2.5:attack=8:release=120:makeup=2")
    x = x / (np.sqrt(np.mean(x[np.abs(x) > 0.01] ** 2)) + 1e-9) * 0.12  # equal loudness per line
    soma(vo, fades(x, 0.01, 0.06), ini[c["id"]] + c["vo"]["em"])

# sound effects
lib = F["sfx_biblioteca"]
cache = {}
for ev in F["sfx"]:
    c = next(x for x in F["cenas"] if x["id"] == ev["cena"])
    em = ev["em"]
    if isinstance(em, str):
        m = re.fullmatch(r"@(s\d\d[a-z]|fim)([+-][\d.]+)?", em)
        base = c["dur"] if m.group(1) == "fim" else F["cues"][m.group(1)]
        em = base + float(m.group(2) or 0)
    s = lib[ev["som"]]
    if ev["som"] not in cache:
        x = decode(RAIZ / "assets" / "sfx" / "brutos" / s["arquivo"], s["ini"], s["fim"])
        pico = np.max(np.abs(x)) + 1e-9
        cache[ev["som"]] = fades(x / pico * 0.5)  # peak-normalise, then library gain
    soma(fx, cache[ev["som"]], ini[c["id"]] + em, 10 ** ((s["db"] + ev.get("db", 0) - 8) / 20))

# ducking: SFX dip 4 dB under the voice
env = np.convolve(np.abs(vo), np.ones(2400) / 2400, mode="same")
duck = np.where(env > 0.01, 10 ** (-4 / 20), 1.0).astype(np.float32)
duck = np.convolve(duck, np.ones(4800) / 4800, mode="same")
mix = vo + fx * duck
mix = np.tanh(mix * 1.2) / 1.2  # soft safety clip
if "--sem-voz" in sys.argv:
    # same SFX, same ducking and same level as the full mix: only the voice is removed
    import json as _j
    medida = subprocess.run(["ffmpeg", "-hide_banner", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", "-af",
                             "loudnorm=I=-14:TP=-1.5:LRA=9:print_format=json", "-f", "null", "-"],
                            input=mix.astype(np.float32).tobytes(), capture_output=True).stderr.decode()
    li = float(_j.loads(medida[medida.rindex("{"):])["input_i"])
    sfx = np.tanh(fx * duck * 1.2) / 1.2 * 10 ** ((-14 - li) / 20)
    out = DIR / "saida"
    np.stack([sfx, sfx], 1).astype(np.float32).tofile(out / "sfx.f32")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", str(out / "sfx.f32"),
                    "-af", "alimiter=limit=0.84", str(out / "audio-sem-voz.wav")], check=True)
    (out / "sfx.f32").unlink()
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(out / "escaesco-a-fita.mp4"), "-i", str(out / "audio-sem-voz.wav"),
                    "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "256k", "-shortest",
                    "-movflags", "+faststart", str(out / "escaesco-a-fita-sem-narracao.mp4")], check=True)
    print("ok sem voz, ganho", round(-14 - li, 2), "dB")
    sys.exit(0)
out = DIR / "saida"
out.mkdir(exist_ok=True)
bruto = out / "audio-bruto.f32"
mix.astype(np.float32).tofile(bruto)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", str(bruto),
                "-af", "loudnorm=I=-14:TP=-1.5:LRA=9", "-ar", str(SR), "-ac", "2", str(out / "audio.wav")], check=True)
bruto.unlink()
video = out / "filme-sem-audio.mp4"
if video.exists():
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(video), "-i", str(out / "audio.wav"), "-c:v", "copy",
                    "-c:a", "aac", "-b:a", "256k", "-shortest", "-movflags", "+faststart", str(out / "escaesco-a-fita.mp4")], check=True)
print("ok", round(total, 2), "s")
