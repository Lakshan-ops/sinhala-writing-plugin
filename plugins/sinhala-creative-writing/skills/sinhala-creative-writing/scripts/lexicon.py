#!/usr/bin/env python3
"""Look up words in the bundled Sinhala lexicon (stdlib only).

Data (in ../data, built from the offline Buddhadatta and Sumangala Pali–Sinhala dictionaries
distributed by pitaka.lk):
  sinhala_words.tsv          ~15k Sinhala words taken from the dictionary definitions, with counts
  pali_sinhala_glossary.tsv  ~19.6k Pali headwords (in Sinhala script) -> short Sinhala meanings

  python lexicon.py lookup කළ            # is it known? how common? close spellings?
  python lexicon.py starts සිත           # words starting with a prefix
  python lexicon.py rhyme න්නී [-n 40]    # words ending with a sound (for එළිසම / rhymes)
  python lexicon.py elevate සූර්යයා       # Pali/tatsama words whose meaning includes this word
  python lexicon.py meaning අංසුමාලි       # meaning of a Pali/tatsama word
  python lexicon.py check draft.md       # list words not found (review them; don't auto-fix)

Coverage note: the word list leans classical and formal. Modern, colloquial and inflected
forms are often missing, so "not found" means "look again", not "wrong".
"""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "..", "data")
WORD_RE = re.compile(r"[඀-෿‍]+")
# letter pairs people really confuse; only these trigger "usually spelled" warnings on known words
CONFUSABLE = [("න", "ණ"), ("ල", "ළ"), ("ශ", "ෂ")]
SWAPS = [("න", "ණ"), ("ල", "ළ"), ("ශ", "ෂ"), ("ස", "ශ"), ("ද", "ඩ"), ("ත", "ට"), ("ි", "ී"), ("ු", "ූ"), ("ෙ", "ේ"), ("ො", "ෝ")]


def load_words():
    words = {}
    with open(os.path.join(DATA, "sinhala_words.tsv"), encoding="utf-8") as f:
        next(f)
        for line in f:
            w, c = line.rstrip("\n").split("\t")
            words[w] = int(c)
    return words


def load_common():
    """Hand-checked modern/spoken words that are never flagged (data/common_modern.txt)."""
    out = set()
    path = os.path.join(DATA, "common_modern.txt")
    if os.path.exists(path):
        for line in open(path, encoding="utf-8"):
            if not line.startswith("#"):
                out.update(line.split())
    return out


def load_glossary():
    rows = []
    path = os.path.join(DATA, "pali_sinhala_glossary.tsv")
    if not os.path.exists(path):
        sys.exit("The Pali–Sinhala glossary (data/pali_sinhala_glossary.tsv) is not included in this "
                 "edition, so 'elevate' and 'meaning' are unavailable. Suggest elevated words from your "
                 "own knowledge of Sinhala literature instead.")
    with open(path, encoding="utf-8") as f:
        next(f)
        for line in f:
            p = line.rstrip("\n").split("\t")
            if len(p) == 3:
                rows.append(p)
    return rows


def variants(w, pairs=None):
    out = set()
    for a, b in pairs or SWAPS:
        for x, y in ((a, b), (b, a)):
            i = w.find(x)
            while i != -1:
                out.add(w[:i] + y + w[i + len(x):])
                i = w.find(x, i + 1)
    out.discard(w)
    return out


def known(w, words):
    """Accept a word if it or a stem (common suffixes stripped) is in the list."""
    if w in words:
        return True
    for suf in ("යෙන්", "යට", "යේ", "යක්", "ය", "ක්", "ට", "න්", "ගේ", "ගෙන්", "යි", "ද", "ත්", "ම", "ත"):
        if w.endswith(suf) and w[: -len(suf)] in words:
            return True
    return False


def main(argv):
    if len(argv) < 2:
        print(__doc__); return 1
    cmd, arg = argv[0], argv[1]
    limit = int(argv[argv.index("-n") + 1]) if "-n" in argv else 30
    if cmd in ("lookup", "starts", "rhyme", "check"):
        words = load_words()
    if cmd == "lookup":
        print(f"{arg}: {'found, count ' + str(words[arg]) if arg in words else 'not in list'}")
        alts = [(v, words[v]) for v in variants(arg) if v in words]
        if alts:
            print("similar spellings in list:", ", ".join(f"{v} ({c})" for v, c in sorted(alts, key=lambda x: -x[1])))
    elif cmd == "starts":
        hits = sorted((w for w in words if w.startswith(arg)), key=lambda w: -words[w])
        print("\n".join(hits[:limit]))
    elif cmd == "rhyme":
        hits = sorted((w for w in words if w.endswith(arg) and w != arg), key=lambda w: -words[w])
        print("\n".join(hits[:limit]) or "(none: try a shorter ending)")
    elif cmd == "elevate":
        hits = [r for r in load_glossary() if re.search(r"(^|[\s;,.(])" + re.escape(arg), r[2])]
        for p, g, m in hits[:limit]:
            print(f"{p}\t[{g}]\t{m}")
        if not hits:
            print("(none: try the base form without suffixes, e.g. සූර්ය instead of සූර්යයාගේ)")
    elif cmd == "meaning":
        hits = [r for r in load_glossary() if r[0] == arg or r[0].startswith(arg)]
        for p, g, m in hits[:limit]:
            print(f"{p}\t[{g}]\t{m}")
    elif cmd == "check":
        text = open(arg, encoding="utf-8").read()
        common = load_common()
        seen, missing, suspicious = set(), [], []
        for w in WORD_RE.findall(text):
            w = w.strip("‍")
            if w in seen or len(w) < 2:
                continue
            seen.add(w)
            if w in common or known(w, {c: 1 for c in common}):
                continue
            if not known(w, words):
                alt = [v for v in variants(w) if v in words]
                missing.append((w, alt))
            else:
                # known, but a one-letter variant is far more common (කලු 7 vs කළු 41)
                c = words.get(w, 0)
                alt = [v for v in variants(w, CONFUSABLE) if words.get(v, 0) >= max(10, 5 * c) and v not in common]
                if c and alt:
                    suspicious.append((w, alt))
        print(f"{len(seen)} distinct words, {len(missing)} not found in lexicon.")
        for w, alt in suspicious:
            print(f"  {w}  → usually spelled: {', '.join(alt)} ?")
        for w, alt in missing:
            if alt:
                print(f"  {w}  → did you mean: {', '.join(alt)} ?")
        plain = [w for w, alt in missing if not alt]
        if plain:
            print("  not found (often fine: modern/colloquial/inflected):", " ".join(plain[:200]))
    else:
        print(__doc__); return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
