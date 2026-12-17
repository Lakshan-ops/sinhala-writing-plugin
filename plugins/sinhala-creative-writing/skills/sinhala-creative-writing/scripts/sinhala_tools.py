#!/usr/bin/env python3
"""Sinhala text utilities (stdlib only).

  python sinhala_tools.py singlish "mama gedara giyaa"      # Singlish -> Sinhala Unicode
  python sinhala_tools.py singlish -f draft.txt             # convert a whole file (prints result)
  python sinhala_tools.py normalize file.md [--write]       # fix ZWJ / split vowel signs
  python sinhala_tools.py syllables "කවියක් ලියමු"           # split into aksharas
  python sinhala_tools.py scheme                            # print the Singlish key

Singlish is ambiguous (d = ද or ඩ? n = න or ණ?). The converter follows one fixed scheme
(run `scheme` to see it). After converting, always reread the result and fix words where
the user clearly meant a different letter: the model knows the language better than the table.
"""
import re
import sys
import unicodedata

HAL = "\u0DCA"
ZWJ = "\u200D"

# Longest keys first is handled at match time.
CONSONANTS = {
    "zdh": "ඳ", "zd": "ඬ", "zg": "ඟ", "zb": "ඹ", "zj": "ඦ",
    "GN": "ඥ", "KN": "ඤ", "kn": "ඤ",
    "kh": "ඛ", "gh": "ඝ", "Ch": "ඡ", "ch": "ච", "jh": "ඣ",
    "Th": "ථ", "th": "ත", "Dh": "ඪ", "dh": "ධ", "ph": "ඵ", "bh": "භ",
    "Sh": "ෂ", "sh": "ශ",
    "k": "ක", "g": "ග", "c": "ච", "j": "ජ", "t": "ට", "T": "ඨ", "D": "ඩ", "d": "ද",
    "N": "ණ", "n": "න", "p": "ප", "b": "බ", "m": "ම", "y": "ය", "r": "ර",
    "l": "ල", "L": "ළ", "w": "ව", "v": "ව", "s": "ස", "h": "හ", "f": "ෆ",
}
# (independent vowel, vowel sign)
VOWELS = {
    "aa": ("ආ", "ා"), "Aa": ("ඈ", "ෑ"), "ae": ("ඇ", "ැ"), "Ae": ("ඈ", "ෑ"), "aee": ("ඈ", "ෑ"),
    "ii": ("ඊ", "ී"), "uu": ("ඌ", "ූ"), "ee": ("ඒ", "ේ"), "oo": ("ඕ", "ෝ"),
    "ai": ("ඓ", "ෛ"), "au": ("ඖ", "ෞ"), "Ru": ("ඍ", "ෘ"),
    "a": ("අ", ""), "A": ("ඇ", "ැ"), "i": ("ඉ", "ි"), "u": ("උ", "ු"),
    "e": ("එ", "ෙ"), "o": ("ඔ", "ො"),
}
SPECIAL = {"x": "ං", "H": "ඃ"}

C_KEYS = sorted(CONSONANTS, key=len, reverse=True)
V_KEYS = sorted(VOWELS, key=len, reverse=True)


def _match(s, i, keys):
    for k in keys:
        if s.startswith(k, i):
            return k
    return None


def singlish_word(w):
    out, i, n = [], 0, len(w)
    while i < n:
        # "nh" mid-word -> anusvara + h  (sinhala -> සිංහල)
        if w.startswith("nh", i) and i > 0:
            out.append("ං"); i += 1; continue
        if w[i] in SPECIAL:
            out.append(SPECIAL[w[i]]); i += 1; continue
        ck = _match(w, i, C_KEYS)
        if ck:
            out.append(CONSONANTS[ck]); i += len(ck)
            vk = _match(w, i, V_KEYS)
            if vk:
                out.append(VOWELS[vk][1]); i += len(vk)
            else:
                # consonant cluster: y / r after a consonant -> yansaya / rakaransaya
                nk = _match(w, i, C_KEYS)
                if nk in ("y", "r") and _match(w, i + 1, V_KEYS) and out[-1] not in ("ය", "ර"):
                    out.append(HAL + ZWJ)
                else:
                    out.append(HAL)
            continue
        vk = _match(w, i, V_KEYS)
        if vk:
            out.append(VOWELS[vk][0]); i += len(vk); continue
        out.append(w[i]); i += 1
    return "".join(out)


def singlish(text):
    return re.sub(r"[A-Za-z]+", lambda m: singlish_word(m.group(0)), text)


def normalize(text):
    text = unicodedata.normalize("NFC", text)
    # split vowel signs -> single code points
    text = text.replace("\u0DD9\u0DCF", "\u0DDC").replace("\u0DD9\u0DCA", "\u0DDA")
    text = text.replace("\u0DDC\u0DCA", "\u0DDD").replace("\u0DD9\u0DDF", "\u0DDE")
    # missing ZWJ in yansaya / rakaransaya
    text = re.sub("([\u0D9A-\u0DC6])\u0DCA([යර])", "\\1\u0DCA\u200D\\2", text)
    text = text.replace("\u200D\u200D", "\u200D")
    return text


CONS = "[\u0D9A-\u0DC6]"
AKSHARA = re.compile(
    "(?:" + CONS + "(?:\u0DCA\u200D" + CONS + ")*[\u0DCF-\u0DDF\u0DF2\u0DF3\u0DCA]?"
    "|[\u0D85-\u0D96])[\u0D82\u0D83]?"
)


def syllables(word):
    return AKSHARA.findall(word)


def main(argv):
    if not argv or argv[0] in ("-h", "--help"):
        print(__doc__); return 0
    cmd, rest = argv[0], argv[1:]
    if cmd == "scheme":
        print("Consonants:"); [print(f"  {k:4} {v}") for k, v in CONSONANTS.items()]
        print("Vowels (independent / sign):"); [print(f"  {k:4} {a} {b or '(inherent)'}") for k, (a, b) in VOWELS.items()]
        print("Specials: x = ං, H = ඃ ; 'nh' inside a word = ංහ ; consonant+y/r+vowel = ්‍ය / ්‍ර")
        return 0
    if cmd == "singlish":
        text = open(rest[1], encoding="utf-8").read() if rest[:1] == ["-f"] else " ".join(rest)
        print(normalize(singlish(text))); return 0
    if cmd == "normalize":
        p = rest[0]; t = open(p, encoding="utf-8").read(); nt = normalize(t)
        if "--write" in rest:
            open(p, "w", encoding="utf-8").write(nt)
            print(f"normalized {p} ({'changed' if nt != t else 'no changes'})")
        else:
            print(nt)
        return 0
    if cmd == "syllables":
        for w in " ".join(rest).split():
            print(w, "→", " | ".join(syllables(w)))
        return 0
    print(__doc__); return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
