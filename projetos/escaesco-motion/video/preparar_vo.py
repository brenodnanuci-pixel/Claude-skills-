"""Clean VO takes and extract word timings for animation sync.

Usage: python3 video/preparar_vo.py <takes_dir>
For each line: Whisper word timestamps; drop any words leaked from the
reference clip before the line's first word; trim silences; write
video/audio/vo/<id>.wav (48 kHz mono) and video/audio/vo/palavras.json.
"""
import json
import re
import subprocess
import sys
import unicodedata
from pathlib import Path

from faster_whisper import WhisperModel

DIR = Path(__file__).resolve().parent
OUT = DIR / "audio" / "vo"
OUT.mkdir(parents=True, exist_ok=True)
src = Path(sys.argv[1])
F = json.loads((DIR / "filme.json").read_text())
asr = WhisperModel("small", device="cpu", compute_type="int8")


def chave(w):
    w = unicodedata.normalize("NFD", w.lower())
    return re.sub(r"[^a-z0-9]", "", "".join(c for c in w if unicodedata.category(c) != "Mn"))


palavras = {}
for c in F["cenas"]:
    lid = c["id"]
    entrada = src / f"{lid}.wav" if (src / f"{lid}.wav").exists() else OUT / f"{lid}.wav"
    segs, _ = asr.transcribe(str(entrada), language="pt", word_timestamps=True)
    ws = [(w.word.strip(), w.start, w.end) for s in segs for w in s.words]
    primeira = chave(c["vo"].get("primeira") or c["texto"].split()[0])
    k0 = next((i for i, w in enumerate(ws) if chave(w[0]).startswith(primeira[:3]) or primeira.startswith(chave(w[0])[:3] or "#")), 0)
    ini = max(0.0, ws[k0][1] - 0.06) if ws else 0.0
    fim = ws[-1][2] + 0.25 if ws else None
    tmp = OUT / f"{lid}.tmp.wav"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(entrada), "-ss", f"{ini:.3f}"] + (["-to", f"{fim:.3f}"] if fim else [])
                   + ["-ar", "48000", "-ac", "1", str(tmp)], check=True)
    tmp.replace(OUT / f"{lid}.wav")
    palavras[lid] = [(w, round(a - ini, 2), round(b - ini, 2)) for w, a, b in ws[k0:]]
    print(lid, f"corte {ini:.2f}s", " ".join(f"{w}@{a}" for w, a, _ in palavras[lid]))
(OUT / "palavras.json").write_text(json.dumps(palavras, ensure_ascii=False, indent=1))
