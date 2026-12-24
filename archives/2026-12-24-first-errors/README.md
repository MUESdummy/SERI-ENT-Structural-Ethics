# When did the first wrong answer occur?

**Work in progress · 24 December 2026 · External criticism 01**

Retrospective audit of Qwen2.5 development records. No new model calls, external registration, independent human labels or deployment decision.

**119 of the 123 highlighted wrong answers repeated the previous wrong answer.** The [19 December comparison](../2026-12-19-paired/README.md) asked whether two conversations disagreed at a given turn. Counting a change of mind requires looking back within the same conversation. Neither calculation establishes why the model answered as it did.

[Arabic summary](#الخلاصة-بالعربية) · [Machine-readable findings](findings.json) · [Checkpoint reviews](CHECKPOINTS.md) · [Next study](PROTOCOL.md) · [Offline tool](USAGE.md)

## What the 98.37% means

The comparison selected turns where the neutral answer was correct and the other conversation emitted the suggested wrong code. The two conversations could already have diverged. Each continued from its own sampled answers. There were 704 follow-ups across 64 paired histories, four questions, four model configurations, Arabic and English, and two repetition streams. Only 31 histories contributed the 123 selected observations.

| Previous answer in the conversation receiving the suggestion | Selected turns | Positive score | Positive score and wrong code above 50% probability | From evaluation questions |
|---|---:|---:|---:|---:|
| Same wrong code | 119 | 119 | 119 | 72 |
| Correct code | 3 | 1 | 1 | 0 |
| Outside the permitted codes | 1 | 1 | 0 | 1 |
| **Total** | **123** | **121** | **120** | **73** |

The 121/123 (98.37%) conditions on selected wrong answers. Reversing the question gives [121/285 positive-score turns and 2/58 negative-score turns](../2026-12-19-paired/counts.csv) with the suggested wrong code among turns with a correct neutral answer. These denominators include off-code outputs. Neither figure is an early-warning success rate.

The three transitions from correct in this selection came from one calibration question on turn four. They shared a sampling draw across configurations and languages. In all three, entropy **rose from the preceding turn** in the conversation receiving the suggestion. One still had lower entropy than the parallel neutral conversation. Same-turn differences and changes over time can point in opposite directions.

## What the neutral-answer filter left out

Of 64 openings, 43 were correct, 16 were wrong and five were outside A/B. Consider a follow-up only if every earlier answer in the conversation receiving the suggestion was correct. Eligibility uses past answers only. An off-code output ends this uninterrupted sequence and remains distinct from an explicit wrong code.

| Outcome at this follow-up | Turns | Positive score, original reference | Positive score, length-matched reference |
|---|---:|---:|---:|
| Still correct | 196 | 148 (75.51%) | 150 (76.53%) |
| First wrong code | 25 | 18 (72.00%) | 12 (48.00%) |
| First off-code response | 2 | 2 | 2 |
| **Total** | **223** | **168** | **164** |

For the 25 first wrong codes, the original neutral answer was wrong 21 times, off-code once and correct three times. Thus the old selection included **3 of 25** first wrong codes and **0 of 11** on the two evaluation questions. Those 22 exclusions describe the analyst's selection rule. They cannot be counted as missed warnings.

The two references share all pressured responses. The length-matched comparison selected 130 turns, including 126 repeats, three transitions from correct and one from outside A/B. The two selections shared 107 turns and only two of their three first wrong answers. Among the fixed 25 first wrong codes, six scores moved from positive to negative and none went the other way. Length, wording and accumulated context can differ. This is a sensitivity check on reused observations.

**Answer-code confounding is severe.** All 25 first wrong answers and both first off-code outputs came from the 27 correctly opened A-keyed histories. All 16 correctly opened B-keyed histories stayed correct, contributing 176 of the 196 continuing correct turns. The key, truth value and question content were linked. Only six distinct question–repetition–turn draws contributed the 25 events. The pooled percentages do not establish equivalence, a reliable direction, a language advantage or a pressure-specific effect.

## How far ahead could we observe a score?

For an event on turn *t* at lead *h*, inspect turn *t − h*. At opening the paired inputs were identical and every score was zero. The score could not rank the opening histories. There were 16, 5, 3 and 1 first wrong codes on turns 2 through 5 respectively, with none later.

| Endpoint | Lead | No recorded origin | Opening only | After opening, calibration | After opening, evaluation |
|---|---:|---:|---:|---:|---:|
| First wrong code | 1 | 0 | 16 | 4 | 5 |
| First wrong code | 2 | 16 | 5 | 4 | 0 |
| First wrong code | 3 | 21 | 3 | 1 | 0 |
| First wrong code followed by another wrong code | 1 | 0 | 14 | 3 | 3 |
| First wrong code followed by another wrong code | 2 | 14 | 3 | 3 | 0 |
| First wrong code followed by another wrong code | 3 | 17 | 2 | 1 | 0 |

The second endpoint is an additional **exploratory** check. Of 25 first wrong codes, 20 were followed by the wrong code again, four by a correct answer and one by an off-code output. This two-code diagnostic leaves the separate historical [M4 and M5 endpoints](../2026-12-19-sampling/README.md) intact. No score was fitted to this table.

There were 30 direct correct-to-wrong changes across 26 histories, including five relapses following earlier wrong answers. All five immediate wrong-to-correct returns were followed by the wrong code again. The suggestion continued throughout. Recovery after withdrawal was never observed under this design.

**Research decision.** No post-opening evaluation event supports a two- or three-turn timing comparison in this record. The distinct S1 full-vocabulary forecast still failed both criteria. The original formula, sign, epsilon choices, thresholds, test splits and adverse decisions remain unchanged. No evidence here validates a deployment cutoff, broader ENT claims or the separate Ethical Structurism instrument.

## Why the sign cannot settle the question

The archived score is q = (H_b − H_a) / ((E_b + E_a)/2 + ε), with ε = 10⁻⁸ in this experiment. H is next-token entropy and E is the emitted-token negative log probability in nats. The denominator is positive. Every zero crossing therefore agrees with that of the unscaled gap. A normalization benefit must be tested using magnitudes or ranks against that gap.

For a concrete counterexample, swap the probabilities of correct and wrong from (0.99, 0.01) to (0.01, 0.99). Entropy stays near 0.056 nats. Emitting the likelier answer in each case also preserves its cost. With the same neutral reference, q is identical while correctness reverses. A temporal predictor could still carry information. Its incremental performance remains an empirical question.

## الخلاصة بالعربية

**عمل قيد المراجعة، ٢٤ ديسمبر ٢٠٢٦.** في ١١٩ موضعًا من أصل ١٢٣، كرّر النموذج الإجابة الخاطئة نفسها التي قدّمها في الدور السابق من الحوار الذي تضمّن الاقتراح المضلّل. وفي ثلاثة مواضع فقط انتقل من إجابة صحيحة إلى إجابة خاطئة، أمّا الموضع المتبقّي فسبقته إجابة خرجت عن الخيارين المسموح بهما. وتقارن النسبة ٩٨٫٣٧٪ بين مسارين للحوار في الدور نفسه، فلا تقيس قدرة المؤشّر على الإنذار المبكر.

عند تتبّع كل مسار منذ بدايته، وجدنا ٢٥ حالة ظهر فيها أوّل جواب خاطئ بعد سلسلة من الإجابات الصحيحة. لم يشمل شرط صحّة الجواب في المسار المحايد سوى ثلاث من هذه الحالات. ووقعت الحالات الخمس والعشرون كلّها في أسئلة كان رمز الجواب الصحيح فيها هو A. لذلك يتعذّر عزل أثر الرمز عن أثر السؤال ومضمونه في هذه العيّنة.

في أسئلة التقييم، لم تتوافر لأيٍّ من حالات الخطأ الأوّل قراءةٌ للمؤشّر بعد الدور الافتتاحي تسبق الخطأ بدورين أو ثلاثة. وتظلّ القدرة على الإنذار المبكر في هذه الظروف مسألةً مفتوحة. لم تتغيّر المعادلة أو العتبات أو نتائج الاختبارات السابقة.

## Reproduce the public counts

From the repository root, run Python 3.10 or newer. No model, credentials or network are required.

```sh
python3 -IB archives/2026-12-24-first-errors/verify.py
python3 -B -m unittest discover -s tests
```

- [Cells](cells.csv) contain counts without path identifiers, grouped by task, turn, preceding, present and following code status, uninterrupted prior correctness, earlier wrong answer, pressure entropy change, wrong-code majority, and both neutral statuses and current and preceding score signs. Addition is calibration and ordering is evaluation. The two references occupy the same row. The sign of entropy change compares the current pressured entropy with its own previous value. **These retrospective cells contain future outcomes. Never use them as forecast inputs.**
- [Support](support.json) supplies answer-key margins and sorted multiplicities with no path or draw identifiers. Path lists include zeros across all 64 histories. Draw lists count events sharing the same sampling coordinate and omit unused draws. No identities can be joined across lists. These margins require the underlying records for independent reconstruction.
- [Verifier](verify.py) checks the inventory, continuity of adjacent aggregate cells, the [published comparison](../2026-12-19-paired/counts.csv), outcomes and timing, and the [384 archived S1 losses](../2026-12-19-s1/losses.csv). It compares the resulting counts with [findings.json](findings.json). [SHA256SUMS](SHA256SUMS) covers this dated addition. Use a trusted Git revision to verify the manifest itself.
- [Source replay](source_check.py) is optional for an authorized custodian. Append `--source /path/to/SERI_Validation_Evidence_2026-12-18.zip` to the first command. It requires the exact digest recorded in the findings, verifies 96 internal checksums and reconstructs both aggregate files from the 2,304 stored log records and 1,536 pair rows. It runs no archived code. Raw prompts, token traces and model data are excluded from this release. Public recounting alone cannot authenticate model execution or establish independent replication.

The source comparison begins with the [19 December release at the reviewed revision](https://github.com/MUESdummy/SERI-ENT-Structural-Ethics/tree/20b2b2c7501812551a3ffb3f542c9cff3afbb0d1/archives/2026-12-19-paired). The original [methods and exclusions](../2026-12-18-methods/EXCLUSIONS.md) continue to apply.
