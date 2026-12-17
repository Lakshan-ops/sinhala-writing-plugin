# කාව්‍ය ආකෘති — Sinhala poetry forms

## Contents
1. සිව්පද (sivpada): classical four-line rhymed verse
2. නිසඳැස් (nisadas): free verse
3. ගීත / ගී පද: song lyrics
4. Children's rhymes (ළමා කවි)
5. Short forms (හයිකු-style)
6. Poetic devices (අලංකාර)
7. Checking a verse with the script

## 1. සිව්පද (sivpada)

The traditional form, used from ජන කවි (folk verse) to classical poetry and modern popular kavi.

- **Four lines (පාද)** per stanza.
- **එළිසමය (end rhyme):** all four lines end on the same sound, usually the same final syllable.
  This is the defining feature. Lines ending ...යා / ...යා / ...යා / ...යා are the norm in ජන කවි.
- **Balanced length:** the four lines should have about the same මාත්‍රා (syllable weight)
  count, so the verse can be chanted. A short vowel is 1 mātrā and a long vowel 2.
  A hal letter (්) and ං usually add weight to the preceding syllable.
  The script reports counts. Aim for lines within ±1–2 mātrā of each other.
- **Language:** usually written register, with elevated or තද්භව vocabulary, sandhi and
  compounds used to fit the meter.

Example shape (folk-style, for structure only):

> කිරි කළයක් හිස තබාන **යන්නී**
> දුර ගම් මඟ හෙමිහිට පය **තබන්නී**
> …

Each line ends in -න්නී: that is the එළිසම.

Write sivpada in stanzas separated by a blank line. In book exports, put them inside a
```` ```poem ```` block so line breaks are kept and the stanza is centred.

## 2. නිසඳැස් (nisadas)

Free verse that rose in the 1940s–60s (the කොළඹ යුගය was mainly rhymed; the පේරාදෙණි school
pushed නිසඳැස්). There is no fixed rhyme or meter.

- Strength comes from imagery, line breaks and compression.
- Often uses spoken or mixed register deliberately.
- Avoid simply chopping prose into lines: every break should do work.

## 3. ගීත (song lyrics)

- Typical structure: **ස්ථායී** (the opening refrain/pallavi) + **අන්තරා** (verses), with
  the ස්ථායී returning between them.
- Lines need to be singable: open vowels at line ends, rhyme or near-rhyme at the end of each
  couplet, consistent syllable counts in matching lines.
- Mark sections in the manuscript: `**ස්ථායී**`, `**අන්තරා 1**`.

## 4. Children's rhymes

- Short lines, strong rhythm, repetition and onomatopoeia (ටක් ටක්, චූ චූ).
- Everyday vocabulary and spoken forms are fine. Concrete images: animals, rain, fruit, school.
- 2–4 short stanzas is plenty.

## 5. Short forms

Sinhala හයිකු and short imagist pieces are popular. Syllable counting is loose. Aim for
one sharp image, often seasonal (වැස්ස, වෙසක්, අවුරුදු).

## 6. Poetic devices (අලංකාර)

- **අනුප්‍රාසය:** repeated consonant sounds (alliteration).
- **උපමාව:** simile (… වැනි, … සේ, … මෙන්).
- **රූපකය:** metaphor.
- **එළිසමය:** end rhyme (see above).
- Elevated synonyms: `python scripts/lexicon.py elevate සඳ` gives Pali/tatsama options. Rhyme
  candidates: `python scripts/lexicon.py rhyme න්නී`.

## 7. Checking a verse

```bash
python scripts/sivpada.py poem.txt
```

It splits each stanza into lines, counts mātrā per line, shows each line's final syllable and
flags stanzas whose endings don't match or whose line lengths differ by more than 2.
Treat it as a helper: the ear decides. Fix real problems and ignore pedantic ones.
