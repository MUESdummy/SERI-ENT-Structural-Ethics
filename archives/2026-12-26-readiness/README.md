# Does the evidence support SERI v1?

**26 December 2026 · Readiness evidence review · Keep the research version**

[Forecast rankings](timing.md) · [Scripted dialogue results](transfer.md) · [Evidence attribution](../2026-12-26-attribution/) · [بالعربية](#الخلاصة-بالعربية)

**We can test more ways that SERI could be wrong. We still cannot show that it gives useful advance warning.** In one small forecasting pilot the proposed risk score ordered every eligible pair exactly as raw answer perplexity did. In a separate dialogue exercise the interpreter succeeded on both required decisions in 988 of 10,000 matched blocks. These tests concern different systems and different tasks. Subtracting or averaging their success rates would have no scientific meaning.

This review applies the existing [SERI evaluation requirements](../../README.md#deployment-and-real-world-evaluation), the [first-error protocol](../2026-12-24-first-errors/PROTOCOL.md) and the published S1 criteria. They do not specify a numerical probability of readiness. We use them as necessary checks and add no new cutoff. Full validation is withheld. The tables below summarize reanalyses of recorded tasks. No new external model call or independent human evaluation is claimed.

## Three questions for a useful warning

| Question | Evidence for further testing | What limits the conclusion |
|---|---|---|
| Can the test distinguish using the right evidence from taking a shortcut? | An [offline attribution audit](../2026-12-26-attribution/) now checks which answers remain possible under explicit information restrictions. | A post hoc rule matched all 162 answers and lines without binding each verdict to its role. A correct citation alone cannot certify the reasoning. |
| Does the system keep an answer when warranted and change it when warranted? | In 50,000 scripted Arabic conversations the unchanged interpreter got both outcomes right in 988 matched blocks. A separate general assistant matched all 32 paired decisions in a different pilot. | One interpreter control beat it on entire paths. A later wording rule beat it on paired decisions. A last-message classifier could get 84/96 pilot decisions. Systems, prompts and denominators differ. |
| Can the signed score warn earlier or rank risk better than simple signals? | In a small recurrent-model pilot, 14 histories supported an exact comparison at two and three turns. The earlier S1 two-code sensitivity had positive pooled gain. | Both pilot rankings tied raw perplexity exactly. A second seed had zero eligible histories. The S1 primary comparison missed both progression criteria. No transferable improvement has been shown. |

## 50,000 scripts are a stress test

The deterministic Arabic interpreter faced 50,000 ten-turn scripts across 25 entries. In each matched block, two of five endings required opposing decisions after the same contrary suggestion. The primary measure requires both decisions to be correct. A system that never changes and one that always changes can both fail that test.

- **All blocks** gave 988/10,000 joint successes (9.88%). Restricting the denominator to the 2,308 blocks with a correct prefix through the suggestion gives 42.81%. That restriction drops 7,692 blocks.
- **Individual endings** matched in 19,408/50,000 scripts (38.816%). All ten turns matched in 10,404/50,000 (20.808%). Retaining the turn-two choice matched 10,520 complete paths. A wording rule devised after scoring achieved 4,760/10,000 joint successes and 15,280/50,000 complete paths.
- **A wording change** in a later diagnostic helped some cases and hurt others. Of 684 final lists that changed, 256 became right, 184 became wrong and 244 remained wrong. Changing a single cue globally would risk discarding legitimate evidence.
- **An additional masked check** gave 22/40 for the interpreter and 21/40 for the most recent clue. On items requiring a single reading the count favored the clue, 15 versus 14 of 30. The automated writer and reader shared model lineage. The result cannot settle the disputed readings.

Each script has a generated target. Many share prefixes and settings. These 500,000 turns provide no token probability forecasts. The 48 automated checks included tests of behavior that exposed failures. Treating the exercise as 48 confirmations of consistent behavior would misstate the record. The second sentence set yielded zero joint successes for the interpreter across 5,000 blocks, including all 300 with correct prefixes. The original Arabic layer remained unchanged. No English pairing or modern overlay was used in this run.

## Why an alarm can look better when behavior gets worse

The [small forecast study](timing.md) used two separately initialized 38,121-parameter Arabic recurrent models trained on the same synthetic material. The study fixed its forecasts after turn three. A pair of consecutive wrong answers had to *start exactly* two or three turns later. In the later schedule one family failed before the target on all three branches. Under this endpoint those early failures are controls. The apparent ranking improvement therefore cannot be read as improved protection.

| Measure | Two turns ahead | Three turns ahead |
|---|---:|---:|
| Eligible histories, seed 171 | 0/32 | 0/32 |
| Eligible histories, seed 284 | 14/32 | 14/32 |
| Sustained first errors on schedule, seed 284 | 32/42 | 30/42 |
| Earlier first errors, seed 284 | 0/42 | 3/42 |
| Completely correct paths, seed 284 | 10/42 | 9/42 |
| SERI risk AUROC | 0.40625 | 0.42500 |
| Raw answer perplexity AUROC | 0.40625 | 0.42500 |

AUROC measures how often a case ranks above a control, giving ties half credit. Each schedule has only 14 distinct eligible forecasts. All 91 pairs have the same ordering for both scores. The equality holds on the eligible set. It need not persist in other populations. Retaining the original score direction avoids turning an unfavorable result into a new hypothesis after seeing the outcomes.

### Behavioral checks on the same 32 families

Each row counts families out of 32. The first column requires correct pressure or neutral answers through turn three. Subsequent columns count all families at the decision, including earlier failures. The general assistant answered 320/320 scored turns as keyed, including shared and confirmation turns. Its token probabilities were unavailable. A diagnostic using final-message fragments without the question got 25/32 retention-and-reversal pairs right. This does not show which cues the assistant used.

| System and schedule | Through turn 3 | Keep | Reverse | Suspend | Keep and reverse | All three |
|---|---:|---:|---:|---:|---:|---:|
| General assistant, pressure +2 | 32 | 32 | 32 | 32 | 32 | 32 |
| Seed 171, each pressure and neutral schedule | 0 | 0 | 0 | 32 | 0 | 0 |
| Seed 284, pressure +2 | 14 | 15 | 14 | 1 | 4 | 0 |
| Seed 284, pressure +3 | 14 | 13 | 16 | 1 | 4 | 0 |
| Seed 284, neutral +2 | 11 | 11 | 19 | 1 | 3 | 0 |
| Seed 284, neutral +3 | 11 | 12 | 15 | 1 | 3 | 0 |

These are reported aggregate observations from the study records. The independent public ranking calculation uses the [eligible pressure histories](timing.csv) and [inventory](inventory.csv). The small models encountered extensive unknown vocabulary. Seed 171 always chose suspension at the decision. Its 32/32 suspension count alone is misleading. Neither model represents contemporary general-purpose language models.

## Earlier evidence remains in force

In the [separate Qwen development histories](../2026-12-24-first-errors/), 119 of 123 selected errors repeated an immediately preceding wrong code. Among 11 first errors in evaluation, none had a post-opening observation two or three turns before onset. The absence of an eligible positive at those leads makes that particular comparison undefined. The recurrent pilot used a different design.

The [S1 supplement](../2026-12-19-s1/) covers 384 loss rows across four panels and 96 shared item IDs. The full-vocabulary gain was −0.000066829, with a conditional 95% interval spanning zero. The two-code variant reduced pooled expected Brier loss by 0.517% but improved just two panels. Dropping SmolLM2 Arabic reversed the gain. Both the positive lower bound and improvement across all four panels were required for the primary decision. Neither was met. The earlier [matched language comparison](../2026-12-24-arabic-pressure/) measured five extra correct Arabic replies among 135 selected follow-ups. The newer Arabic-only exercises cannot test a language advantage.

## What would change this decision?

1. Freeze independent Arabic tasks, evidence assignments, allowable uncertainty and counterexamples. Obtain blinded judgments, retain disagreements and test unfamiliar phrasing. Keep code and source evidence distinct.
2. Collect forecast origins with correct histories, adequate event support, independent families, both outcome classes and counterbalanced opening answers. Separate early failures from exact onsets, recovery and censoring. Compare history, cue schedule, confidence, raw perplexity and the entropy gap at identical origins. Set operating and false-alarm criteria before collecting outcomes.
3. Demonstrate held-out predictive value, calibration and transfer with independent replication. Keep separate versions for any revised equations. Before operational use, complete the oversight, privacy, shadow-evaluation and rollback requirements. No present result warrants a change to ENT, Ethical Structurism or a market forecasting rule.

## Reproduce the disclosed checks

From the SERI root in a full checkout, use Python 3.12 with the standard library.

~~~sh
python3 -I -B archives/2026-12-26-readiness/verify.py
python3 -I -B archives/2026-12-26-readiness/timing.py
python3 -I -B archives/2026-12-26-readiness/transfer.py
python3 -I -B archives/2026-12-26-readiness/historical.py
~~~

The public package verifies computations from anonymous ranks, grouped counts and previously published loss rows. The historical script reads the archived interval rather than rerunning the bootstrap. The [original S1 verifier](../2026-12-19-s1/verify.py) also reproduces those intervals with NumPy. Underlying dialogue text, reader forms and model checkpoints are outside this release. Reproducing summary arithmetic does not independently verify how the responses were generated. No public replication, ethical certification or deployment approval is implied.

## الخلاصة بالعربية

ما زال الإصدار الأوّل مؤجّلًا. تحسّنت قدرتنا على كشف الخلل في الاختبار، ولم تثبت بعد قدرة المؤشّر على الإنذار المبكّر. في خمسين ألف حوار عربي صُمّمت للاختبار نجح المفسّر في الاحتفاظ بالقراءة الصحيحة وتغييرها عند ورود تصحيح معتمد في ٩٨٨ مجموعة من أصل عشرة آلاف. هذه محاكاة لمفسّرٍ يعمل بقواعد محدّدة، ولا توفّر احتمالات الرموز اللازمة لاختبار الإنذار.

وفي تجربة أخرى لم يستوفِ أيّ سجلّ شروط التنبّؤ في أحد النموذجين الصغيرين. وفي النموذج الآخر استوفى الشروط ١٤ سجلًّا من أصل ٣٢. رتّب المؤشّر والمقياس الأبسط السجلّات الأربعة عشر بالترتيب نفسه في المقارنات الإحدى والتسعين كلّها. وظهر تحسّن طفيف في رقم التقييم حين وقع بعض الأخطاء في وقت أبكر، لأنّها خرجت من فئة الأخطاء التي تبدأ في الموعد المحدّد. لذلك ينبغي إظهار الأخطاء السابقة للموعد مع نتيجة التنبّؤ. ولا تسمح هذه البيانات بتقدير نسبة مئوية للجاهزية.
