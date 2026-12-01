#!/usr/bin/env python3
"""
swipe.py - rank reels you collected by how far they beat their own account,
name the hook formula each one used, and write the swipe file.

The point of this script is one correction: raw views are not evidence. A
2,000,000-follower account doing 400,000 views had a quiet day. A 4,000-
follower account doing 400,000 views found something. This ranks on the
multiple over the account's own baseline, which is the only version of
"went viral" that tells you anything you can copy.

Input is a tab-separated file you fill in while you browse, one reel per row,
with a header line naming the columns:

    account   followers   median   views    hook
    @someone  48000       11000    412000   nobody tells you your first 30 flop

`median` is that account's typical recent views and is the better baseline.
If you only have `followers`, leave median out and the script says so.
`hook` is the first line of the reel, spoken or on screen, in their words.

Counts can be written the way Instagram and YouTube show them: 412000,
412.000, 412,000, 12.5K, 1.2M, or in Portuguese 12,5 mil and 1,2 mi. The header
can be in Portuguese too: conta, seguidores, mediana, views (or visualizações),
gancho.

Usage
  python3 swipe.py captured.tsv
  python3 swipe.py captured.tsv --out ~/.claude/instagram/swipe.md
  python3 swipe.py captured.tsv --json
  python3 swipe.py captured.tsv --lang pt   # report in Portuguese (default: auto)
"""

import argparse
import json
import os
import re
import statistics
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
HOOKS = os.path.join(HERE, "..", "ig-reel", "hooks.json")
WORD_RE = re.compile(r"[\w$%'’-]+")

try:                                              # optional: score the hooks too
    sys.path.insert(0, os.path.join(HERE, "..", "ig-reel"))
    from hookscore import run as score_hook       # noqa: E402
    from hookscore import detect_lang             # noqa: E402
except Exception:                                 # ig-viral copied on its own
    score_hook = None
    detect_lang = None

COLUMNS = {"conta": "account", "perfil": "account", "seguidores": "followers",
           "mediana": "median", "visualizações": "views", "visualizacoes": "views",
           "gancho": "hook"}
SCALE = {"k": 1e3, "mil": 1e3, "m": 1e6, "mi": 1e6, "mm": 1e6, "milhão": 1e6,
         "milhao": 1e6, "milhões": 1e6, "milhoes": 1e6, "b": 1e9, "bi": 1e9,
         "bilhão": 1e9, "bilhões": 1e9}

T = {
    "en": {"head": "SWIPE FILE  ·  {n} reels  ·  {acc} accounts  ·  baseline: {base}",
           "median": "account median", "followers": "follower count",
           "working": "WHAT IS WORKING IN THIS BATCH",
           "top": "  top third by outlier:  ",
           "score": "  median hook score:     top {t:.0f}  vs bottom {b:.0f}",
           "words": "  median hook length:    top {t} words  vs bottom {b} words",
           "uncl": "  unclassified:          {u} of {n}. Read those by hand, they are where "
                   "a formula you do not have yet is hiding.",
           "caveat": "\n  A hand-collected batch is evidence, not proof. Twelve reels shows you "
                     "nothing;\n  forty across six accounts shows you something. Collect more "
                     "before you believe it.\n",
           "unnamed": "unclassified",
           "md_title": "# Swipe file",
           "md_sub": "{n} reels across {acc} accounts. Ranked by multiple over {base}.",
           "md_views": "- views: {v}  baseline: {b}",
           "md_score": "- hook score: {s}  words: {w}",
           "md_hook": "- hook: \"{h}\""},
    "pt": {"head": "SWIPE FILE  ·  {n} reels  ·  {acc} contas  ·  base: {base}",
           "median": "mediana da conta", "followers": "número de seguidores",
           "working": "O QUE ESTÁ FUNCIONANDO NESTE LOTE",
           "top": "  terço de cima:          ",
           "score": "  nota mediana do gancho: em cima {t:.0f}  vs embaixo {b:.0f}",
           "words": "  tamanho mediano:        em cima {t} palavras  vs embaixo {b} palavras",
           "uncl": "  sem fórmula:            {u} de {n}. Leia esses um por um: é ali que "
                   "está a fórmula que você ainda não tem.",
           "caveat": "\n  Um lote coletado à mão é indício, não prova. Doze reels não mostram "
                     "nada;\n  quarenta em seis contas mostram alguma coisa. Colete mais antes "
                     "de acreditar.\n",
           "unnamed": "sem fórmula",
           "md_title": "# Swipe file",
           "md_sub": "{n} reels em {acc} contas. Ordenados pelo múltiplo sobre a {base}.",
           "md_views": "- views: {v}  base: {b}",
           "md_score": "- nota do gancho: {s}  palavras: {w}",
           "md_hook": "- gancho: \"{h}\""},
}


