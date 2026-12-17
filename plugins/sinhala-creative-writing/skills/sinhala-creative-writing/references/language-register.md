# සිංහල භාෂාව — Language and register guide

Facts here are drawn partly from the Sinhala Wikipedia article "සිංහල භාෂාව"
(https://si.wikipedia.org/wiki/සිංහල_බස, CC BY-SA), plus standard school grammar.

## Contents
1. The alphabet
2. Diglossia: written vs. spoken
3. Verb tables
4. Nouns: cases, gender, number
5. Word building: compounds, sandhi, prefixes
6. Vocabulary layers
7. Choosing a register for a piece

## 1. The alphabet (හෝඩිය)

- **ශුද්ධ සිංහල** (pure Sinhala): 30 letters. Use these when writing in a "pure" or
  හෙළ style.
- **මිශ්‍ර සිංහල** (mixed): 54 letters, adding the Pali/Sanskrit letters (ඛ ඝ ඡ ඨ ඪ ථ ධ ඵ භ ශ ෂ …).
- **Modern alphabet** (National Institute of Education, 1989): 60 letters, with 18 vowels, 2
  "mixed" vowels (අං, අඃ) and 40 consonants.
- The script is an abugida: consonants carry an inherent "a", and vowel signs (පිලි) change it.
  The hal sign (්) removes it.
- Sinhala-only nasal-stop letters: ඟ ඬ ඳ ඹ (sanyaka). These are real letters, not typos:
  කඳ (trunk), හඬ (voice), අඹ (mango), ගඟ (river).

## 2. Diglossia: written (ලිඛිත) vs. spoken (කථන)

Sinhala has two grammars. Every piece of writing must make a deliberate choice.

| කථන (spoken) | ලිඛිත (written) |
|---|---|
| මං ගෙදර යනවා. | මම ගෙදර යමි. |
| අපි පන්සල් යනවා. | අපි පන්සල් යමු. |
| එයා ඊයෙ හිටියා. | ඔහු ඊයේ සිටියේය. |
| මට බඩගිනියි. | මට කුසගිනි වෙයි. / මා කුසගින්නෙන් පෙළෙමි. |
| ඒක හොඳයි. | එය යහපත් ය. |

Spoken pronouns are මං/මම, උඹ, ඔයා, එයා, අපි, ඔයාලා, එයාලා.
Written pronouns are මම, නුඹ/ඔබ, ඔහු (he), ඇය (she), එය (it), අපි / අප, ඔබලා, ඔවුහු/ඔවුන්.

## 3. Verb tables (යනවා "go", written register)

| | Present | Past | Future |
|---|---|---|---|
| මම | යමි | ගියෙමි | යන්නෙමි |
| අපි | යමු | ගියෙමු | යන්නෙමු |
| ඔබ | යහි / යන්නෙහි | ගියෙහි | |
| ඔහු | යයි | ගියේය | යනු ඇත |
| ඇය | යයි | ගියාය | යනු ඇත |
| ඔවුහු | යති | ගියහ | යනු ඇත |

The same pattern works for other verbs: කරමි / කළෙමි / කළේය / කළාය / කළහ;
ලියමි / ලීවෙමි / ලීවේය / ලීවාය / ලීවෝය.

## 4. Nouns

- **Nine cases (විභක්ති):** ප්‍රථමා, කර්ම, කර්තෘ, කරණ, සම්ප්‍රදාන, අවධි, සම්බන්ධ, ආධාර, ආලපන.
  The කර්තෘ case is described as distinctive to Sinhala.
- **Gender:** ස්ත්‍රී (feminine), පුරුෂ (masculine), නපුංසක (neuter). In practice it follows
  animacy: animate nouns are masculine or feminine, inanimate nouns are neuter.
- **Number:** ඒකවචන (singular) / බහුවචන (plural): ගස → ගස්, පොත → පොත්, මිනිසා → මිනිස්සු / මිනිසුන්.
- Definite vs. indefinite: පොත (the book), පොතක් (a book). මිනිසා (the man), මිනිසෙක් (a man).

## 5. Word building

- **සමාස (compounds):** පොත් ද පත් ද → පොත්පත්; සුදු පාට මල් → සුදුමල්.
- **සන්ධි (joining):** වම් + අතින් = වමතින්; ගුරු + උතුමා = ගුරුතුමා.
- **උපසර්ග (prefixes):** ප + බල = පබල; උප + ගුරු = උපගුරු.

Poets use sandhi and compounds to fit meter and to sound elevated.

## 6. Vocabulary layers

- **තත්සම:** Pali/Sanskrit words used unchanged (සූර්යයා, චන්ද්‍රයා, ප්‍රේමය). These are elevated,
  formal and poetic.
- **තද්භව:** words that came from Pali/Sanskrit and changed shape (හිරු ← සූර්ය; හඳ ← චන්ද්‍ර).
  These are warm and literary.
- **දේශ්‍ය:** native words. They feel everyday and earthy.
- **Loanwords:** Tamil, Portuguese (කමිසය, මේසය, ජනේලය), Dutch (කන්තෝරුව, බෝංචි) and English
  (බස් එක, ෆෝන් එක). They suit dialogue and modern realism.

The bundled `data/pali_sinhala_glossary.tsv` is a Pali→Sinhala dictionary. Use
`scripts/lexicon.py elevate <සිංහල වචනය>` to find Pali/tatsama words whose meaning contains
a given Sinhala word. For example, elevate සූර්යයා returns අංසුමාලි, අක්ක … These are good raw
material for elevated poetry, but check that the word is actually used in Sinhala before
using it. Some are pure Pali.

The language was given new life in the early 20th century by කුමාරතුංග මුනිදාස and the
හෙළ හවුල (the movement for a "pure Sinhala" style, preferring native words over Sanskrit ones).
If the user asks for a හෙළ style, prefer දේශ්‍ය and තද්භව words and the 30-letter alphabet.

## 7. Choosing a register

| Piece | Narration | Dialogue |
|---|---|---|
| Literary novel / short story | ලිඛිත | කථන |
| First-person contemporary, intimate | කථන (consistently) | කථන |
| Children's book (ages 4–8) | simple ලිඛිත or gentle කථන, short sentences | කථන |
| Essay / foreword (පෙරවදන) | ලිඛිත | n/a |
| Classical-style poem | ලිඛිත, elevated vocabulary | n/a |
| Song lyric (ගීතය) | ලිඛිත-leaning, singable | n/a |
| Modern free verse (නිසඳැස) | either; register is a poetic choice | n/a |

Ask the user which register they want when it isn't obvious, and state the choice you made.
