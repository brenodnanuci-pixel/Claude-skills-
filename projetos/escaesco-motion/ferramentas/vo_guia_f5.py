"""Scratch (guide) voice-over with F5-TTS PT-BR, cloning a reference clip.

NOT for commercial release: the PT-BR F5 weights are CC-BY-NC. Use only to
approve timing; replace with the final voice (Gemini TTS or a voice actor).

Usage: ~/.f5/bin/python vo_guia_f5.py <ckpt> <ref.wav> "<ref text>" <out_dir>
Generates every line in LINHAS with 2 seeds, keeps the take whose Whisper
transcript best matches the text, writes <out_dir>/<id>.wav and takes.json.
"""
import difflib
import json
import re
import sys
from pathlib import Path

from f5_tts.api import F5TTS

LINHAS = {
    "s02": "talento parado é igual memória em fita: some com o tempo.",
    "s03": "o canal que não cresce. o clique que não vira venda. o sistema que manda em você.",
    "s04": "a esca, ésco, nasceu pra puxar essa fita.",
    "s05": "primeiro, a memória: laboratório próprio em são paulo, do vê agá ésse ao eme pê quatro.",
    "s06": "depois, a voz: canal no iutúbi com estratégia, identidade e monetização.",
    "s07": "então, o cliente: campanha que entrega lid válido, não clique vazio.",
    "s08": "e o sistema certo: sob medida, com i á, feito pra sua empresa. e não o contrário.",
    "s10": "desde dois mil e quinze, mais de três mil clientes. um grupo só, cinco frentes, tudo conectado.",
    "s11": "esca, ésco. do rebobinar, ao escalar.",
}

ckpt, ref, ref_text, out = sys.argv[1:5]
SO = sys.argv[5].split(",") if len(sys.argv) > 5 else list(LINHAS)  # optional subset of line ids
import soundfile as sf  # noqa: E402
REF_DUR = sf.info(ref).duration
out = Path(out); out.mkdir(parents=True, exist_ok=True)
tts = F5TTS(model="F5TTS_Base", ckpt_file=ckpt, device="cpu")

from faster_whisper import WhisperModel  # noqa: E402
asr = WhisperModel("small", device="cpu", compute_type="int8")
norm = lambda s: re.sub(r"[^a-záàâãéêíóôõúç ]", "", s.lower()).split()

takes = {}
takes = json.loads((out / "takes.json").read_text()) if (out / "takes.json").exists() else {}
for lid, txt in [(k, LINHAS[k]) for k in SO]:
    best = None
    for seed in (11, 29, 47):
        f = out / f"{lid}-seed{seed}.wav"
        tts.infer(ref_file=ref, ref_text=ref_text, gen_text=txt, nfe_step=32, fix_duration=REF_DUR + 0.35 + len(txt) / 12.5,
                  seed=seed, file_wave=str(f), remove_silence=False)
        segs, info = asr.transcribe(str(f), language="pt")
        heard = " ".join(s.text for s in segs)
        score = difflib.SequenceMatcher(None, norm(txt), norm(heard)).ratio()
        print(lid, seed, round(score, 3), round(info.duration, 2), heard, flush=True)
        if best is None or score > best[0]:
            best = (score, f, heard, info.duration)
    best[1].replace(out / f"{lid}.wav")
    takes[lid] = {"texto": txt, "ouvido": best[2], "score": round(best[0], 3), "dur": round(best[3], 2)}
    (out / "takes.json").write_text(json.dumps(takes, ensure_ascii=False, indent=1))
print("ok")
