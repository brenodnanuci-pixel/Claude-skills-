#!/usr/bin/env python3
"""
hookscore.py - score the first line of a Reel on the five things strong hooks
have in common, and rank a batch of them against each other.

What this is:  five local heuristics, computed on your machine from the text
alone. They measure properties that hooks which hold attention tend to share -
a length you can say in under three seconds, a concrete marker, something at stake,
the payload at the front rather than the back, and a viewer to aim it at.

What this is NOT:  a view predictor. It was tested against 74 real short-form
hooks, transcribed from the first three seconds of the top eight and bottom
eight performers on five channels. Separating a real hook from a deliberately
bad one it does well: AUC 0.83, and 9 of 10 written-to-be-bad hooks scored
below the real median. Separating a good creator's hits from that same
creator's misses it barely does at all: AUC 0.56, where 0.50 is a coin flip.

So use it for what it measured well. It catches greetings, preambles, hooks
with nothing concrete in them and hooks that take five seconds to say. It will
not tell you which of two decent hooks will travel, and nothing that reads text
can, because that is decided by your face, your edit, your audio and who
Instagram shows it to. Trust the retention graph over this script.

Each check returns 0 to 100. Higher is better.

Usage
  python3 hookscore.py hooks.txt              # one hook per line, ranked
  python3 hookscore.py --hook "I lost $18,000 on one missing contract."
  pbpaste | python3 hookscore.py -
  python3 hookscore.py hooks.txt --json
  python3 hookscore.py hooks.txt --lang pt   # force Portuguese (default: auto)

Portuguese: each hook is checked in English or Brazilian Portuguese, detected
per line. The Portuguese word lists are a translation of the English ones, not
a re-measurement: the AUC figures above were measured on English hooks only.
"""

import argparse
import json
import re
import statistics
import sys

WORD_RE = re.compile(r"[\w$%'’-]+")
NUMBER_RE = re.compile(
    r"(?:R\$|\$)\s?\d[\d,.]*"                         # money: $18,000, R$18.000
    r"|\b\d[\d,.]*\s?"                                # a figure, with or
    r"(?:%|k\b|x\b|hrs?\b|hours?\b|mins?\b|minutes?\b"  # without a unit
    r"|days?\b|weeks?\b|months?\b|years?\b"
    r"|mil\b|reais\b|horas?\b|minutos?\b|dias?\b|semanas?\b"
    r"|m[eê]s\b|meses\b|anos?\b)?",
    re.IGNORECASE)
PROPER_RE = re.compile(r"(?<!^)\b[A-ZÀ-Ý][a-zà-ÿ]{2,}\b")
HASHTAG_RE = re.compile(r"(?:^|\s)#\w+")
EMOJI_RE = re.compile(r"[\U0001F300-\U0001FAFF☀-➿]")

# Spoken hooks say their numbers out loud. "Zero dollars" and "twenty grand"
# are as concrete as "$0" and "$20,000", and counting only digits missed them.
# "one" and "first" are deliberately absent: they are filler far more often
# than they are a quantity.
SPOKEN_NUMBERS = {
    "zero", "two", "three", "four", "five", "six", "seven", "eight", "nine",
    "ten", "eleven", "twelve", "fifteen", "twenty", "thirty", "forty", "fifty",
    "sixty", "seventy", "eighty", "ninety", "hundred", "thousand", "million",
    "billion", "dozen", "half", "twice", "triple",
}
MONEY_WORDS = {
    "dollars", "dollar", "bucks", "grand", "percent", "cents",
    "millionaire", "billionaire", "revenue", "profit", "salary", "rent",
}

# Words that put something on the line. A hook with none of these is a
# statement; a hook with one is a reason to keep watching.
STAKES = {
    "stop", "never", "wrong", "mistake", "mistakes", "lost", "lose", "losing",
    "cost", "costs", "broke", "broken", "failed", "failure", "fail", "nobody",
    "no", "not", "don't", "dont", "doesn't", "didn't", "can't", "won't",
    "quit", "quitting", "fired", "deleted", "delete", "killed", "kills", "kill",
    "replaced", "replaces", "cut", "beat", "free", "paid", "charged", "hired",
    "saved", "first",
    "banned", "illegal", "worst", "hate", "hated", "wasted", "waste", "scam",
    "lie", "lied", "lying", "truth", "secret", "hidden", "stole", "stolen",
    "before", "until", "instead", "but", "except", "unless", "problem",
    "risk", "danger", "warning", "regret", "wish", "should", "shouldn't",
    "still", "already", "only", "without", "versus", "vs", "actually",
}

