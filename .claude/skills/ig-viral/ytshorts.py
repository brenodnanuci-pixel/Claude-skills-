#!/usr/bin/env python3
"""
ytshorts.py - turn YouTube Shorts listings and auto-captions into rows for
swipe.py. This is the public second corpus /ig-viral falls back on when
Instagram will not show enough: view counts and spoken hooks, no login.

Two steps, with yt-dlp doing the downloading:

  1. List each channel's recent Shorts (one request per channel):
       python3 -m yt_dlp --flat-playlist --playlist-end 40 -J \
         "https://www.youtube.com/@HANDLE/shorts" > shorts/HANDLE.json

  2. Pick which videos to read the hook of. Reading every one is not needed:
     the top and the bottom of each channel are what get compared.
       python3 ytshorts.py pick shorts/*.json --n 4 > urls.txt
       python3 -m yt_dlp --skip-download --write-auto-subs --sub-langs "pt-orig" \
         --sub-format json3 --sleep-requests 2 -o "shorts/subs/%(id)s" -a urls.txt

     "pt-orig" is the caption track YouTube transcribed from the video's own
     Portuguese audio. "pt" on its own can be a machine translation of an
     English video, which is not a hook anybody said. For English channels
     use "en-orig".

  3. Build the rows:
       python3 ytshorts.py rows shorts/*.json --subs shorts/subs > captured.tsv
       python3 swipe.py captured.tsv --out ~/.claude/instagram/swipe.md

The hook is every caption word that starts before 3.0 seconds. The baseline
is the median views of the Shorts listed for that channel.
"""

import argparse
import glob
import json
import os
import statistics
import sys

HOOK_SECONDS = 3.0


def load_channel(path):
    d = json.load(open(path, encoding="utf-8"))
    handle = d.get("uploader_id") or d.get("channel") or os.path.basename(path)
    entries = [e for e in d.get("entries") or [] if e.get("id") and e.get("view_count") is not None]
    views = [e["view_count"] for e in entries]
    return {
        "handle": handle if handle.startswith("@") else "@" + handle,
        "followers": d.get("channel_follower_count"),
        "median": int(statistics.median(views)) if views else None,
        "entries": entries,
    }


def hook_from_subs(subs_dir, vid):
    """First HOOK_SECONDS of the original-language auto-captions, or None."""
    paths = sorted(glob.glob(os.path.join(subs_dir, f"{vid}.*.json3")),
                   key=lambda p: "-orig" not in p)          # prefer the -orig track
    if not paths:
        return None
    d = json.load(open(paths[0], encoding="utf-8"))
    words = []
    for ev in d.get("events") or []:
        start = ev.get("tStartMs", 0)
        for seg in ev.get("segs") or []:
            text = (seg.get("utf8") or "").strip()
            if text and (start + seg.get("tOffsetMs", 0)) / 1000 < HOOK_SECONDS:
                words.append(text)
    return " ".join(words) or None


def cmd_pick(args):
    for path in args.channels:
        ch = load_channel(path)
        ranked = sorted(ch["entries"], key=lambda e: -e["view_count"])
        chosen = ranked[:args.n] + ranked[-args.n:] if len(ranked) > 2 * args.n else ranked
        for e in chosen:
            print(f"https://www.youtube.com/shorts/{e['id']}")


def cmd_rows(args):
    print("account\tfollowers\tmedian\tviews\thook")
    missing = 0
    for path in args.channels:
        ch = load_channel(path)
        for e in ch["entries"]:
            hook = hook_from_subs(args.subs, e["id"])
            if not hook:
                missing += 1
                continue
            print("\t".join([ch["handle"], str(ch["followers"] or ""), str(ch["median"] or ""),
                             str(e["view_count"]), hook.replace("\t", " ")]))
    if missing:
        print(f"note: {missing} Shorts had no captions in {args.subs} and were left out "
              "(not picked, no original-language track, or a different language).",
              file=sys.stderr)


def main():
    ap = argparse.ArgumentParser(description="YouTube Shorts listings + captions -> swipe.py rows.")
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("pick", help="print the URLs worth reading the hook of")
    p.add_argument("channels", nargs="+", help="yt-dlp --flat-playlist -J output, one per channel")
    p.add_argument("--n", type=int, default=4, help="top N and bottom N per channel (default 4)")
    r = sub.add_parser("rows", help="print a TSV for swipe.py")
    r.add_argument("channels", nargs="+")
    r.add_argument("--subs", required=True, help="folder with the downloaded .json3 captions")
    args = ap.parse_args()
    cmd_pick(args) if args.cmd == "pick" else cmd_rows(args)


if __name__ == "__main__":
    main()