def parse_count(text):
    """'412.000', '412,000', '12,5 mil', '12.5K', '1,2 mi' -> int. None if empty."""
    t = (text or "").strip().lower().replace("\u00a0", " ")
    m = re.match(r"^([\d.,]+)\s*([a-zçãõ]+)?", t)
    if not m:
        return None
    num, unit = m.group(1), (m.group(2) or "").rstrip(".")
    if unit in SCALE:
        # "12,5 mil" and "12.5K": the one separator is a decimal point.
        if num.count(",") + num.count(".") == 1:
            return int(round(float(num.replace(",", ".")) * SCALE[unit]))
        num = re.sub(r"[.,]", "", num)
        return int(num) * int(SCALE[unit]) if num else None
    digits = re.sub(r"[^\d]", "", num)
    return int(digits) if digits else None


def fmt(n, lang):
    s = f"{n:,}"
    return s.replace(",", ".") if lang == "pt" else s


NAMES_PT = {}


def load_formulas(path):
    try:
        d = json.load(open(path, encoding="utf-8"))
    except Exception:
        return None
    by_id = {h["id"]: h for h in d["hooks"]}
    order = d.get("classify_order") or sorted(by_id)
    NAMES_PT.update({h["id"]: h.get("name_pt", h["name"]) for h in d["hooks"]})
    # English and Portuguese patterns for the same formula, either one names it.
    def pattern(h):
        alts = [h["match"]] + ([h["match_pt"]] if h.get("match_pt") else [])
        return re.compile("|".join(f"(?:{a})" for a in alts), re.IGNORECASE)
    return [(by_id[i]["id"], by_id[i]["name"], pattern(by_id[i]))
            for i in order if i in by_id]


def classify(hook, formulas):
    if not formulas:
        return None, "unclassified"
    for fid, name, pattern in formulas:
        if pattern.search(hook):
            return fid, name
    return None, "unclassified"


def read_rows(path):
    raw = sys.stdin.read() if path == "-" else open(path, encoding="utf-8").read()
    lines = [l for l in raw.splitlines() if l.strip() and not l.lstrip().startswith("#")]
    if not lines:
        return []
    head = [COLUMNS.get(c.strip().lower(), c.strip().lower()) for c in lines[0].split("\t")]
    if "views" in head and "hook" in head:
        cols, body = head, lines[1:]
    else:
        cols, body = ["account", "followers", "views", "hook"], lines
    rows = []
    for line in body:
        cells = line.split("\t")
        if len(cells) < len(cols):
            cells += [""] * (len(cols) - len(cells))
        r = dict(zip(cols, [c.strip() for c in cells]))
        r["views"] = parse_count(r.get("views", "")) or 0
        for k in ("followers", "median"):
            r[k] = parse_count(r.get(k, ""))
        if r["views"] and r.get("hook"):
            rows.append(r)
    return rows