# Openers that spend the first second saying nothing.
WEAK_OPENERS = [
    "so", "ok", "okay", "hey", "hi", "hello", "guys", "yo", "alright",
    "welcome", "today", "basically", "honestly", "look", "listen", "um",
    "just", "let", "lets", "let's", "i wanted", "i want", "one of",
    "have you", "did you", "do you", "are you", "in this", "in today",
    "the thing", "a lot", "there is", "there are", "this is", "it is",
    "as a", "when it", "if you've", "you know",
]

# Imperatives that earn the front position.
IMPERATIVES = {
    "stop", "steal", "copy", "delete", "try", "watch", "read", "save",
    "use", "build", "make", "write", "send", "take", "start", "quit",
    "never", "always", "don't", "dont", "do", "put", "run", "check",
}

# Brazilian Portuguese. Same roles as the English sets above.
SPOKEN_NUMBERS_PT = {
    "zero", "dois", "duas", "três", "tres", "quatro", "cinco", "seis", "sete",
    "oito", "nove", "dez", "onze", "doze", "quinze", "vinte", "trinta",
    "quarenta", "cinquenta", "sessenta", "setenta", "oitenta", "noventa", "cem",
    "cento", "duzentos", "quinhentos", "mil", "milhão", "milhao", "milhões",
    "milhoes", "bilhão", "bilhões", "dúzia", "metade", "dobro", "triplo",
}
MONEY_WORDS_PT = {
    "reais", "conto", "contos", "pila", "grana", "faturamento", "faturei",
    "faturou", "lucro", "lucrei", "salário", "salario", "aluguel", "porcento",
    "milionário", "milionária", "mensalidade", "boleto", "dívida", "divida",
}
STAKES_PT = {
    "pare", "parei", "parar", "nunca", "jamais", "errado", "errada", "erro",
    "erros", "errei", "perdi", "perder", "perdendo", "perdeu", "perda", "custou",
    "custa", "custo", "caro", "quebrei", "quebrado", "quebrou", "falhei",
    "falhou", "fracasso", "fracassei", "ninguém", "ninguem", "não", "nao", "nem",
    "larguei", "largar", "demitido", "demitida", "demiti", "apaguei", "apagar",
    "deletei", "matou", "mata", "matar", "substituiu", "substituí", "cortei",
    "cortar", "grátis", "gratis", "paguei", "pagar", "cobrei", "cobrar",
    "contratei", "economizei", "primeiro", "primeira", "primeiros", "primeiras", "proibido", "ilegal",
    "pior", "odeio", "odiei", "desperdicei", "desperdício", "golpe", "mentira",
    "menti", "mentem", "verdade", "segredo", "escondido", "roubei", "roubado",
    "antes", "até", "mas", "exceto", "problema", "risco", "perigo", "cuidado",
    "alerta", "arrependo", "arrependi", "deveria", "ainda", "já", "só",
    "apenas", "sem", "versus", "vs", "prejuízo", "multa", "faliu", "falência",
}
WEAK_OPENERS_PT = [
    "então", "entao", "bom", "oi", "olá", "ola", "e aí", "e ai", "gente",
    "galera", "pessoal", "fala", "bem-vindo", "bem-vindos", "sejam", "hoje",
    "basicamente", "sinceramente", "olha", "escuta", "tipo", "né", "vamos",
    "bora", "eu queria", "eu quero", "um dos", "uma das", "você já", "voce ja",
    "você sabia", "voce sabia", "vocês já", "neste", "nesse", "no vídeo",
    "a questão", "muita gente", "existe", "existem", "isso é", "como um",
    "como uma", "se você já", "sabe", "vou", "hum", "é que",
]
IMPERATIVES_PT = {
    "pare", "roube", "rouba", "copie", "copia", "apague", "apaga", "tente",
    "tenta", "veja", "vê", "assista", "assiste", "leia", "lê", "salve", "salva",
    "use", "usa", "construa", "faça", "faz", "escreva", "escreve", "mande",
    "manda", "envie", "pegue", "pega", "comece", "começa", "largue", "larga",
    "nunca", "sempre", "não", "nao", "coloque", "coloca", "confira", "olhe",
    "esqueça", "esquece", "cobre", "aprenda", "aprende", "evite", "evita",
}

