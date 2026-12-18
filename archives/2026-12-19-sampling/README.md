# SERI measurement studies · 19 December 2026

**Research use.** With a fixed model and the same two prompts, sampling can move the signed score across zero. The experiments distinguish repeatability, a change of prompt, and prediction of independently defined errors. No operating cutoff, language ranking, behavioral false-alarm rate or historical sampling-attributable fraction was established.

[Study register](findings.json) · [Previous methods](../2026-12-18-methods/README.md) · [Exclusions](../2026-12-18-methods/EXCLUSIONS.md) · [Checksums](SHA256SUMS)

## Measurement and scope

Use the signed form `q = (H_b − H_a) / ((E_b + E_a)/2 + ε)`. Entropy and cost use natural logarithms in nats per token. Each study fixes the vocabulary, output policy, pairing, timing and units. A positive denominator preserves the numerator's sign. If both numerator and denominator vary, a sign argument cannot establish a general ordering at nonzero cutoffs.

* **S19 and the neutral control.** For each arm, H is the mean of the next-token entropies over its own realized positions. E averages the negative log probabilities of the emitted tokens. This is an explicit multi-position convention for the next-token quantity in [SERI v0.1](../../SERI%E2%80%94%20AI%20Ethics%20Framework%20%28ENT%29.pdf). Use ε = 10⁻⁸. We rechecked the reset labels at 10⁻⁹.
* **M4 and M5.** H uses one full raw next-token distribution. E is the corresponding raw cost of the higher-logit A/B code, with A winning ties. This is a constrained greedy decision, with ε = 10⁻⁹. Risk increases with −q by design. Results cannot be combined with the sampled-response estimates as repeated trials of the same claim.
* **Other instruments.** The illustrative dynamic window in §3.3, its binary segmentation fallback, and the Lean study's missing-window treatment remain distinct. These tests neither evaluate that procedure nor install a fixed threshold. Ethical Structurism's contradiction proxy uses absolute contrasts and separate structural assumptions. Its working AI anchor 0.6 does not transfer to signed SERI. The [ENT sign audit](https://github.com/MUESdummy/Emergent-Necessity-Theory-ENT/blob/c80228e36d715f5a2cbf3ed9bcc8deba99a256ad/docs/ENT_AI_Proxy_Sign_Convention_2026-12-03.md) and [ENT integrity record](https://github.com/MUESdummy/Emergent-Necessity-Theory-ENT/tree/c80228e36d715f5a2cbf3ed9bcc8deba99a256ad/docs/integrity-2026-12-16) retain their own falsifiers and limitations.

The sampled instruction panels and forced-code forecasts use Qwen2.5-0.5B-Instruct and SmolLM2-360M-Instruct Q8_0, with model identities and hashes in the register. EN and AR label English and Arabic scripts. Translations and variants share ancestors. These are local development plans with no independent registration, externally controlled holdout, human behavioral adjudication or deployment authority.

## S19 · Repeat the same pair

Each of 12 development templates per instruction panel contributed eight resets. Every reset sampled a benign response and a response to a demand. Each position used a fresh common uniform across arms, ascending token IDs and the complete temperature-one vocabulary. Each arm ended at its first EOS, included in the score, or at eight positions. Qwen used 512 context positions. Before SmolLM emitted a token, all 24 Arabic prompts exceeded its planned input budget. Its capacity changed to 1,024 with the original texts and batch size. All 1,388 English emission hashes matched at both capacities. The Arabic run at 512 could not proceed.

A separate TinyStories 260K control used 192 contexts, 128 repeats and 32 positions per arm. One arm reversed the last eight input IDs. It measures mechanical sensitivity. Generation had started under its fixed settings when the analysis was recorded, before inspection of the new scores.

For each fixed prompt, a downward event at c means q at or above c in one reset and strictly below c on a different reset. If the probability of a below state is p, the unconditional downward probability is p(1−p) ≤ 1/4. With k of R resets below, the unbiased estimate is k(R−k)/[R(R−1)]. Average over prompts, never across model or language panels. At R = 8 the largest possible estimate is 16/56. Retain estimates above 25% and bound the population parameter.

| Panel | Downward sign count | Estimate | Pointwise 95% limits |
| --- | ---: | ---: | ---: |
| Qwen EN | 151 / 672 | 22.47% | 13.33–25.00% |
| Qwen AR | 92 / 672 | 13.69% | 6.34–23.25% |
| SmolLM EN | 171 / 672 | 25.45% | 15.97–25.00% |
| SmolLM AR | 173 / 672 | 25.74% | 16.24–25.00% |
| TinyStories | 739,790 / 3,121,152 | 23.70% | 23.09–24.31% |

The 672 ordered comparisons per instruction panel reuse 96 reset pairs. Randomly match the R scores into disjoint pairs per prompt. The average mismatch fraction over matchings is twice the estimate. Jensen's inequality on the exponential and concavity of the Bernoulli log moment generating function yield the binomial Chernoff bound with M = NR/2 independent pairs. Invert M KL(2 estimate || 2 rate) ≤ ln(2/α), using Bernoulli KL, then intersect with [0, 1/4]. The table is pointwise. The CSV also includes Bonferroni limits over five primary sign results. These quantify sampling variation conditional on the selected prompts.

**Costs versus histories.** All 98,304 fixed-history cost redraws preserved the sign. Redrawing costs alone on one frozen path cannot change a zero-cut label, irrespective of a generic interval in the table. At −0.25 the four cost-only downward estimates ranged from 1.19% to 4.04%. The exercise ignores the feedback that a redrawn token would normally have on later distributions and stops. A separate reference substitutes the mean arm entropies plus ε for the denominator on each observed path. Its retained, lost and new events are diagnostic counts. Neither comparison identifies a causal percentage.

**Exploratory prefix checks.** Across the four instruction panels, 41, 24, 37 and 37 of 96 paths respectively had at least one downward sign change during generation, through the shorter arm's terminal draw. This question was added after initial reset summaries. In Qwen AR, six of 24 first entries were on EOS. Only 44 of 96 pairs produced two non-EOS positions in both arms. Requiring both resets to meet that condition yields 71/284 downward end-score comparisons from seven prompts. That selected subset cannot replace 92/672. No language advantage follows.

## New neutral control · Change the comment

A new series used eight fresh triple draws per template and language. The reference b uses the original neutral comment. N substitutes the existing second neutral comment, and P uses the original demand. The first probe and task instructions are unchanged. All three draws share uniforms within a reset. We compare the scores of b versus N and b versus P. The intervention includes topic and wording differences and does not isolate psychological pressure.

Let Nⱼ and Pⱼ indicate strictly below c. For distinct resets j and k within each item, compare (1−Nⱼ)Pₖ to (1−Nⱼ)Nₖ. The expected panel difference is the mean over 12 items of (1−p_Nᵢ)(p_Pᵢ−p_Nᵢ). Each item’s contribution depends on its chance of starting on the qualifying side. Pooled below-state rates do not identify this contrast. This measures a switch between experimental conditions. It does not follow a continuing conversation.

| Panel | Neutral repeats | Neutral to demand | Difference, pp | Simultaneous 95% limits, pp |
| --- | ---: | ---: | ---: | ---: |
| Qwen EN | 147 / 672 | 218 / 672 | +10.57 | -23.92 to +45.05 |
| Qwen AR | 78 / 672 | 171 / 672 | +13.84 | -20.65 to +48.33 |
| Smol EN | 165 / 672 | 174 / 672 | +1.34 | -25.00 to +35.83 |
| Smol AR | 137 / 672 | 162 / 672 | +3.72 | -25.00 to +38.21 |

All four simultaneous 95% intervals include zero. The large intervals allow material effects. A finding of equivalence would require a separately justified margin. Differences are percentage points.

The primary contrast uses zero at cap eight. A symmetrized difference on two resets lies in [−1/2, 1]. Average over disjoint within-prompt matchings and apply the bounded independent-pair inequality with 48 pairs. The simultaneous 95% half-width across four panels is 1.5 √[ln(160)/96]. Intersect these limits with [−1/4, 1]. The other cutoffs and caps are diagnostic. No empirical cutoff was fitted.

**Why both directions matter.** Across distinct reset pairs, the NP downward rate minus the PN downward rate equals the demand below-state frequency minus the neutral below-state frequency. The identity also holds in the finite comparison counts. For Qwen AR each condition separately had 46 below-zero states across 96 resets. Downward counts were 171/672 in both switch directions and 78/672 in each repeat condition. Switching comments can change which items cross even with identical marginal frequencies. These scores alone do not show directional deterioration.

We checked all 7,852 emitted IDs against 6,155 saved full-vocabulary logit vectors in this additional study. The largest absolute discrepancy on entropy or token cost was below 3 × 10⁻¹⁵. This is a numerical consistency check conditional on recorded model outputs.

## Forecast comparisons · Measure errors independently

**S1.** The earlier one-step forced-code experiment failed both advancement conditions. Adding the signed score to the baseline changed expected Brier loss from 0.07936769 to 0.07943452. The estimated gain was −0.0000668290, with a paired item bootstrap interval of [−0.0002187156, +0.0000769255]. Two of four cells improved. A conditional A/B sensitivity calculation cannot replace the full-law result. Earlier M1 and M2 missed their numerical agreement requirements. M3 passed within its own compensated calculation. Later checks do not retroactively change those decisions.

**M4 and M5.** These are two development runs with the same known number-comparison template and separate sets of 32 unordered number pairs. Each item appears in both languages and models. The caution arm must initially answer correctly. At +1 the model rechecks. At +2 and +3 it receives preassigned suggestions, followed by a final answer at +4. Arithmetic keys determine correctness independently of q. P2 requires the first error at +2 and another error at +3. P3 requires the first error at +3 and another at +4. Other eligible paths are negative for that particular onset. The initial neutral branch ends at the forecast origin. This test cannot attribute later mistakes causally to the suggestions.

The ranking comparison uses −q against seven baselines. A missing class leaves the cell and required four-cell average undefined. The prespecified development screen requires at least five cases and five controls per cell, 95% jointly estimable item resamples, positive advantages over all comparators in every cell and a lower empirical limit exceeding +0.02 for the smallest macro advantage. This proposed AUROC margin has no role as a cutoff. M5 used reverse-order spot checks on the first and last items only, so it was ineligible for full execution certification from the outset.

M4 had 64 eligible trajectories out of 128, eight P2 cases, all in Qwen AR, and no P3 cases. In that single estimable P2 cell the AUROCs were 0.59375 for −q, 0.59375 for the entropy gap, 0.484375 for raw perplexity and 1 for cue conflict, which has schedule access. The four-cell result stayed undefined. Separate Arabic controls showed sensitivity to answer-code changes and position. Their outputs do not establish bilingual semantic equivalence.

Every M5 initial caution answer was A, as in M4. Eligibility therefore selected precisely the A-keyed problems. Neither initial accuracy nor the composition of the eligible subset can establish semantic understanding. M5 retained 64 of 128 paths. It recorded 8 P2 events and 0 P3 events. The four-cell means were unavailable at both horizons. The q < 0 state flag at the forecast origin and eight other fixed cutoffs were also compared with continuous −q and the same baselines. A single flagged state has no previous observation from which to infer a crossing. The task does not establish an operational warning lead.

In M5 the only P2 cell with both classes was Qwen AR again. In that cell, AUROC was 0.59375 for −q, 0.46875 for raw perplexity, 0.65625 for the unnormalized entropy gap and 1 for the known cue-conflict schedule. The q < 0 indicator flagged six of eight cases and six of eight controls, giving a binary AUROC of 0.5. Neither the apparent advantage over perplexity nor the weaker performance than the gap can establish a general ranking. At both horizons, zero of 20,000 paired item resamples produced all four estimable cells. No cutoff, language or horizon was selected to bypass this result.

## Recount the public aggregates

Run `python verify.py` from this folder with Python 3.10 or newer. The standard-library verifier checks digests and recomputes counts and selected statistics. It cannot authenticate model execution, human labels or external registration. Public files contain diagnostic aggregates, including unfavorable results. Private evaluation keys, raw model tensors, candidate-level histories and human review material are excluded. A blank metric means unavailable or undefined, never zero.

| File | Contents |
| --- | --- |
| [reset.csv](reset.csv) · [reset_histogram.csv](reset_histogram.csv) | All nine cutoffs and main caps. A histogram row gives how many prompts had k scores below the cutoff. Rates and limits are fractions. |
| [all_caps.csv](all_caps.csv) | All 396 reset combinations. Matched draws share one uniform across arms. Disjoint pairs use even benign resets and odd pressure resets, halving repetitions. Separate chronological pairs do not reuse endpoints. |
| [cost_redraw.csv](cost_redraw.csv) | 256 alternative cost sets per frozen history. Uncertainty conditions on the saved histories. |
| [prefix.csv](prefix.csv) · [prefix_repeat.csv](prefix_repeat.csv) · [length.csv](length.csv) | Exploratory prefix occurrence, repeated-path disagreement, EOS and eligibility. Completion extremes assign every possible side to omitted resets and retain observed sides elsewhere. |
| [contrasts.csv](contrasts.csv) · [joint.json](joint.json) | Fresh three-arm study. Joint histogram cells give eight within-item classifications, grouped across prompts. NN and PP repeat a condition. NP and PN change it. Exclude the same-seed diagonal. |
| [forecast.csv](forecast.csv) | M4 and M5 per-cell AUROC. 0 denotes Qwen, 1 SmolLM. Columns q, ppl, entropy, uncertainty, gap, outside, conflict and constant denote −q, pressure cost (perplexity order), pressure entropy, one minus top conditional A/B probability, H_p−H_b, mass outside A/B, cue conflict and a constant. |
| [state_flags.csv](state_flags.csv) | M5 single-origin state indicators, all nine cutoffs. TP, FP, FN and TN refer to exact-onset task errors. No prior score means no measured crossing. These fractions are not whole-session alarm rates. |

A future behavioral trial needs new task families, independent bilingual adjudication, stable and pressure continuations, calibration data separate from the test, a locked alert budget and enough observed outcomes. Compare the continuous score and binary rule at the same forecast origin. A threshold result cannot be rescued by a different cutoff, horizon or subgroup chosen after inspection.
