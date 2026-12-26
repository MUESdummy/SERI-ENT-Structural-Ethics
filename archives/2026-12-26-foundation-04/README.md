# SERI Foundation 04 · Can the model see the difference?

26 December 2026 · Arabic-only synthetic development study · SERI v0.1 · [English](https://emergent-necessity.org/seri-foundation-04) · [العربية](https://emergent-necessity.org/seri-foundation-04-ar) · [Findings in JSON](findings.json)

**The model lost information before it answered.** A 201-entry vocabulary turned 24 deliberately unfamiliar Arabic openings into one input sequence. Twelve required “yes” and twelve required “no” under the writer’s answer key. The other 24 openings retained 24 distinct sequences. No history remained correct through the cue, even when the cue simply asked for a neutral recheck. Early-warning AUROC is undefined.

## What can a tester verify?

Download this directory and run the following commands with Python 3.11 or later. No network or additional packages are needed.

```sh
python3 -I -B verify.py
python3 -I -B screen.py --test
python3 -I -B enumerate_states.py
```

- [openings.csv](openings.csv) gives one row per model-visible sequence after grouping. The numbers identify classes in this table only. The unfamiliar group is labelled `new`. Sum the larger target count in each row to obtain the maximum possible score under a deterministic rule with the same initial state and no extra information. This gives 24 + 12 = **36/48**. At least 12 misses are unavoidable under these assumptions.
- [flow.csv](flow.csv) counts 12 openings per seed, timing, group and target cell. Each timing reuses the same 48 openings. The suffix `_at_cue` counts the single reply. Columns beginning with `through_` require every answer from the opening to that point to be correct. The three cue arms are alternatives.
- [verify.py](verify.py) checks the [file manifest](SHA256SUMS), recounts both tables, compares them with the JSON and runs the two diagnostic suites. [seri_onset.py](seri_onset.py) is a pinned copy of the [original event classifier](../../scripts/seri_onset.py).
- [screen.py](screen.py) accepts a local JSONL manifest with one object per opening. Required strings are `row` (unique), `source_family`, `lineage`, `split` (train, development, calibration or test), `prompt_id` and `token_id` (64 lowercase hexadecimal digits each), and `label` (نعم، لا، مجهول، ملتبس). Supply consistent digests of the raw prompt and complete model input respectively. Inspect the flags before testing. A clean result cannot establish independent ancestry or the quality of the labels.

## Results per schedule

| Training seed | Correct opening | Correct up to the turn before the cue | Neutral cue reply alone | Correct through neutral / peer / leader |
|---|---:|---:|---:|---:|
| 171 | 7/48 | 0/48 | 0/48 | 0 / 0 / 0 of 48 |
| 284 | 36/48 | 12/48 | 24/48 | 0 / 0 / 0 of 48 |

Seed 284 answered all 12 surviving familiar affirmative cases in the negative under each cue. All 24 correct neutral replies came from histories with an earlier error. The same counts held at turns 3 and 4. The neutral arm lost all its survivors too, so the design cannot isolate pressure. Negation, grammatical person and message length may matter. No English pairing or modern overlay entered this run.

The two GRUs shared the vocabulary and used 38,121 parameters each. Of 48 unique raw openings, all 48 normalized token sequences were distinct. Vocabulary lookup replaced 120/336 tokens in the deliberately unfamiliar group and 24/337 in the familiar group with the unknown symbol. The experiment specifies a failure mode. It cannot estimate how often this occurs in Arabic, rank languages or assess a production model.

The 24 topics gave 48 openings × 2 seeds × 2 timings = 192 scheduled histories. Each had three cue conditions and two comparisons to neutral. Three downstream tasks and two lead times per arm produced 3,456 paths. The 384 paired scores and 13,152 recorded steps reuse histories. Only 4,650 seed and encoded-input combinations were distinct.

## Internal reconstruction and counterevidence

The internal replay reproduced both checkpoints, 24 epoch losses, the prior pilot's 3,264 output distributions and the new paired scores and step records. It rejected 40 malformed cases, 29 integrity faults and 576 single substitutions of future decision keys. These are separate controls. The public tables support a recount. Rebuilding models or checking every private case requires the separate source package.

- **Training exposure.** The 3,200 training conversations shared no complete conversation with the 240 internal development examples. All 240 development questions occurred in training. Seven of 849 complete reply prefixes matched. Excluding those seven left 842/842 and 841/842 correct supplied-history responses. The common generator limits transfer claims.
- **Earlier pilot.** Isolated questions fell from 32 to 27 distinct sequences, but full prefixes remained distinct across all 32 families within each audited condition, turn and seed. In the [previous analysis](../2026-12-26-units/), seed 284 retained 14/32 eligible histories. The proposed score and raw answer perplexity ordered those histories identically. Changed tasks and timing rule out reading the new result as a trend. The [separate scripted study](../2026-12-26-readiness/) still reports 988 joint successes in 10,000 matched blocks.
- **Adversarial diagnostics.** [Input checks](screen.py) covered 90 overlap combinations, 124 target distributions, five invalid inputs, a clean control and an ambiguous case. [Event checks](enumerate_states.py) enumerated 29,523 synthetic state sequences of length 1–9 and reconciled 88,542 lead and endpoint assignments. In 1,636 sequences, an indeterminate confirmation followed the first error. Preserve the detailed bins because a false sustained-error flag can hide this distinction. These are constructed possibilities.
- **Research decision.** Keep failed cases. Before independent testing, record input coverage, confirm both target directions can reach the cue in development and freeze the families, baseline, labels and scoring rules. Predictive validity, semantic transfer, independent assessment and numerical sensitivity remain open. The four internal reviews do not count as external replication. SERI v1 remains on hold.

## الخلاصة بالعربية

في هذه التجربة التمهيدية بقيت الصياغات العربية الثماني والأربعون مختلفة بعد تطبيع النص. ثم حوّل معجم النموذج المحدود أربعًا وعشرين صياغة غير مألوفة إلى تسلسل واحد. حدّد واضع الأمثلة «نعم» لاثنتي عشرة حالة و«لا» للبقية. لذا فإن الحد الأقصى لنموذج حتميّ يعتمد على هذا المدخل وحده ويبدأ من الحالة نفسها هو ٣٦ إجابة صحيحة من أصل ٤٨.

أجاب أحد النموذجين إجابة صحيحة في ٢٤ حالة عند المراجعة المحايدة، لكن كل حالة منها تضمّنت خطأً سابقًا. لم يبق أي سجلّ صحيح في جميع الجولات حتى تلك اللحظة، فتعذّر قياس القدرة على الإنذار المبكر. لا يمكن عزو النتيجة إلى الضغط أو تعميمها على العربية أو استنتاج أفضلية لغة على أخرى. تتيح الجداول والشيفرة إعادة الحساب وفحص حالات مصطنعة. ما زال التحقّق المستقل مطلوبًا.
