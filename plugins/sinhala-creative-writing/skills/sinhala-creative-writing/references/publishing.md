# පොත් සැකසීම — Book layout and publishing

## Front matter, in order

1. Title page: title, subtitle, author (කර්තෘ)
2. Copyright page (හිමිකම): © year, author, ISBN if any, printer/publisher
3. Dedication (කැපවීම / තිළිණය), optional
4. Foreword (පෙරවදන / හැඳින්වීම)
5. Contents (පටුන), generated automatically by the build script

## Typography for Sinhala

Sinhala vowel signs sit above and below the letter and need room.

- Body size: **12–13 pt** for print (11 pt looks cramped), 14–16 pt for children.
- Line height: **1.7–1.9** (English books use ~1.4).
- Fonts bundled in `assets/fonts/` (SIL Open Font License, free for print and commercial use):
  - **Noto Serif Sinhala:** the body text of novels, poetry and anything literary.
  - **Noto Sans Sinhala:** headings, children's books, modern and clean layouts.
- Justified text works with Sinhala but can leave gaps. Left-aligned is safer for narrow pages.

## Page sizes

| Use | Size |
|---|---|
| Common Sri Lankan novel / poetry book | Demy, 5.5 × 8.5 in (≈140 × 216 mm) |
| Larger trade paperback | A5 (148 × 210 mm) |
| Children's picture book | 8 × 8 in or A4 |
| Home printing / review copy | A4 |

## ISBN in Sri Lanka

ISBNs are issued free by the **National Library and Documentation Services Board**
(ජාතික පුස්තකාල හා ප්‍රලේඛන සේවා මණ්ඩලය), Colombo 07. Leave a placeholder
`ISBN: ___` unless the user gives a number, and never invent one.

## Legacy FM fonts

Many Sri Lankan presses still use non-Unicode fonts (FM-Abhaya, DL-Manel). This skill exports
Unicode. If a printer asks for FM, tell the user to ask the printer to convert it, or to use a
Unicode→FM converter they trust, and to proofread the result carefully: conversion often
breaks conjuncts.

## Exporting

See SKILL.md "Export". In short:

```bash
python scripts/build_book.py manuscript/ --out out/my-book --formats pdf,docx,epub,html
```