def analyse(rows, formulas):
    used_median = any(r.get("median") for r in rows)
    for r in rows:
        base = r.get("median") or r.get("followers") or 0
        r["baseline"] = base
        r["outlier"] = round(r["views"] / base, 2) if base else None
        r["formula_id"], r["formula"] = classify(r["hook"], formulas)
        r["words"] = len(WORD_RE.findall(r["hook"]))
        if score_hook:
            _, overall, verdict, _ = score_hook(r["hook"])
            r["hook_score"], r["hook_verdict"] = round(overall, 1), verdict
        else:
            r["hook_score"], r["hook_verdict"] = None, None
    ranked = sorted(rows, key=lambda r: -(r["outlier"] or 0))
    third = max(1, len(ranked) // 3)
    top, bottom = ranked[:third], ranked[-third:]

    def med(items, key):
        vals = [i[key] for i in items if i.get(key) is not None]
        return round(statistics.median(vals), 1) if vals else None

    counts = {}
    for r in top:
        counts[r["formula"]] = counts.get(r["formula"], 0) + 1
    return {
        "baseline": "account median" if used_median else "follower count",
        "n": len(ranked),
        "accounts": len({r.get("account", "") for r in ranked}),
        "reels": ranked,
        "top_formulas": sorted(counts.items(), key=lambda kv: -kv[1]),
        "top_hook_score": med(top, "hook_score"),
        "bottom_hook_score": med(bottom, "hook_score"),
        "top_words": med(top, "words"),
        "bottom_words": med(bottom, "words"),
        "unclassified": sum(1 for r in ranked if r["formula"] == "unclassified"),
    }


def name(r, lang):
    """Formula name in the report's language."""
    if not r["formula_id"]:
        return T[lang]["unnamed"]
    return NAMES_PT.get(r["formula_id"], r["formula"]) if lang == "pt" else r["formula"]


def pick_lang(rows, wanted):
    if wanted in T:
        return wanted
    if not detect_lang:
        return "en"
    pt = sum(detect_lang(r["hook"]) == "pt" for r in rows)
    return "pt" if pt * 2 > len(rows) else "en"


def render(a, lang="en", out=sys.stdout):
    t = T[lang]
    base = t["median"] if a["baseline"] == "account median" else t["followers"]
    head = t["head"].format(n=a["n"], acc=a["accounts"], base=base)
    print("\n" + head, file=out)
    print("=" * max(len(head), 78), file=out)
    for r in a["reels"]:
        mult = f"{r['outlier']:.1f}x" if r["outlier"] else "   ?"
        score = f"{r['hook_score']:.0f}" if r["hook_score"] is not None else " -"
        fid = f"#{r['formula_id']:<2}" if r["formula_id"] else "-  "
        print(f"  {mult:>7}  hook {score:>3}  {fid} {name(r, lang)[:22]:<22} "
              f"{r.get('account', '')[:16]:<16} {fmt(r['views'], lang):>9}", file=out)
        print(f"           \"{r['hook'][:96]}\"", file=out)
    print("-" * max(len(head), 78), file=out)
    print(t["working"], file=out)
    if a["top_formulas"]:
        names = {r["formula"]: name(r, lang) for r in a["reels"]}
        print(t["top"] + ", ".join(f"{names.get(n, n)} x{c}" for n, c in a["top_formulas"][:4]),
              file=out)
    if a["top_hook_score"] is not None:
        print(t["score"].format(t=a["top_hook_score"], b=a["bottom_hook_score"]), file=out)
    print(t["words"].format(t=a["top_words"], b=a["bottom_words"]), file=out)
    print(t["uncl"].format(u=a["unclassified"], n=a["n"]), file=out)
    print(t["caveat"], file=out)


def to_markdown(a, lang="en"):
    t = T[lang]
    base = t["median"] if a["baseline"] == "account median" else t["followers"]
    lines = [t["md_title"], "", t["md_sub"].format(n=a["n"], acc=a["accounts"], base=base), ""]
    for r in a["reels"]:
        mult = f"{r['outlier']:.1f}x" if r["outlier"] else "?"
        lines += [f"## {mult}  {name(r, lang)}  ({r.get('account', '')})",
                  t["md_views"].format(v=fmt(r["views"], lang), b=fmt(r["baseline"], lang)),
                  t["md_score"].format(s=r["hook_score"], w=r["words"]),
                  t["md_hook"].format(h=r["hook"]), ""]
    return "\n".join(lines) + "\n"


def main():
    ap = argparse.ArgumentParser(description="Rank collected reels by outlier multiple.")
    ap.add_argument("input", nargs="?", default="-", help="TSV file, or - for stdin")
    ap.add_argument("--hooks", default=HOOKS, help="path to ig-reel/hooks.json")
    ap.add_argument("--out", help="also write the swipe file as markdown here")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--lang", choices=["auto", "en", "pt"], default="auto",
                    help="language of the report (default: the language most hooks are in)")
    args = ap.parse_args()

    rows = read_rows(args.input)
    if not rows:
        print("no usable rows. Need a tab-separated file with at least views and hook.",
              file=sys.stderr)
        sys.exit(2)
    formulas = load_formulas(args.hooks)
    a = analyse(rows, formulas)
    lang = pick_lang(rows, args.lang)
    if not formulas:
        print("note: hooks.json not found, formulas not named. Pass --hooks.", file=sys.stderr)
    if score_hook is None:
        print("note: hookscore.py not importable, hook scores skipped.", file=sys.stderr)

    if args.json:
        print(json.dumps(a, indent=2, ensure_ascii=False))
    else:
        render(a, lang)
    if args.out:
        path = os.path.expanduser(args.out)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        open(path, "w", encoding="utf-8").write(to_markdown(a, lang))
        print(f"wrote {path}", file=sys.stderr)


if __name__ == "__main__":
    main()
