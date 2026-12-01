"""Gemini TTS for the voice-over. Reads GEMINI_API_KEY from the environment.

Usage: python3 tts.py <model> <voice> <out.wav> "<style direction>" "<text>"
Writes a 24 kHz mono 16-bit WAV.
"""
import base64
import json
import os
import sys
import time
import urllib.request
import wave

model, voice, out, style, text = sys.argv[1:6]
body = {
    "systemInstruction": {"parts": [{"text": style}]},
    "contents": [{"parts": [{"text": text}]}],
    "generationConfig": {
        "responseModalities": ["AUDIO"],
        "speechConfig": {"voiceConfig": {"prebuiltVoiceConfig": {"voiceName": voice}}},
    },
}
url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
req = urllib.request.Request(url, data=json.dumps(body).encode(), method="POST",
                             headers={"Content-Type": "application/json", "x-goog-api-key": os.environ["GEMINI_API_KEY"]})
for tentativa in range(4):
    try:
        with urllib.request.urlopen(req, timeout=180) as r:
            d = json.load(r)
        break
    except urllib.error.HTTPError as e:
        msg = e.read().decode()[:300]
        if e.code in (429, 500, 503) and tentativa < 3:
            time.sleep(8 * (tentativa + 1)); continue
        sys.exit(f"HTTP {e.code}: {msg}")
pcm = base64.b64decode(d["candidates"][0]["content"]["parts"][0]["inlineData"]["data"])
with wave.open(out, "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(24000); w.writeframes(pcm)
print(out, round(len(pcm) / 48000, 2), "s")
