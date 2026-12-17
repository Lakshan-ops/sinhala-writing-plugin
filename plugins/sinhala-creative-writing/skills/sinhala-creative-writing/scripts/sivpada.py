#!/usr/bin/env python3
"""Check සිව්පද stanzas: mātrā count per line and end rhyme (එළිසම).

  python sivpada.py poem.txt
  echo "line1\nline2\nline3\nline4" | python sivpada.py -

Stanzas are separated by blank lines. Lines starting with # or ``` are ignored.
Mātrā rule used (simplified traditional count): short vowel = 1, long vowel = 2,
a hal letter (්) adds 1, ං / ඃ add 1. This is a helper for the ear, not a judge.
"""
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sinhala_tools import normalize, syllables  # noqa: E402

LONG_SIGNS = set("ාෑීූේෝෞෛෲ")
LONG_VOWELS = set("ආඈඊඌඒඕඖඓඎ")


def matra(akshara):
    if akshara.endswith(("ං", "ඃ")):
        return matra(akshara[:-1]) + 1
    if akshara.endswith("්"):
        return 1
    last = akshara[-1]
    return 2 if last in LONG_SIGNS or last in LONG_VOWELS else 1


def line_info(line):
    syl = [s for w in line.split() for s in syllables(w)]
    tail = syl[-1] if syl else ""
    # rhyme key: last syllable, plus the hal letter before it if any (e.g. න්නී)
    if len(syl) >= 2 and syl[-2].endswith("්"):
        tail = syl[-2] + tail
    return sum(matra(s) for s in syl), tail


def main(argv):
    if not argv:
        print(__doc__); return 1
    text = sys.stdin.read() if argv[0] == "-" else open(argv[0], encoding="utf-8").read()
    text = normalize(text)
    # In a full manuscript, check only the ```poem blocks.
    blocks = re.findall(r"```[^\n]*\n(.*?)```", text, re.S)
    if blocks:
        text = "\n\n".join(blocks)
    stanzas, cur = [], []
    for raw in text.splitlines():
        line = raw.strip()
        if line.startswith(("#", "```")):
            continue
        if not line:
            if cur:
                stanzas.append(cur); cur = []
            continue
        cur.append(line)
    if cur:
        stanzas.append(cur)
    problems = 0
    for n, st in enumerate(stanzas, 1):
        info = [line_info(l) for l in st]
        print(f"— Stanza {n} —")
        for l, (m, t) in zip(st, info):
            print(f"  [{m:2}] …{t:6}  {l}")
        notes = []
        if len(st) != 4:
            notes.append(f"has {len(st)} lines (sivpada uses 4)")
        tails = {t[-1:] if t else "" for _, t in info}
        full = {t for _, t in info}
        if len(full) > 1:
            notes.append("endings differ: " + " / ".join(t for _, t in info) +
                         (" (same final letter, partial rhyme)" if len(tails) == 1 else ""))
        ms = [m for m, _ in info]
        if ms and max(ms) - min(ms) > 2:
            notes.append(f"line lengths uneven ({min(ms)}–{max(ms)} mātrā)")
        for x in notes:
            print("  ⚠", x)
        problems += bool(notes)
        if not notes:
            print("  ✓ rhyme and length balanced")
    print(f"\n{len(stanzas)} stanza(s), {problems} with notes.")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
