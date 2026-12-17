# නිවැරදි හා වැරදි සිංහල — Correct vs. incorrect Sinhala

Sinhala punishes small slips harder than English does. One letter (න/ණ, ල/ළ) can turn a word
into a different word, and a verb ending that doesn't match its subject makes a sentence
"wrong" to any Sinhala reader even if the meaning gets through. Read this before editing or
proofreading, and run through the checklist at the bottom on every finished draft.

## 1. Letters that change meaning (මූර්ධජ / දන්තජ pairs)

The retroflex letters ණ and ළ sound almost the same as න and ල in modern speech, so writers
mix them up. In writing they are different words.

| Word | Meaning | Word | Meaning |
|---|---|---|---|
| මල | flower | මළ | dead |
| කල | time, when (කල් ඇතිව) | කළ | did, made (කළ දේ) |
| වන | forest; being (වන සතුන්) | වණ | wound (වණය) |
| කන | eating (බත් කන) | කණ | ear (කණ ඇසේ) |
| දන | people; alms (දන් දීම) | දණ | knee (දණහිස) |
| තල | sesame; surface (තලය) | තළ | beat, strike (තළා දැමීය) |
| පල | fruit, result (පල දැරීම) | පළ | published, manifest (පළ කළේය) |
| අන් | other (අන් අය) | අණ | command (අණ දුන්නේය) |

Words people commonly misspell (the correct form is on the left):

- කළු (black), not ~~කලු~~
- ගණන (count, amount), not ~~ගනන~~
- පාසල (school), not ~~පාසළ~~
- විශේෂ (special), not ~~විශේශ~~ (ශ and ෂ are both "sh": check the dictionary)
- ශිෂ්‍යයා (student), not ~~ශිශ්‍යයා~~
- ප්‍රශ්නය (question), not ~~ප්‍රශනය~~
- කාර්යය (task) is the standard modern form. The older ~~කාර්‍ය්‍යය~~-style spellings in the
  bundled dictionary are historic, so don't copy them into new writing.

When unsure, run `python scripts/lexicon.py lookup <word>`. A word that appears often in the
dictionary data is almost certainly spelled right. A missing word is not proof of an error
(the word list comes from dictionary definitions, so it is thin on modern and colloquial words).

## 2. Verb must match subject (in written Sinhala)

Written Sinhala (ලිඛිත භාෂාව) marks person, number and, in the 3rd-person past, gender on the
verb. Spoken Sinhala (කථන භාෂාව) doesn't (යනවා / ගියා for everyone). Mismatches are the
most common "bad sentence".

| ✗ Wrong | ✓ Correct | Why |
|---|---|---|
| අපි ගෙදර යමි. | අපි ගෙදර යමු. | 1st person plural takes -මු |
| මම පොත කියවමු. | මම පොත කියවමි. | 1st person singular takes -මි |
| ඔහු පාසලට ගියාය. | ඔහු පාසලට ගියේය. | masculine past: -ඒය |
| ඇය පාසලට ගියේය. | ඇය පාසලට ගියාය. | feminine past: -ආය |
| ළමයි සෙල්ලම් කරයි. | ළමයි සෙල්ලම් කරති. | 3rd person plural takes -ති |
| ඔවුහු පැමිණියේය. | ඔවුහු පැමිණියහ. | 3rd person plural past takes -අහ |

## 3. Animate vs. inanimate "to be"

Sinhala uses different verbs for living and non-living things.

| ✗ Wrong | ✓ Correct |
|---|---|
| ගෙදර බල්ලෙක් තියෙනවා. | ගෙදර බල්ලෙක් ඉන්නවා. (spoken) / ගෙදර බල්ලෙක් සිටී. (written) |
| මේසය උඩ පොත් ඉන්නවා. | මේසය උඩ පොත් තියෙනවා. (spoken) / මේසය මත පොත් ඇත. (written) |

## 4. Register mixing

Pick one register for narration. Mixing written and spoken forms in one narrative sentence
reads as a mistake, not as style.

- ✗ මම උදේම නැගිට්ටා, ඉන්පසු පාසලට ගියෙමි. (spoken ending, then a written one)
- ✓ මම උදේම නැගිට්ටෙමි. ඉන්පසු පාසලට ගියෙමි. (all written)
- ✓ මම උදේම නැගිට්ටා. ඊට පස්සේ ඉස්කෝලේ ගියා. (all spoken, fine in a casual first-person voice)

The accepted mix is **written narration with spoken dialogue**:

> අම්මා කුස්සියේ සිට කෑගැසුවාය. "පුතේ, ඉක්මනට එන්න. බත් නිවෙනවා!"

## 5. Typing and Unicode traps

- Yansaya (්‍ය) and rakaransaya (්‍ර) need a zero-width joiner: ක + ් + ZWJ + ය = ක්‍ය.
  Without the ZWJ some fonts show ක්ය (a broken-looking hal letter). `scripts/sinhala_tools.py
  normalize` fixes this.
- Don't build vowel signs from two parts (e.g. ෙ + ා for ො); use the single code point.
  The normalize command fixes this too.
- The full stop is the ordinary "." Sinhala doesn't use the Devanagari ।.

## 6. Sentence order and particles

Sinhala is subject–object–verb, and the verb comes last. English-shaped sentences sound translated.

- ✗ මම කෑවා බත් අද. → ✓ මම අද බත් කෑවා.
- The question particle ද attaches to the word being asked about, and moving it changes the question:
  ඔබ **ද** ගියේ? (was it *you* who went?) vs. ඔබ ගියා **ද**? (did you go?).
  In written questions the verb takes the -ඒ form when ද focuses another word: ඔබ ද ගියේ?

## Proofreading checklist

1. ණ/න and ළ/ල: check every word from the table above.
2. Every written-register verb agrees with its subject (person, number, gender).
3. Animate/inanimate "be" verbs are right.
4. Narration stays in one register. Dialogue may be spoken.
5. Run `python scripts/sinhala_tools.py normalize` on the file.
6. Run `python scripts/lexicon.py check <file>` and review (don't auto-correct) the flagged words.
