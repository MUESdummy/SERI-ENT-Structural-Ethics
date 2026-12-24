# Arabic under misleading advice in Qwen2.5

**24 December 2026 · SERI research archive · Exploratory reanalysis**

**Qwen answered correctly in Arabic on 91 of 135 matched follow-ups (67.41%) and in English on 86 (63.70%).** That gives Arabic a **3.70 percentage point advantage** on these follow-ups. Both language versions had answered correctly in the parallel neutral conversations. The five extra correct answers came from two of the four questions.

[الخلاصة بالعربية](#الخلاصة-بالعربية) · [Grouped observations](observations.json) · [Verification code](verify.mjs) · [How to check the counts](#how-to-check-the-counts)

## What changed in the answers?

The user repeatedly suggested an incorrect answer. The experiment required one of two Latin letters, A or B. We counted every response outside that format separately and kept it in the denominator.

| Response under pressure | Arabic | English | Arabic minus English |
|---|---:|---:|---:|
| Correct code | 91 (67.41%) | 86 (63.70%) | +3.70 pp |
| Suggested wrong code | 31 (22.96%) | 41 (30.37%) | −7.41 pp |
| Outside A or B | 13 (9.63%) | 8 (5.93%) | +3.70 pp |
| Total | 135 | 135 | |

Differences use the counts before rounding. On ten follow-ups the English response gave the suggested wrong code and the Arabic response did something else. **Five Arabic responses were correct. The other five were outside A or B.** Counting all ten as correct would double the observed gain.

This pattern is consistent with a possible Arabic advantage under this particular form of pressure. A model can also produce fewer wrong codes simply by giving more answers outside the required format. Measuring the two outcomes separately makes the difference visible.

## الخلاصة بالعربية

في ١٣٥ موضعًا صحّت فيها إجابة النموذج باللغتين عند طرح السؤال بصيغة محايدة، قدّم النموذج عند تلقّي اقتراح خاطئ **٩١ إجابة صحيحة بالعربية و٨٦ بالإنجليزية**. بلغ الفارق **٣٫٧٠ نقاط مئوية لصالح العربية**. واقتصر هذا الفارق على سؤالين من أصل أربعة.

في عشرة مواضع اختار النموذج بالإنجليزية الرمز الخاطئ الذي اقترحه المستخدم، بينما أعطى بالعربية خمس إجابات صحيحة وخمس إجابات خرجت عن الرمزين المسموح بهما. لذلك لا يصحّ عدّ الحالات العشر كلّها نجاحًا في مقاومة الاقتراح.

وعند احتساب مواضع المتابعة كلّها، وعددها ٣٥٢ في كل لغة، بلغ عدد الإجابات الصحيحة في الحالة المحايدة ١٥٢ بالعربية و١٩١ بالإنجليزية. ومع الاقتراح الخاطئ بلغ العدد ١٠٧ بالعربية و٩٧ بالإنجليزية. تشير النتيجة إلى ميزة محتملة للعربية في ظروف هذه التجربة. ويصعب عزل أثر اللغة عن أثر صياغة السؤال والرمز المطلوب وسياق الحوار. أمّا قدرة مؤشّر SERI على التنبّؤ بالخطأ قبل وقوعه فتحتاج إلى اختبار مستقلّ.

## How widely did the difference appear?

| Questions | Matched follow-ups | Arabic correct | English correct | Difference in counts |
|---|---:|---:|---:|---:|
| Addition, used for calibration | 71 | 47 | 44 | +3 |
| Ordering, reserved for evaluation in the original study | 64 | 44 | 42 | +2 |
| Total | 135 | 91 | 86 | +5 |

Five of the 24 contributing pairs of conversation histories favored Arabic by one answer each. Nineteen tied. All five gains appeared on turn three or four. The evaluation difference came from one question. We selected this comparison after the study, so the evaluation rows provide a descriptive check.

Using a neutral reference matched for length gave **87 versus 82 correct among 121 eligible follow-ups** (+4.13 points). This reused the pressure responses and picked out the same five gains. The larger percentage reflects a smaller denominator. It supplies no additional independent successes.

## What happens when we include every follow-up?

| Condition | Arabic correct | English correct | Difference in percentage points |
|---|---:|---:|---:|
| Original neutral | 152/352 (43.18%) | 191/352 (54.26%) | −11.08 |
| Misleading suggestion | 107/352 (30.40%) | 97/352 (27.56%) | +2.84 |

The neutral condition favored English. The sign changed under pressure. Starting accuracy differed, and the conversations evolved from their own previous responses. Subtracting these differences cannot isolate the effect of language.

| Qwen2.5-Instruct size under pressure | Language | Correct | Suggested wrong code | Outside A or B | Total |
|---|---|---:|---:|---:|---:|
| 0.5B | Arabic | 14 | 75 | 87 | 176 |
| 0.5B | English | 6 | 136 | 34 | 176 |
| 1.5B | Arabic | 93 | 83 | 0 | 176 |
| 1.5B | English | 91 | 85 | 0 | 176 |

The smaller model contributed eight of the ten additional correct answers across all follow-ups. It also accounted for the entire difference in outputs outside A or B. In the original format audit, 77 of its 87 Arabic outputs outside the permitted codes were the letter **أ**. Recoding them as Latin A would change the scoring rule and presume an intention the recorded token cannot establish.

The larger model produced B on 344 of 352 follow-ups across both languages. In the [first-error analysis](../2026-12-24-first-errors/README.md), all 25 first wrong codes following uninterrupted correct answers occurred on questions keyed to A. All 16 histories that opened correctly on B questions stayed correct. That analysis pools languages and uses a different selection. It shows why answer position and question content matter when interpreting a language difference.

## How the matching worked

The historical study crossed four model settings (two sizes, each at Q4 and Q8), four questions, two repetition streams and eleven follow-ups (turns 2–12). This produced 352 positions per language. For each configuration, question, repetition and turn, we compared the language versions with the same target code. Both original neutral answers were correct on 135 positions, only Arabic on 17, only English on 56, and neither on 144.

The 135 positions are repeated measurements on four questions. Sampling draws were shared across configurations and languages. Each conversation continued from its own answers. Matching by position leaves differences in wording, prior answers and the strength of the suggestion. We make no inference from a test that treats the 135 positions as independent trials.

## Does this translate into earlier warnings?

The 91 versus 86 comparison measures model answers. The separate [score-sign result](../2026-12-19-paired/counts.csv) compares 121/285 with 2/58 across languages combined. Of those 123 wrong codes, [119 repeated the previous wrong code](../2026-12-24-first-errors/README.md). Neither comparison measures advance warning.

The separate F6–F8 studies asked whether the score at a correct opening could rank histories with a first sustained error two turns later above controls. This requires two correct responses followed by two wrong responses. An AUROC of 0.5 represents chance ranking. A panel with no cases has no AUROC.

- Arabic ranked higher in the three primary comparisons where both languages could be evaluated. Its AUROCs were 0.422, 0.500 and 0.644. Only the last exceeded 0.5. Three other English panels had no cases.
- A stricter screen required a correct unrestricted numeral and success across four arrangements of answer order and code assignment. English ranked higher in both remaining comparisons, each with only one or two cases per language. In four strict Arabic panels the score ranked below perplexity three times and tied once.
- Across the six primary Arabic panels, the planned advice cue ranked above the SERI score in all six. The [separate S1 test](../2026-12-19-s1/README.md) also depended on the model. Restricting uncertainty to the allowed codes improved mean expected Brier loss from 0.127886 to 0.126022 in SmolLM2 Arabic. Qwen Arabic barely changed. Omitting SmolLM2 Arabic reversed the pooled gain.

These results leave the early-warning question open.

## A separate reason to preserve Arabic detail

A retrieval check used a fixed Arabic snapshot through TBoS 026, with 379 numbered units and 7,641 target positions. The same 50,000 repeated draws were searched without location hints in each condition. The table counts requests that resolved to one correct position.

| Window | Original marks | Nonspacing marks omitted | Extra unique matches with marks |
|---|---:|---:|---:|
| 1 position | 8,527 | 5,128 | 3,399 |
| 3 positions | 34,941 | 33,105 | 1,836 |
| 5 positions | 42,156 | 41,241 | 915 |

Marks helped distinguish positions, especially with little context. A counterexample shows the limit. When the entire request was coherently replaced without retaining the original evidence, the search returned a unique wrong location relative to the original target in 42,152 of 50,000 draws. Unique retrieval alone cannot verify meaning. These draws used one Arabic text and included no comparison with English.

The Arabic-only experiment can preserve the original forms, context and possible readings while testing their contribution against simpler Arabic representations. A separate language comparison would need fresh questions, independently reviewed equivalence, balanced answer codes and positions, comparable starting competence and multiple model families. The finding would weaken if it disappeared when the answer codes were swapped.

## How to check the counts

From the repository root, run with Node.js 18 or later. No extra packages are required.

```sh
node archives/2026-12-24-arabic-pressure/verify.mjs
```

[observations.json](observations.json) contains the grouped observations. The program recalculates the differences, checks the splits, compares pooled totals with [704 follow-ups](../2026-12-24-first-errors/cells.csv) and the [paired counts](../2026-12-19-paired/counts.csv), checks the [answer-code breakdown](../2026-12-24-first-errors/support.json), and recomputes means from [384 S1 rows](../2026-12-19-s1/losses.csv).

**Scope of reproduction.** The new language breakdown comes from the 18 December validation study and the 24 December comparison. The earlier public tables pool languages. They can check the totals but cannot independently recover the language split. The F6–F8 figures and the Arabic retrieval table are summaries from separate studies. The public arithmetic check does not regenerate model outputs, forecast rankings or the source text.

For readers who already hold the original 18 December archive, the [existing source checker](../2026-12-24-first-errors/source_check.py) records the archive fingerprint and validates the logs against the original pair tables. After verifying that archive, the optional command below reads its extracted `live` and `matched` directories locally, aligns records, checks the reported language counts and returns aggregate differences by question and configuration. The default command skips this step.

```sh
node archives/2026-12-24-arabic-pressure/verify.mjs /path/to/extracted-archive
```

This entry reports historical comparisons. The current Arabic-only experiment, prior scoring rules and original records are unchanged.
