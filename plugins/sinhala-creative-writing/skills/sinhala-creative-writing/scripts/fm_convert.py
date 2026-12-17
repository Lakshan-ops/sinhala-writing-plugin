#!/usr/bin/env python3
"""Convert legacy FM-Abhaya-encoded Sinhala text to Unicode.

  python fm_convert.py to-unicode in.txt [out.txt]

Many Sri Lankan documents and PDFs were typed in non-Unicode "FM" fonts (FM-Abhaya,
FM-Malithi, FM-Ganganee...). Extracted text from them looks like `úhrK újrK`. This turns
it into real Sinhala Unicode (වියරණ විවරණ). Always spot-check the output: rare ligatures
may be left as-is, shown with the original character.
English words inside FM documents come out as Sinhala gibberish (the font reused
Latin key codes); restore those by hand.
"""
import re
import sys

# Multi-char and precomposed tokens (longest first is enforced below).
TOKENS = {
    # independent vowels
    "wd": "ආ", "we": "ඇ", "wE": "ඈ", "w": "අ", "b": "ඉ", "B": "ඊ", "W!": "ඌ", "W": "උ",
    "t": "එ", "T": "ඔ",
    # consonants
    "l": "ක", "L": "ඛ", ".": "ග", ">": "ඝ", "X": "ඞ", "`": "ඟ", "p": "ච", "P": "ඡ", "c": "ජ",
    "CO": "ඣ", "C": "ක්", "[": "ඤ", "{": "ඥ", "g": "ට", "G": "ඨ", "v": "ඩ", "V": "ඪ", "K": "ණ", "~": "ඬ",
    ";": "ත", ":": "ථ", "o": "ද", "O": "ධ", "|": "ඳ", "k": "න", "m": "ප", "M": "ඵ", "n": "බ",
    "N": "භ", "u": "ම", "U": "ඹ", "h": "ය", "r": "ර", ",": "ල", "j": "ව", "Y": "ශ", "I": "ෂ",
    "i": "ස", "y": "හ", "<": "ළ", "*": "ෆ",
    # precomposed consonant + sign
    "ú": "වි", "ù": "වී", "ê": "ධි", "ë": "ධී", "Í": "රී", "ß": "රි", "ñ": "මි", "ò": "මී",
    "È": "දි", "§": "දී", "ÿ": "දු", "¥": "දූ", "¢": "ඳි", "£": "ඳී", "¿": "ළු", "á": "ටි",
    "â": "ටී", "ì": "බි", "î": "බී", "ï": "ම්", "Ü": "ට්", "õ": "ව්", "í": "බ්",
    "É": "ච්", "þ": "ඡ්", "Ê": "ජ්", "Ñ": "චි", "Ö": "චී", "ð": "ජි", "Ô": "ජී", "Ò": "ඥ",
    "Ó": "ථි", "Å": "ඛි", "Õ": "ඟ", "Ù": "ඞ්", "¨": "ලු", "Æ": "ලූ", "±": "දැ", "ó": "මී",
    "à": "ටී", "ã": "ඩී", "ä": "ඩි", "è": "ධ්", "ø": "ද්\u200dර", "÷": "ඳු", "J": "න්",
    "´": "ඕ", "R": "ඍ", "RD": "ඎ", "Ì": "ඏ", "Ï": "ඐ", "F": "ෆ",
    # signs
    "d": "ා", "e": "ැ", "E": "ෑ", "s": "ි", "S": "ී", "q": "ු", "=": "ු", "Q": "ූ", "+": "ූ",
    "D": "ෘ", "DD": "ෲ", "a": "්", "H": "්‍ය", "%": "්‍ර", "x": "ං", "#": "ඃ", "!": "ෟ",
    # punctuation re-used by FM
    "'": ".", '"': ",", "^": "(", "&": ")", "@": "?", "$": "/", "«": "+", "¬": "+",
    "_": ",", "/": "\x04", "z": "‘", "Z": "’", "—": "“", "˜": "”", "¸": "i", "¹": "v",
    "\uf0a6": "•", "\uf0b7": "•", "\uf0d8": "•", "\uf097": "•", "\uf076": "•", "￼": "",
}
PRE, PRE2, REPAYA = "\x01", "\x02", "\x03"
_KEYS = sorted(TOKENS, key=len, reverse=True)
_RX = re.compile("ff|f|¾|" + "|".join(re.escape(k) for k in _KEYS))
CONS = "[ක-ෆ]"
CLUSTER = CONS + "(?:්‍[යර])?"


def to_unicode(s):
    def rep(m):
        k = m.group(0)
        return {"ff": PRE2, "f": PRE, "¾": REPAYA}.get(k, TOKENS.get(k, k))
    s = s.replace("fÉþ", "Éfþ")  # ච්ඡේ: prefix belongs to the second half of the conjunct
    u = _RX.sub(rep, s)
    u = re.sub(REPAYA + "(" + CONS + ")", "ර්‍\\1", u)
    u = re.sub(PRE2 + "(" + CLUSTER + ")", "\\1ෛ", u)
    u = re.sub(PRE + "(" + CLUSTER + ")ා්", "\\1ෝ", u)
    u = re.sub(PRE + "(" + CLUSTER + ")ා", "\\1ො", u)
    u = re.sub(PRE + "(" + CLUSTER + ")ෟ", "\\1ෞ", u)
    u = re.sub(PRE + "(" + CLUSTER + ")්", "\\1ේ", u)
    u = re.sub(PRE + "(" + CLUSTER + ")", "\\1ෙ", u)
    u = u.replace(PRE + "එ", "ඓ")
    u = re.sub(REPAYA + "(" + CONS + ")", "ර්\u200d\\1", u)
    for a, b in (("රැ", "රු"), ("රෑ", "රූ"), ("එ්", "ඒ"), ("ඔ්", "ඕ"), ("ඔෟ", "ඖ"), ("අා", "ආ")):
        u = u.replace(a, b)
    # leftovers: a lone repaya mark stands for ර් itself; drop unmatched prefix markers
    u = u.replace("\x04", "රැ")  # the "/" key is a precomposed රැ (kept apart from the රු fix above)
    u = u.replace(" ූ ", " + ")  # a free-standing "+" key is a plus sign, not ූ
    u = u.replace("ෟ", "!")  # a gayanukitta not consumed above was an exclamation mark
    return u.replace(REPAYA, "ර්\u200d").replace(PRE2, "").replace(PRE, "")


def main(argv):
    if len(argv) < 2 or argv[0] != "to-unicode":
        print(__doc__); return 1
    out = to_unicode(open(argv[1], encoding="utf-8").read())
    if len(argv) > 2:
        open(argv[2], "w", encoding="utf-8").write(out)
    else:
        print(out)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
