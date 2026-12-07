#!/usr/bin/env python3
"""Publish a local video as an Instagram Reel via the Instagram Graph API
(Facebook Login for Business, resumable upload). Stdlib only.

Without --confirm it only checks the file, the token and the daily quota,
and prints what it would post. The agent passes --confirm only after the
user approved this exact video and caption.
"""
import argparse, json, os, sys, time, urllib.parse, urllib.request, urllib.error
from datetime import datetime
from pathlib import Path

VERSION = os.environ.get("IG_API_VERSION", "v26.0")
GRAPH = f"https://graph.facebook.com/{VERSION}"
STATE = Path.home() / ".claude" / "instagram"
MAX_BYTES = 300 * 1024 * 1024  # Reels limit is 300 MB


def load_env():
    env = STATE / ".env"
    if env.exists():
        for line in env.read_text(encoding="utf-8-sig").splitlines():
            if "=" in line and not line.lstrip().startswith("#"):
                k, v = line.split("=", 1)
                os.environ.setdefault(k.strip(), v.strip().strip('"'))
    missing = [k for k in ("IG_USER_ID", "IG_ACCESS_TOKEN") if not os.environ.get(k)]
    if missing:
        sys.exit(f"Faltando {', '.join(missing)}: defina no ambiente ou em {env}")
    return os.environ["IG_USER_ID"], os.environ["IG_ACCESS_TOKEN"]


def call(method, url, token, params=None, body=None, headers=None):
    if params:
        url += "?" + urllib.parse.urlencode(params)
    req = urllib.request.Request(url, data=body, method=method,
                                 headers={"Authorization": f"OAuth {token}", **(headers or {})})
    try:
        with urllib.request.urlopen(req, timeout=600) as r:
            return json.loads(r.read() or b"{}")
    except urllib.error.HTTPError as e:
        sys.exit(f"Erro da API ({e.code}) em {url.split('?')[0]}: {e.read().decode(errors='replace')}")


def quota(uid, token):
    data = call("GET", f"{GRAPH}/{uid}/content_publishing_limit", token,
                {"fields": "quota_usage,config"}).get("data", [{}])[0]
    return data.get("quota_usage", 0), data.get("config", {}).get("quota_total")


def wait_ready(cid, token, every=5, limit=600):
    for _ in range(limit // every):
        st = call("GET", f"{GRAPH}/{cid}", token, {"fields": "status_code,status"})
        code = st.get("status_code")
        if code == "FINISHED":
            return
        if code in ("ERROR", "EXPIRED"):
            sys.exit(f"Instagram recusou o vídeo ({code}): {st.get('status')}")
        time.sleep(every)
    sys.exit("O Instagram não terminou de processar o vídeo em 10 minutos.")


def main(argv=None):
    ap = argparse.ArgumentParser(description="Publica um Reel no Instagram.")
    ap.add_argument("video", type=Path)
    ap.add_argument("--caption-file", type=Path, help="arquivo com a legenda aprovada")
    ap.add_argument("--caption", default="")
    ap.add_argument("--cover-url", help="URL pública da capa (opcional)")
    ap.add_argument("--thumb-offset", type=int, help="ms do frame usado como capa")
    ap.add_argument("--confirm", action="store_true", help="publica de verdade")
    a = ap.parse_args(argv)

    caption = a.caption_file.read_text(encoding="utf-8-sig").strip() if a.caption_file else a.caption
    if not a.video.is_file():
        sys.exit(f"Vídeo não encontrado: {a.video}")
    size = a.video.stat().st_size
    if size > MAX_BYTES:
        sys.exit(f"Vídeo tem {size // 2**20} MB; o limite de Reels é 300 MB.")
    if len(caption) > 2200:
        sys.exit("Legenda passa de 2.200 caracteres.")

    uid, token = load_env()
    used, total = quota(uid, token)
    print(f"Vídeo: {a.video} ({size // 2**20} MB)\nPosts nas últimas 24h: {used}/{total}\nLegenda:\n{caption}\n")
    if total and used >= total:
        sys.exit("Limite de publicações de 24h atingido.")
    if not a.confirm:
        print("Teste ok. Nada foi publicado (rode com --confirm depois da aprovação).")
        return

    params = {"media_type": "REELS", "upload_type": "resumable", "caption": caption}
    if a.cover_url:
        params["cover_url"] = a.cover_url
    if a.thumb_offset is not None:
        params["thumb_offset"] = a.thumb_offset
    c = call("POST", f"{GRAPH}/{uid}/media", token, params)
    cid = c["id"]
    upload = c.get("uri") or f"https://rupload.facebook.com/ig-api-upload/{VERSION}/{cid}"
    call("POST", upload, token, body=a.video.read_bytes(),
         headers={"offset": "0", "file_size": str(size)})
    wait_ready(cid, token)
    mid = call("POST", f"{GRAPH}/{uid}/media_publish", token, {"creation_id": cid})["id"]
    link = call("GET", f"{GRAPH}/{mid}", token, {"fields": "permalink"}).get("permalink", "")
    print(f"Publicado: {link or mid}")

    STATE.mkdir(parents=True, exist_ok=True)
    with open(STATE / "log.md", "a", encoding="utf-8") as f:
        f.write(f"- {datetime.now():%Y-%m-%d %H:%M} REEL publicado {link or mid} | {caption.splitlines()[0] if caption else ''}\n")


if __name__ == "__main__":
    main()
