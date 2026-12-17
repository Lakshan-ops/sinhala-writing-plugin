# Sinhala Creative Writing — Claude Code plugin

**සිංහල නිර්මාණාත්මක ලේඛනය** — a Claude Code plugin that helps you write, proofread and publish
in Sinhala, the way a skilled Sri Lankan writer would.

## What it does

- **Poems (කවි):** සිව්පද with a rhyme (එළිසම) and line-length checker, නිසඳැස්, song lyrics, children's rhymes.
- **Stories and books:** novels, short stories (කෙටිකතා), children's books. Narration is in written
  Sinhala (ලිඛිත) and dialogue in natural spoken Sinhala (කථන).
- **Proofreading:** subject–verb agreement, ණ/න and ළ/ල errors, spoken words mixed into formal
  writing. Each fix comes with a one-line explanation of the rule.
- **Exam papers:** O/L, A/L and term-test style Sinhala papers (MCQ, comprehension, précis, essay,
  grammar) with a matching marking scheme (ලකුණු දීමේ පටිපාටිය). Papers carry your own school or
  institute name.
- **Export:** PDF, Word (DOCX), EPUB and HTML with correctly rendered Sinhala fonts (Noto Serif / Sans Sinhala included).
- **Tools:** Singlish → Sinhala (`mama gedara giyaa` → මම ගෙදර ගියා), legacy FM-font text → Unicode,
  rhyme finder, spell-check suggestions.

See [`examples/`](examples) for a sample poem, story, proofreading, exam paper and marking scheme.

## Install

In Claude Code:

```
/plugin marketplace add Lakshan-ops/sinhala-writing-plugin
/plugin install sinhala-creative-writing@sinhala-writing
```

Or from a terminal:

```bash
claude plugin marketplace add Lakshan-ops/sinhala-writing-plugin
claude plugin install sinhala-creative-writing@sinhala-writing
```

Restart Claude Code after installing.

## Use

Just ask, in Sinhala, Singlish or English. For example:

- `වැස්ස ගැන සිව්පද තුනක් ලියන්න, PDF එකක් ලෙස`
- `Write a short story about Avurudu with natural dialogue`
- `mage meka check karala denna: මම ඊයේ ගෙදර ගියේය.`
- `Make a Grade 9 Sinhala term test out of 40 with a marking scheme`

## Requirements

- Python 3 (standard library only).
- Google Chrome or Microsoft Edge for PDF export. Without one, the plugin writes HTML you can print to PDF.
- For Word files, install the fonts in `plugins/sinhala-creative-writing/skills/sinhala-creative-writing/assets/fonts/`.

## Notes

- The spell checker's word list leans classical, so treat its suggestions as hints.
- Generated grammar answers and exam papers should be reviewed by a Sinhala teacher before use with students.
- Exam papers are original work and are never branded as from the Department of Examinations.

## Licence

See [LICENSE](LICENSE) and [SOURCES.md](plugins/sinhala-creative-writing/skills/sinhala-creative-writing/SOURCES.md).
