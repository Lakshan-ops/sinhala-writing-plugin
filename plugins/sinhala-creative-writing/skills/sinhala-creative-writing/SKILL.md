---
name: sinhala-creative-writing
description: Write, edit, proofread and publish Sinhala (සිංහල) creative work, and set Sinhala exam papers with marking schemes. Covers novels (නවකතා), short stories (කෙටිකතා), children's books, poems (සිව්පද, නිසඳැස්, ගී පද), lyrics, essays and dialogue, with correct written grammar (ලිඛිත), natural spoken Sinhala (කථන), and properly rendered Sinhala fonts in PDF/DOCX/EPUB. Builds O/L, A/L and term-test style papers (MCQ, comprehension, précis, essay, grammar) with ලකුණු දීමේ පටිපාටිය. Converts Singlish ("mama gedara giyaa") and legacy FM-font text to Unicode, checks sivpada rhyme and meter, and finds rhymes from a 15,000-word lexicon. Use whenever the user writes in Sinhala or Singlish, wants anything written in Sinhala, mentions කවි, කතා, පොත, ප්‍රශ්න පත්‍ර or Sri Lankan literature, or wants a Sinhala document formatted, even if they don't say "creative writing".
---

# Sinhala creative writing

This skill helps someone write in Sinhala the way a skilled Sri Lankan writer would, then turns
the result into a properly typeset book. It has two halves:

1. **Writing well**: grammar, register, natural voice, poetic form (references/).
2. **Producing the book**: lexicon tools, converters and exporters (scripts/).

Reply in the language the user writes in. If they write in Sinhala or Singlish, explain in Sinhala.
Sinhala text you produce is always Unicode.

## The three rules that matter most

1. **Pick the register deliberately.** Sinhala has two grammars: written (ලිඛිත: මම යමි, ඔහු ගියේය)
   and spoken (කථන: මං යනවා, එයා ගියා). Literary prose uses written narration and spoken
   dialogue. Mixing them inside a narration sentence reads as an error. When it isn't obvious,
   ask, or state which you chose. → `references/language-register.md`
2. **Sound native, not translated.** Think the scene in Sinhala, then write. Use kinship terms instead of
   "you", doubled words, sentence particles, local detail and real proverbs, and avoid English sentence
   frames. → `references/natural-voice.md`
3. **Get the letters and agreement right.** One letter changes the meaning (මල flower / මළ dead,
   කල time / කළ did). Written verbs must agree with the subject in person, number and gender.
   → `references/correct-vs-incorrect.md`, then `references/grammar-rules.md` for the full rules.

## Which reference to read

| Task | Read |
|---|---|
| Any prose or narration in written Sinhala | language-register.md, natural-voice.md |
| Dialogue, a casual narrator, lyrics in a pop or folk voice | spoken-sinhala.md |
| Proofreading or "correct my Sinhala" | correct-vs-incorrect.md, grammar-rules.md |
| Tricky agreement (honorifics, collectives, passive, quoted clauses) | grammar-rules.md |
| Poems, songs, children's rhymes | poetry-forms.md |
| Novels, short stories, children's books, forewords | prose-craft.md |
| Formatting, fonts, page size, ISBN, printing | publishing.md |
| Exam / term-test / model papers and marking schemes (O/L, A/L, school) | exam-papers.md |

Read only what the task needs. They are written to be skimmed by section.

## Workflow

Most requests fit one or more of these modes. Do the ones the user is asking for, and offer the next.

1. **Idea (අදහස):** brainstorm themes, titles, characters and settings rooted in Sri Lankan life.
   Offer 3–5 distinct directions rather than one.
2. **Outline (සැලැස්ම):** chapter plan or poem structure. For long work, keep a
   `manuscript/notes.md` (characters, places, timeline, chosen register) so later chapters stay consistent.
3. **Draft (කෙටුම්පත):** write in the agreed form and register. Long works go one chapter
   per file: `manuscript/01-….md`.
4. **Edit (සංස්කරණය):** run the self-checks below, fix them, and tell the user briefly what you
   changed and why (they are often learning, so explain the rule in one line).
5. **Publish (පොත):** export with `build_book.py`.

### Self-check before showing any Sinhala draft

- Register consistent? Narration in one register, dialogue natural.
- Written verbs agree with their subjects? (අපි යමු, not ~~අපි යමි~~; ඇය ගියාය, not ~~ඇය ගියේය~~)
- ණ/න, ළ/ල, ශ/ෂ checked for the words in correct-vs-incorrect.md?
- Any sentence that sounds translated from English? Rewrite it.
- For a sivpada, run `scripts/sivpada.py`.
- **Native-reader pass:** reread as a Sinhala teacher, a village grandmother and a Colombo teenager would, and fix whatever would make any of them stop (natural-voice.md §7). Mark lines you're unsure of for the user.
- If the project has `sinhala-style.md`, follow it. When the user corrects your Sinhala, offer to record the rule there (natural-voice.md §8).

