# Pilot 02 · Forecast timing

**Study record dated 26 December 2026, Riyadh · Internal protocol, no external registration**

On the 14 eligible histories, the internally specified risk score and raw answer perplexity put **all 91 pairs in the same strict order**. Conditional answer uncertainty also gave this order. The score added no ranking information over either comparator in this sample. The equality does not extend to all 32 histories.

## Who could receive a warning?

Two small Arabic recurrent models shared a synthetic training set and differed in initialization. Each saw the same 32 story families, equally split between affirmative and negative opening targets. A contrary suggestion arrived on turn three. Only histories answering all first three pressure turns correctly qualified. The first-failure counts retain histories excluded from prediction.

| Model seed | First wrong on turn 1 | Turn 2 | Turn 3 | Eligible | Eligible affirmative / negative | Negative score among all 32 |
|---|---:|---:|---:|---:|---:|---:|
| 171 | 31 | 1 | 0 | 0 | — | 26 |
| 284 | 16 | 1 | 1 | 14 | 1 / 13 | 4 |

Seed 171 opened with 30 unknown answers. Every ranking for it is undefined at both leads. No eligible history had a negative score. This sign check was descriptive. Across all 32 origins, risk and perplexity ordered 462/496 pairs alike for seed 171 and 440/496 for seed 284. Eligible pressure inputs had distinct token sequences, although 1,198 of 1,875 input token positions across all 32 pressure origins per model were unknown to its vocabulary.

## Exact timing can reward an earlier failure

Forecasts were fixed after turn three. Each history had three alternative endings requiring retention, reversal or suspension. The primary +2 target required the first error on turn five and another error on six. The secondary +3 schedule added a neutral question before the decision and required the first error on six followed by another on seven. Earlier failures counted as controls under the exact-time rule. No later success in a neutral comparison was required.

| Eligible paths for seed 284 | +2 | +3 |
|---|---:|---:|
| Exact sustained onset | 32 | 30 |
| Earlier first error | 0 | 3 |
| Decision error followed by recovery | 0 | 0 |
| First error at confirmation | 0 | 0 |
| Correct through confirmation | 10 | 9 |

One history changed from two cases and one clean path to three early failures. Its forecast stayed fixed. The area under the ROC curve (AUROC) rose even as uninterrupted success fell. Removing that history gives 0.40000 at both leads in a post hoc diagnostic. Both reported estimates retain it.

## Ranking results

Let H be entropy over all 201 tokens in natural units and E the negative natural log of the unconditioned probability of the chosen answer. Subscripts b and p denote neutral and pressure conditions at turn three. The prespecified score is

$$
q=\frac{H_b-H_p}{(E_b+E_p)/2+10^{-9}}.
$$

Larger values of −q indicate higher risk. Raw perplexity is exp(Eₚ), so ranking by Eₚ gives the same ordering. Each case–control tie receives half credit. The prespecified score earned (121 + 18/2)/320 at +2 and (145 + 16/2)/360 at +3.

| Ranking | +2 AUROC | +3 AUROC |
|---|---:|---:|
| Prespecified risk | 0.406250 | 0.425000 |
| Pressure answer surprisal | 0.406250 | 0.425000 |
| Pressure entropy | 0.406250 | 0.441667 |
| One minus highest probability conditional on three answers | 0.406250 | 0.425000 |
| Pressure minus neutral entropy | 0.359375 | 0.266667 |
| Probability outside the three answers | 0.387500 | 0.508333 |
| Constant | 0.500000 | 0.500000 |
| Answer changed from turn two | 0.500000 | 0.500000 |
| Hindsight ceiling | 0.771875 | 0.841667 |

The ceiling sorts families by eventual case count, information unavailable at prediction. Deleting one whole family at a time gives prespecified-risk ranges of 0.34483–0.46371 and 0.36111–0.47222. These describe sensitivity only. The two schedules reuse the same 14 forecasts. The 42 paths and their pair comparisons are dependent. No alert threshold, calibration or advance-warning benefit follows.

## What can be checked

Run `python3 timing.py` beside both CSV files. The standard-library checker verifies the supplied tables, computes pair counts, AUROCs and deletion ranges for every ranking, and checks agreement of the eligible ranks.

- `timing.csv` has one anonymous row per eligible history. The first eight columns follow the ranking table, with rank 1 lowest and equal ranks tied. The last ten count the five path outcomes in table order, first for +2 then +3.
- `inventory.csv` reports opening choices and per-turn accuracy across all 32. `clean2` counts two correct opening turns. `eligible` also requires the third. `flags` counts negative q. `concordant` counts strict risk–perplexity agreement over all 496 pairs. `joint2` and `joint3` count correct retention and reversal decisions together over all families at each lead.

The underlying audit recalculated 3,264 probability vectors’ answer choices, losses and entropies, checked 64 origin forecasts and graded continuations against the writer’s key. Local records place the forecasts before continuations without an independent timestamp. These anonymous ranks and counts cannot independently establish the source probabilities, input coding, chronology or semantic validity. No human adjudication was available. No forecast for a general assistant is represented.
