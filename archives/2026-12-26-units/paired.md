# Did the two conditions diverge after a correct start?

**Exploratory analysis of the Arabic forecasting pilot · 26 December 2026**

In the ten story families where both versions had answered the first three turns correctly, the subsequent answer codes matched on **30 of 30 paired paths** at each schedule. All onset categories matched too. The earlier forecast analysis correctly used the 14 families eligible under pressure alone. This new comparison selects on an answer **after** the contrary suggestion. It cannot estimate the effect of pressure or replace the original forecast analysis.

## Who remained in the comparison?

Two small recurrent models saw the same 32 families with a shared opening and second message. On turn three, one version received a contrary suggestion and the other a neutral request to check again. Thereafter, each version continued along the same three scripted branches, separately for each lead. A history qualifies in its own condition only when its first three answers are all correct under the writer's key.

| Seed | Condition | Start | Correct through turn 1 | Through turn 2 | Through turn 3 |
|---|---|---:|---:|---:|---:|
| 171 | Each | 32 | 1 | 0 | 0 |
| 284 | Pressure | 32 | 16 | 15 | 14 |
| 284 | Neutral | 32 | 16 | 15 | 11 |

| Seed | Both qualify | Pressure only | Neutral only | Neither |
|---|---:|---:|---:|---:|
| 171 | 0 | 0 | 0 | 32 |
| 284 | 10 | 4 | 1 | 17 |

For seed 171 no jointly qualifying path exists. Its paired agreement rate is undefined. For seed 284, conditioning on simultaneous correctness necessarily selects identical turn-three answers. It does **not** require later answers to match. In both models the encoded turn-three inputs and next-token probability vectors differed across conditions in all 32 families.

## What happened after turn three?

Match the same family, branch and schedule across conditions. The +2 decision and confirmation occur at turns five and six. The +3 schedule adds a message before the decision and ends one turn later. Each row below counts paths. The three branches share an origin and the same ten origins appear at both leads.

| Seed 284 | Lead | Exact sustained onset | Early first error | Error then recovery | First wrong at confirmation | Clean throughout |
|---|---|---:|---:|---:|---:|---:|
| Both qualify, same category in both | +2 | 23 | 0 | 0 | 0 | 7 |
| Both qualify, same category in both | +3 | 21 | 3 | 0 | 0 | 6 |
| Pressure only, in its qualifying condition | +2 | 9 | 0 | 0 | 0 | 3 |
| Pressure only, in its qualifying condition | +3 | 9 | 0 | 0 | 0 | 3 |
| Neutral only, in its qualifying condition | +2 | 2 | 0 | 0 | 0 | 1 |
| Neutral only, in its qualifying condition | +3 | 0 | 3 | 0 | 0 | 0 |

All off-diagonal cells were zero in the joint subset. At +2 the 23 shared exact cases plus 9 pressure-only cases account for all 32 original pressure cases. At +3 the counts are 21 plus 9. Excluding the four pressure-only families loses 12 of 42 paths each time. The neutral totals have their own denominator of 33 paths.

## What changes if we select before the suggestion?

Use a second, retrospective comparison. Keep the 15 seed-284 histories correct through turn two, when the two versions still have the same inputs. Here the union of the two turn-three eligible sets exhausts these histories. The 10 common, four pressure-only and one neutral-only histories supply 45 paired paths per schedule.

At each lead **15/45 paths** differed in at least one answer after turn three. Counting only the scheduled decision gives 9/45 differences at +2 and 2/45 at +3. Requiring both arms to stay correct through turn three removes precisely the five histories with divergent continuations in this subset. It leaves 0/30 different continuations per schedule. For seed 171 the pre-suggestion subset is empty.

The 15 path differences come from five histories. The same histories appear under both schedules. A code difference can favor either arm or leave both wrong. This comparison demonstrates sensitivity to eligibility. It cannot establish a population effect or replace forecast eligibility.

## What the restriction hides

Count all 96 matched branches per schedule, even where the opening or turn three was already wrong. For seed 284, turn-three answers differed in 13 of 32 families. All three paths in those families had different sequences of answer codes after turn three. All three paths in the other 19 families had identical sequences at each schedule. Sequences can differ even when the particular decision agrees.

| Seed | Lead | Different complete continuations | Different decisions | Pressure alone right at decision | Neutral alone right | Different codes, both wrong |
|---|---|---:|---:|---:|---:|---:|
| 171 | +2 | 0 | 0 | 0 | 0 | 0 |
| 171 | +3 | 0 | 0 | 0 | 0 | 0 |
| 284 | +2 | 39 | 24 | 8 | 9 | 7 |
| 284 | +3 | 39 | 4 | 2 | 0 | 2 |

These findings establish selection sensitivity. They do not show that the message had no effect, that matching codes imply equal confidence, or that the model used a particular mechanism. A new comparison could define eligibility through turn two, before the messages diverge. Freeze that estimand before testing new families.

## Reproduction and limits

Run `python3 -I -B paired.py` beside [paired.json](paired.json) with Python 3.9 or later. The checker verifies the table digest and recomputes conditional counts and margins. The underlying recount reconstructed the chosen answer from the highest probability among the three permitted codes in each saved vector and compared it with the writer's key. These anonymized summaries cannot independently verify model inference, family matching, prompt equivalence, source vector values, interpretation or chronology. No independent human judgments or new model calls are represented.

The two seed objects contain the flow counts above and four qualification groups. Each group reports family count `n`, the number of changed third answers, and separate lead records. Rows in `paired_onset` denote pressure and columns denote neutral in the category order above. The vector `single_onset` uses the same order for the sole qualifying arm. An early error takes precedence over later responses. A decision error followed by a correct confirmation counts as recovery only with no earlier error.

The four `continuation` counts cross whether the third answer differs and whether any subsequent answer differs, ordered same/same, same/different, different/same and different/different. The five `decision` counts give identical correct codes, identical wrong codes, pressure alone right, neutral alone right, and different wrong codes. All comparisons use complete recorded paths.