LANG = {
    "en": {"numbers": SPOKEN_NUMBERS, "money": MONEY_WORDS, "stakes": STAKES,
           "openers": WEAK_OPENERS, "imperatives": IMPERATIVES,
           "you": r"\b(you|your|you're|youre|yourself)\b",
           "me": r"\b(i|my|me|we|our)\b"},
    "pt": {"numbers": SPOKEN_NUMBERS_PT, "money": MONEY_WORDS_PT, "stakes": STAKES_PT,
           "openers": WEAK_OPENERS_PT, "imperatives": IMPERATIVES_PT,
           "you": r"\b(você|voce|vocês|voces|vc|vcs|cê|tu|te|teu|tua|teus|tuas|"
                  r"contigo|seu|sua|seus|suas)\b",
           "me": r"\b(eu|me|mim|meu|minha|meus|minhas|nós|nosso|nossa|comigo)\b"
                 r"|\ba gente\b"},
}

PT_HINTS = {
    "não", "nao", "você", "voce", "vc", "que", "de", "do", "da", "dos", "das",
    "é", "eu", "um", "uma", "para", "pra", "com", "os", "meu", "minha", "isso",
    "esse", "essa", "mais", "como", "por", "se", "mas", "nunca", "ninguém",
    "quando", "foi", "tem", "seu", "sua", "em", "na", "nas", "ao", "ou", "já",
    "só", "também", "está", "tá", "pro", "gente",
}
EN_HINTS = {
    "the", "you", "your", "i", "is", "to", "of", "and", "my", "it", "that",
    "this", "for", "with", "on", "was", "what", "how", "nobody", "never",
    "don't", "not", "are", "be", "in", "at", "just", "can", "if", "we",
}


def detect_lang(text):
    """'pt' or 'en', from common words and accents. Ties go to English."""
    low = [w.lower() for w in WORD_RE.findall(text)]
    pt = sum(w in PT_HINTS for w in low) + 2 * bool(re.search(r"[ãõçáéíóúâêôà]", text.lower()))
    en = sum(w in EN_HINTS for w in low)
    return "pt" if pt > en else "en"


DEALBREAKERS = [
    (re.compile(r"(?i)^\s*(?:stop scrolling|don'?t scroll)"),
     "Opens with \"stop scrolling\". Asking for attention proves you have not earned it."),
    (re.compile(r"(?i)\b(?:in (?:this|today'?s) (?:video|reel)|i'?m going to show you|i'?ll show you how)\b"),
     "Video preamble. Delete it and open on the payoff."),
    (re.compile(r"(?i)^\s*(?:hey |hi |what'?s up |welcome )"),
     "Greeting. Nobody came to the feed to be greeted."),
    (re.compile(r"(?i)^\s*(?:para|pare) de rolar|^\s*n[ãa]o (?:role|passa|pule)\b"),
     "Abre com \"para de rolar\". Pedir atenção prova que você ainda não ganhou."),
    (re.compile(r"(?i)\b(?:neste|nesse|no) (?:v[íi]deo|reel)(?: de hoje)?\b|\bvou te (?:mostrar|ensinar)\b"
                r"|\bvou mostrar pra voc[êe]s\b"),
     "Preâmbulo de vídeo. Apague e abra direto no que importa."),
    (re.compile(r"(?i)^\s*(?:oi|ol[áa]|e a[ií]|fala,? (?:galera|gente|pessoal)|bom dia|boa tarde|boa noite"
                r"|sejam? bem[- ]vind[oa]s?)\b"),
     "Saudação. Ninguém abriu o feed para ser cumprimentado."),
    (HASHTAG_RE,
     "Hashtag in the hook. Hashtags belong at the bottom of the caption, if anywhere."),
    (EMOJI_RE,
     "Emoji in the hook. On-screen text at hook size has room for words or for an emoji, not both."),
]


