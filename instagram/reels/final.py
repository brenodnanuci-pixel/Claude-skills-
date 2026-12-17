"""Final kinetic-type Reels: words pop in on the voice, colour block per beat, hook card, progress bar."""
import subprocess, sys, textwrap
from PIL import Image, ImageDraw, ImageFont
from scenes import R
F = "/usr/share/fonts/opentype/inter/"
BIG = ImageFont.truetype(F + "Inter-Black.otf", 92); TAG = ImageFont.truetype(F + "Inter-ExtraBold.otf", 46)
SM = ImageFont.truetype(F + "Inter-Bold.otf", 34)
PAL = [("#111111", "#ffffff", "#ffd23f"), ("#ffd23f", "#111111", "#111111"), ("#1b2a3a", "#ffffff", "#ffd23f")]
FPS, W, H = 30, 1080, 1920

def word_times(beats, dur):
    """Word appear times: spread each beat's words over its first 80% by character length.
    shortcut: estimated, not the exact TTS word stamps; upgrade by storing ElevenLabs words json."""
    out = []
    for i, (t, text, _) in enumerate(beats):
        end = beats[i + 1][0] if i + 1 < len(beats) else dur
        ws = text.split(); tot = sum(len(w) + 1 for w in ws); acc = 0; times = []
        for w in ws:
            times.append(t + (end - t) * 0.8 * acc / tot); acc += len(w) + 1
        out.append((t, end, ws, times))
    return out

def draw(n, hook, wt, i, now, dur):
    t0, end, ws, times = wt[i]; bg, fg, acc = PAL[i % 3]
    im = Image.new("RGB", (W, H), bg); d = ImageDraw.Draw(im)
    if i == 0:
        d.rounded_rectangle((70, 300, 70 + TAG.getlength(hook) + 60, 400), 20, fill="#ffd23f" if bg != "#ffd23f" else "#111111")
        d.text((100, 322), hook, font=TAG, fill="#111111" if bg != "#ffd23f" else "#ffd23f")
    lines = textwrap.wrap(" ".join(ws), 14); k = 0
    y = 1330 - len(lines) * 110
    for ln in lines:
        x = 80
        for w in ln.split():
            age = now - times[k]; k += 1
            if age >= 0:
                s = min(1.0, 0.6 + age * 4)  # quick pop-in
                f = BIG if s >= 1 else ImageFont.truetype(F + "Inter-Black.otf", int(92 * s))
                col = acc if any(c.isdigit() for c in w) or w.isupper() and len(w) > 2 else fg
                d.text((x, y + (92 - f.size) // 2), w, font=f, fill=col)
            x += BIG.getlength(w + " ")
        y += 110
    d.rectangle((0, H - 14, int(W * now / dur), H), fill=acc if bg != acc else fg)
    return im

def build(n):
    hook, beats = R[n]; a = f"audio/r{n}.mp3"
    dur = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", a])) + 0.4
    wt = word_times(beats, dur)
    p = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
                          "-i", "-", "-i", a, "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "20", "-c:a", "aac", "-b:a", "192k",
                          "-af", "apad", "-t", f"{dur:.2f}", f"reel{n}_final.mp4"], stdin=subprocess.PIPE)
    for fr in range(int(dur * FPS)):
        now = fr / FPS; i = max(j for j, b in enumerate(wt) if b[0] <= now)
        p.stdin.write(draw(n, hook, wt, i, now, dur).tobytes())
    p.stdin.close(); assert p.wait() == 0

assert word_times([(0, "a bb", ""), (1, "c", "")], 2)[0][3] == [0, 0.8 * 2 / 5]
for n in (map(int, sys.argv[1:]) if sys.argv[1:] else R): build(n); print(n, "ok", flush=True)