Then run the mechanical checks on files:

```bash
python scripts/sinhala_tools.py normalize draft.md --write   # fix ZWJ / split vowel signs
python scripts/lexicon.py check draft.md                      # flags likely misspellings
```

`lexicon.py check` proposes alternatives such as කලු → කළු. Review them before changing anything.
Common modern and spoken words in `data/common_modern.txt` are never flagged; the rest of the
list leans classical, so "not found" often means a correct modern word. Never auto-replace.
When you confirm a flagged word is correct, you may add it to `common_modern.txt`.

## Tools (scripts/, Python 3 standard library only)

| Command | What it does |
|---|---|
| `sinhala_tools.py singlish "mama gedara giyaa"` | Singlish → Sinhala (`scheme` prints the key). Reread the output: Singlish is ambiguous, so fix words using context. |
| `sinhala_tools.py normalize FILE [--write]` | Unicode clean-up (ZWJ for ්‍ය / ්‍ර, single-codepoint vowel signs) |
| `sinhala_tools.py syllables "…"` | Splits into aksharas |
| `lexicon.py lookup WORD` | Known? How common? Similar spellings (ණ/න, ළ/ල …) |
| `lexicon.py rhyme ENDING` | Words ending in a sound, for එළිසම and song rhymes |
| `lexicon.py elevate WORD` | Pali/tatsama synonyms. Needs the optional `data/pali_sinhala_glossary.tsv`; without it, suggest elevated words yourself (සූර්යයා → දිවාකර, භානු …) |
| `lexicon.py meaning WORD` / `starts PREFIX` | Glossary meaning (needs the optional glossary) / prefix search |
| `sivpada.py FILE` | Mātrā count per line + end-rhyme check per stanza |
| `fm_convert.py to-unicode IN [OUT]` | Legacy FM-Abhaya text (from old PDFs or Word files) → Unicode |
| `build_book.py SRC --out PATH` | Book export to PDF / DOCX / EPUB / HTML |

The data is in `data/`: `sinhala_words.tsv` (word, frequency), built from the Buddhadatta and Sumangala
Pali–Sinhala dictionaries (pitaka.lk offline edition). The Pali glossary is optional and not
bundled. Prefer elevated words you know are used in Sinhala literature (දිවාකර, භානු, චන්ද්‍ර).

## Export

Write the manuscript as Markdown with an optional metadata block (see the top of
`scripts/build_book.py` for every field):

```markdown
---
title: හිරු බසින ගම
author: …
layout: novel        # novel | poetry | children
---
# පළමු පරිච්ඡේදය
පාඨය…

```poem
කවි පදය එක
කවි පදය දෙක
```
```

```bash
python scripts/build_book.py manuscript/ --out out/book --formats pdf,docx,epub,html
```

- **PDF** is printed with the local Chrome/Edge, which shapes Sinhala correctly. Don't swap in
  reportlab or fpdf: they break vowel signs and conjuncts. If no browser is found, the script
  writes HTML to print from a browser.
- **DOCX** uses Noto Serif or Sans Sinhala by name. Tell the user to install the fonts from `assets/fonts/`
  (SIL OFL, free for print) on any computer that opens it, or Word will substitute Iskoola Pota.
- Layouts: `novel` (Demy, serif 12pt, line height 1.8), `poetry` (centred stanzas),
  `children` (square page, sans 18pt; mark page turns with `<!-- page -->`, and images
  go in with `![caption](img.png)`).
- After exporting, open or render the PDF and look at a page to confirm nothing is broken
  (vowel signs detached, boxes instead of letters). That check is what proves the export worked.

## Exam papers and marking schemes

Teachers can ask for a Sinhala language or literature paper with its ලකුණු දීමේ පටිපාටිය.
Read `references/exam-papers.md`: it gives the A/L structure, question types and how marks are
awarded, and a starting template is in `assets/templates/`. Papers are original work under the
user's school or institute name. Never brand them as from the Department of Examinations or copy
past-paper questions. Check that the marks add up, that every MCQ has exactly one right answer,
and that grammar answers follow grammar-rules.md. Export with `layout: exam`.

## Printing presses and FM fonts

Some Sri Lankan presses still want FM-Abhaya (non-Unicode). `fm_convert.py` reads FM→Unicode.
For Unicode→FM, tell the user to ask the press to convert, or to use a converter they trust,
and to proofread conjuncts afterwards.

## Things to avoid

- Don't invent proverbs, quotations from real authors, or ISBNs.
- Don't put written-register verb endings in a character's casual speech, or spoken
  endings (-නවා / -ආ) in formal narration.
- Don't over-elevate: a children's story full of Pali tatsama words fails its readers. Match
  vocabulary to the audience (see the tier table in spoken-sinhala.md).
- Strong profanity: only if the user asks and the scene calls for it. Otherwise imply it.