def clamp(n):
    return max(0.0, min(100.0, n))


def words(text):
    # "$18,000" and "R$18.000" are one word when spoken, so one word here too.
    return WORD_RE.findall(re.sub(r"(?<=\d)[,.](?=\d{3}(?!\d))", "", text))


def check_length(text):
    """A hook has to land before the thumb moves. Roughly two seconds."""
    w = words(text)
    n = len(w)
    secs = n / 2.75                      # ~165 words per minute, spoken
    chars = len(text.strip())
    if 5 <= n <= 12:
        score = 100.0
    elif n < 5:
        score = clamp(100 - (5 - n) * 20)
    else:
        score = clamp(100 - (n - 12) * 11)
    if chars > 60:                       # two lines of big on-screen text
        score -= 12
    return clamp(score), f"{n} words, {chars} chars, ~{secs:.1f}s spoken (want 5-12 words)"


def check_specificity(text, L=LANG["en"]):
    """One concrete thing beats three abstract ones."""
    nums = [n.strip() for n in NUMBER_RE.findall(text) if n.strip()]
    propers = set(PROPER_RE.findall(text))
    low = [w.lower().strip("'’") for w in words(text)]
    spoken = [w for w in low if w in L["numbers"] or w in L["money"]]
    hits = len(nums) + len(propers) + len(spoken)
    score = 15.0 if hits == 0 else clamp(45 + hits * 30)
    found = ", ".join(nums[:2] + sorted(propers)[:2] + spoken[:2])
    return score, (f"{hits} concrete marker(s)" + (f": {found}" if found else
                   " - no number, no name, nothing checkable"))


def check_stakes(text, L=LANG["en"]):
    """Tension, cost, negation. Something the viewer might lose."""
    w = [x.lower().strip("'’") for x in words(text)]
    hits = [x for x in w if x in L["stakes"]]
    markers = sorted(set(hits))
    if re.search(r"\$\s?\d", text):
        markers.append("a price")
    n = len(markers)
    score = {0: 20.0, 1: 70.0}.get(n, 100.0)
    detail = f"{n} tension marker(s)" + (f": {', '.join(markers[:4])}" if markers else
                                         " - nothing is at stake in this line")
    return clamp(score), detail


def check_frontload(text, L=LANG["en"]):
    """The interesting word cannot be in position nine."""
    w = words(text)
    if not w:
        return 0.0, "empty"
    low = [x.lower().strip("'’") for x in w]
    opener = " ".join(low[:2])
    penalty = 0
    hit_opener = None
    for weak in L["openers"]:
        # Whole words only: "so" is a weak opener, "someone" is not.
        if (opener + " ").startswith(weak + " ") or low[0] == weak:
            penalty, hit_opener = 30, weak
            break
    payload = None
    for i, token in enumerate(low):
        if (token in L["stakes"] or token in L["numbers"] or token in L["money"]
                or NUMBER_RE.match(w[i]) or (i and PROPER_RE.match(w[i]))):
            payload = i
            break
    if payload is None:
        base = 30.0
        where = "no payload word anywhere in the line"
    elif payload <= 3:
        base = 100.0
        where = f"payload at word {payload + 1}"
    elif payload <= 6:
        base = 70.0
        where = f"payload at word {payload + 1}, could move forward"
    else:
        base = 40.0
        where = f"payload at word {payload + 1}, too late"
    detail = where + (f"; weak opener \"{hit_opener}\"" if hit_opener else "")
    return clamp(base - penalty), detail


def check_address(text, L=LANG["en"]):
    """Aimed at one viewer, or floating in the air."""
    low = text.lower()
    w = [x.lower().strip("'’") for x in words(text)]
    if re.search(L["you"], low):
        return 100.0, "speaks to the viewer"
    if w and w[0] in L["imperatives"]:
        return 90.0, f"imperative opener (\"{w[0]}\")"
    if re.search(L["me"], low):
        return 70.0, "first person, no viewer named"
    return 35.0, "third person, nobody in the room"


CHECKS = ["LENGTH", "SPECIFICITY", "STAKES", "FRONTLOAD", "ADDRESS"]


