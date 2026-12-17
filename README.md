<img src="plugins/sinhala-creative-writing/.claude-plugin/icon.png" width="96" align="right" alt="">

# Sinhala Creative Writing — Claude Code plugin

**සිංහල නිර්මාණාත්මක ලේඛනය** — a Claude Code plugin that helps you write, proofread and publish
in Sinhala, the way a skilled Sri Lankan writer would.

## Why I built this

Sinhala is spoken by about 17 million people, but AI tools still treat it as an afterthought.
When I tried to write Sinhala with AI, I kept running into the same problems:

- **It sounds translated.** The sentences are grammatical but plainly thought in English first.
  A Sinhala reader notices at once.
- **Written and spoken Sinhala get mixed up.** Sinhala has two grammars: formal written
  (මම යමි, ඔහු ගියේ ය) and everyday spoken (මං යනවා, එයා ගියා). AI mixes them in one sentence,
  writes dialogue in stiff textbook Sinhala, or puts spoken words into formal narration.
- **One letter changes the meaning.** මල is a flower, මළ means dead. කල is time, කළ means did.
  Verbs must agree with the subject in person, number and gender. These are the mistakes a
  teacher marks first, and AI makes them often.
- **Fonts break.** Export Sinhala to PDF with many tools and the vowel signs detach or
  conjuncts like ශ්‍රී and ප්‍ර fall apart. Many presses and old files still use the legacy FM fonts,
  which don't copy or search properly.
- **Teachers have no help setting papers.** Making a Sinhala term test or model paper, with a
  marking scheme that adds up, takes hours.

So I built a plugin that gives Claude what a good Sinhala writer and teacher already know: the
grammar rules, the difference between the written and spoken language, how real people talk,
poetic forms like the සිව්පද, how exam papers are structured and marked, and tools that export
Sinhala correctly. It's for anyone in Sri Lanka who wants to write a poem, a story or a book in
Sinhala, and for teachers making papers for their students.

## Who it's for

- **Writers and poets** drafting කවි, කෙටිකතා or a full novel, who want natural Sinhala and a print-ready book.
- **Teachers and tutors** setting O/L, A/L or school term-test papers with a marking scheme.
- **Students** who want their Sinhala corrected with the rule explained.
- **Anyone typing in Singlish** (`mama gedara giyaa`) who wants proper Sinhala script.
- **People with old FM-font documents** that need converting to Unicode.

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

## Sounds native, not translated

Before showing you a draft, the plugin rereads it as three Sri Lankan readers would: a Sinhala
teacher (grammar and spelling), a village grandmother (natural wording, kinship terms) and a
Colombo teenager (realistic dialogue). It fixes whatever would make any of them stop, and marks
lines it isn't sure about so you can check them.

### Make it write like you

Add a `sinhala-style.md` file to your project with your own rules, for example:

```markdown
- Dialogue: Southern speech
- Say ආච්චි, not ආච්චි අම්මා
- Children's books: no Pali words
```

The plugin follows this file over its own defaults. When you correct its Sinhala, it offers to
add the rule there, so the writing keeps getting closer to your voice.

## Requirements

- Python 3 (standard library only).
- Google Chrome or Microsoft Edge for PDF export. Without one, the plugin writes HTML you can print to PDF.
- For Word files, install the fonts in `plugins/sinhala-creative-writing/skills/sinhala-creative-writing/assets/fonts/`.

## Notes

- The spell checker never flags common modern and spoken words (`data/common_modern.txt`), but its
  main word list leans classical, so treat other suggestions as hints.
- Generated grammar answers and exam papers should be reviewed by a Sinhala teacher before use with students.
- Exam papers are original work and are never branded as from the Department of Examinations.

## Help improve it

The plugin is only as natural as the feedback it gets from native speakers. If a sentence sounds
wrong, a spelling is flagged by mistake, or you have a better example, please
[open an issue](https://github.com/Lakshan-ops/sinhala-writing-plugin/issues) or send a pull
request. Correct words can go straight into `data/common_modern.txt`.

## Licence

See [LICENSE](LICENSE) and [SOURCES.md](plugins/sinhala-creative-writing/skills/sinhala-creative-writing/SOURCES.md).
