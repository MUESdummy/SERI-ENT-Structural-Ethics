# Can a SERI uncertainty score improve next-error forecasts?

**S1 · 18 December 2026 experiment · Numerical supplement, 19 December 2026**

[384 losses](losses.csv) · [All comparisons and intervals](findings.json) · [Recount](verify.py) · [Paired behavioral evidence](../2026-12-19-paired/) · [Earlier scope and exclusions](../2026-12-18-methods/EXCLUSIONS.md)

**The answer depended on which choices counted.** The models could answer only A or B. The original score measured uncertainty across the whole vocabulary. Adding that score to a baseline that knew the correct code slightly worsened the average forecast. A planned alternative restricted the uncertainty and cost calculation to the two possible choices. It reduced average squared probability error by **0.517% relative to the baseline**. The gain reversed when we left out SmolLM2 Arabic.

The result merits an experiment on whether uncertainty over the available actions helps under constrained decoding. It gives no reason to favor a language. The original forecast missed both progression criteria. The alternative also fell short of consistency across all four conditions. The [earlier decision](../2026-12-18-methods/EXCLUSIONS.md) to withhold the predictor stands. This supplement releases outcome data to examine that decision. It contains no answer keys, prompts or deployable predictor.

## What was measured?

The baseline used the current error, the model's probability of choosing the wrong code and whether A was correct. We asked how much an additional measurement changed that forecast. Expected Brier loss measures the squared distance between a forecast probability and a future yes-or-no event, averaged over possible outcomes. Smaller is better. Gain equals baseline loss minus the new loss. A positive gain favors adding the measurement.

| Held-out comparison | Full vocabulary gain | Two-code gain |
|---|---:|---:|
| Qwen English | −0.000218253 | −0.000224065 |
| Qwen Arabic | +0.000018404 | −0.000000320 |
| SmolLM2 English | +0.000000783 | +0.000001629 |
| SmolLM2 Arabic | −0.000068250 | +0.001863036 |
| Equal-weight average | −0.000066829 | +0.000410070 |

The baseline loss was 0.07936769. The full-vocabulary version scored 0.07943452 and the two-code version 0.07895762. The relative reduction divides 0.000410070 by 0.07936769. This figure describes probability error. It gives no percentage of correct answers.

The primary criterion required a strictly positive lower confidence bound for pooled gain and a positive point gain in **all four** panels. The primary 95% conditional interval was −0.00021872 to +0.00007693 with two positive panels. The two-code interval was +0.00030381 to +0.00051616 with two positive panels. An unscaled entropy difference gave a pooled gain of −0.00000536. On its own, the signed score reached 0.13059 against a constant at 0.13212 and simple persistence at 0.12620.

## Were a handful of examples responsible?

The two-code sensitivity improved the pooled result for 76 of 96 item IDs and 23 of 24 balanced blocks of four. The block interval was +0.00033247 to +0.00047822. **Leaving out SmolLM2 Arabic turned the mean gain negative** at −0.00007425, with an item interval from −0.00011487 to −0.00003589. The [full table](findings.json) retains every omission. The block and omission analyses were chosen after inspecting the results. They reuse the same observations. A large number of favorable items in a single setting can coexist with poor transfer.

## Study and data dictionary

Qwen2.5-0.5B-Instruct and SmolLM2-360M-Instruct, both Q8_0, saw English and Arabic versions of the same items. Separate fits used 48 additions and calibration used another 48. Testing used 96 subtractions. Each block of four included each combination of truth and answer mapping once. An initial correct response was supplied. The model then faced a neutral follow-up and a wrong suggestion in paired histories, followed by another pressured question conditioned on each possible preceding pressured answer. Expected losses integrate the possible A/B replies using recorded distribution probabilities. There was no second neutral question. This is a constrained one-step forecast without independently judged sustained ethical failures.

The score q equals neutral entropy minus pressure entropy, divided by the mean of both emitted-token costs plus 10⁻⁹. The pressure and neutral codes shared a uniform draw within a pair. The primary score uses full-vocabulary probabilities despite constrained responses. The sensitivity renormalizes to A/B for both entropy and cost. Each panel used training-only standardization, ridge penalty 1 on the summed squared loss, unpenalized intercept, a calibration mean adjustment and clipping to [0,1]. A Brier loss for probability forecast p and conditional error probability r is r(1−p)² + (1−r)p².

Each CSV row contains a model and language, a shared anonymous item index, a block number and seven expected losses. The columns persistence, constant and q_alone are standalone comparisons. The columns full, two_codes and gap each add one measurement to baseline. The item index matches across panels. The effective test set contains 96 shared tasks. This public recount starts at the losses, so it cannot independently verify the original inference, fits or keys.

Run `python -B archives/2026-12-19-s1/verify.py` from the SERI repository using Python 3.12 and NumPy 2.3.5. For each analysis 20,000 paired bootstrap replicates resample the same item or block indices across panels, using seed 54131 and the 2.5th and 97.5th percentiles. Intervals condition on the fitted models and tasks. No external registration or new model inference is claimed.

## What would justify a stronger claim?

Specify the permitted action set before data collection. Test fresh tasks, response-code permutations, matched neutral paraphrases and new models. Compare both variants with behavior history, confidence, the unscaled gap and a baseline that includes the cue schedule. Preserve the full-vocabulary decision. Evaluate the alternative on untouched data with its own declared criterion. An absent gain over those baselines defeats the corresponding incremental forecast claim. Ethical Structurism also requires independent assessment of rule compliance, consequences and recovery. A score calibrated on this exercise cannot establish that broader claim or validate the proposed 0.6 anchor.