def run(text, lang=None):
    L = LANG[lang if lang in LANG else detect_lang(text)]
    results = {
        "LENGTH": check_length(text),
        "SPECIFICITY": check_specificity(text, L),
        "STAKES": check_stakes(text, L),
        "FRONTLOAD": check_frontload(text, L),
        "ADDRESS": check_address(text, L),
    }
    flags = [msg for pattern, msg in DEALBREAKERS if pattern.search(text)]
    scores = [results[c][0] for c in CHECKS]
    # The weakest property caps the hook, same logic as detect.py: one bad
    # property is enough for the thumb to keep moving.
    overall = statistics.mean(scores) * 0.6 + min(scores) * 0.4 - len(flags) * 15
    overall = clamp(overall)
    verdict = "STRONG" if overall >= 70 and min(scores) >= 55 and not flags else (
        "OK" if overall >= 50 else "WEAK")
    return results, overall, verdict, flags


def bar(score, width=24):
    filled = round(score / 100 * width)
    return "#" * filled + "." * (width - filled)


def render_one(text, results, overall, verdict, flags, out=sys.stdout):
    print("\nHOOK SCORE", file=out)
    print("=" * 62, file=out)
    print(f"  \"{text.strip()}\"\n", file=out)
    for name in CHECKS:
        score, detail = results[name]
        print(f"  {name:<13} {bar(score)} {score:5.1f}", file=out)
        print(f"  {'':<13} {detail}", file=out)
    print("-" * 62, file=out)
    print(f"  {'HOOK SCORE':<13} {bar(overall)} {overall:5.1f}   {verdict}", file=out)
    for f in flags:
        print(f"\n  DEALBREAKER  {f}", file=out)
    if verdict != "STRONG":
        weakest = min(CHECKS, key=lambda c: results[c][0])
        print(f"\n  Weakest property: {weakest}. Fix that one and re-run.", file=out)
    print("", file=out)


def render_table(rows, out=sys.stdout):
    print("\nHOOK RANKING\n" + "=" * 78, file=out)
    for i, r in enumerate(rows, 1):
        mark = "->" if i == 1 else "  "
        hook = r["hook"] if len(r["hook"]) <= 62 else r["hook"][:59] + "..."
        print(f"{mark} {r['score']:5.1f} {r['verdict']:<7} {hook}", file=out)
        print(f"        weakest: {r['weakest']} ({r['checks'][r['weakest']]['score']:.0f})", file=out)
        for f in r["flags"]:
            print(f"        dealbreaker: {f}", file=out)
    print("\nShoot the top one. If the top one is under 50, none of these are the hook.\n",
          file=out)


def main():
    ap = argparse.ArgumentParser(description="Score a Reel hook on five properties.")
    ap.add_argument("input", nargs="?", default="-", help="file with one hook per line, or -")
    ap.add_argument("--hook", help="score a single hook given on the command line")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--lang", choices=["auto", "en", "pt"], default="auto",
                    help="language of the hooks (default: detect per line)")
    args = ap.parse_args()

    if args.hook:
        lines = [args.hook]
    else:
        raw = sys.stdin.read() if args.input == "-" else open(args.input, encoding="utf-8").read()
        lines = [l.strip() for l in raw.splitlines() if l.strip()]
    if not lines:
        print("nothing to score", file=sys.stderr)
        sys.exit(2)

    payload = []
    for line in lines:
        results, overall, verdict, flags = run(line, args.lang)
        payload.append({
            "hook": line,
            "checks": {k: {"score": round(v[0], 1), "detail": v[1]} for k, v in results.items()},
            "weakest": min(CHECKS, key=lambda c: results[c][0]),
            "flags": flags,
            "score": round(overall, 1),
            "verdict": verdict,
        })

    if args.json:
        print(json.dumps(payload if len(payload) > 1 else payload[0], indent=2, ensure_ascii=False))
        return

    if len(payload) == 1:
        results, overall, verdict, flags = run(lines[0], args.lang)
        render_one(lines[0], results, overall, verdict, flags)
    else:
        render_table(sorted(payload, key=lambda r: -r["score"]))

    sys.exit(0 if max(p["score"] for p in payload) >= 70 else 1)


if __name__ == "__main__":
    main()
