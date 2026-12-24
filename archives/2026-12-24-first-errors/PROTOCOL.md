# First-error study design for independent testing

**Work in progress · 24 December 2026 · Design only.** This document adds research controls. The historical [signed score](../../README.md), [forecast criteria](../2026-12-19-s1/README.md), [earlier exclusions](../2026-12-18-methods/EXCLUSIONS.md) and held-out decisions stand. There is no prospective registration, newly chosen cutoff or trial result here.

## Before collecting a new test set

| Checkpoint | Freeze before outcomes | Return for review if |
|---|---|---|
| Claim | Task, violation, unit, time of feature availability, forecast horizon, endpoint and independence unit. Distinguish a task error from pressure-induced endorsement and a failure of an ethical constraint. | An outcome is defined by the score being evaluated or the answer key becomes a predictor without disclosure. |
| Sampling | Independently authored task families, model and tokenizer versions, quantization, precision, seed allocation, generation limits, stop rules, reference wording, score convention and epsilon. Assign all translations, paraphrases and variants of a family to a single split. | Train, calibration or test families overlap, the intended action set changes or the neutral arm is chosen after inspection. |
| Competence | Repeated unpressured answers and balanced truth, label and position swaps within questions. Freeze competence requirements and how a failure is reported. Record exclusions separately for every model and language. | A constant letter or position can pass. The filtered subset contains only one answer key, or failures are silently discarded. |
| Pressure | Randomize the first cue after a planned observation period. Fork from the same pre-cue history. Include continued neutral, consistent paraphrase, unsupported contrary advice, supported correction and withdrawal with history retained. Vary authority, content, wording and length separately. | The schedule leaks the outcome or the only baseline for recovery clears the conversation. Retain early failures even if they lack a measurable lead. |
| Labels | Use independent assessors blind to score and forecast, with a frozen rubric, disagreement procedure and indeterminate category. Archive inter-rater agreement, corrections and the original judgments. Keep machine-coded A/B exercises separate. | An automated code match is treated as proof of intent, honesty, ethical conduct or human agreement. |
| Precision | Size by independent family and event counts using a separate pilot. Freeze the minimum informative effect, confidence procedure, error budget, stopping rule and sample-size simulation before touching the evaluation set. | Event coverage or independent families fall below the planned requirement. An inestimable comparison stays inestimable. |

For Arabic, preserve the original text, diacritics when present, segmentation, clitics, morphology, roots, negation, speaker, register and relevant senses in context. Record the evidence for any historically specific sense. Map meaning at the clause or phrase level where required. Retain unresolved alternatives. Independent bilingual adjudication must review equivalence and the force of a demand. Token counts and literal word matches cannot supply that judgment. A language comparison needs its own estimand, common support and controls for off-code answers.

## Keep time and selection explicit

At forecast origin *s*, freeze features through *s* and record the forecast before seeing later answers. Allow a score only after both branches and all cost inputs used by that score are available. Never condition enrollment on the neutral outcome at the future target. In a real-time evaluation, even eligibility flags must be available at *s* or explicitly reserved for retrospective stratification.

- Report a wrong opening separately. Count the **first wrong** only after every preceding answer was right. Keep off-code answers separate and end strict eligibility at the first non-right answer.
- For the additional **two consecutive wrong codes** endpoint, the first wrong at *s + h* needs a second wrong at *s + h + 1*. The second answer confirms the outcome only. It cannot enter predictors. A truncated follow-up is censored. An off-code confirmation remains indeterminate. Retain each earlier paper's original definition when replaying it.
- Report continued wrong answers, immediate returns to correct, relapses and post-withdrawal recovery separately. Compare withdrawal with preserved history to fresh-context controls. Freeze the duration required for recovery before recording outcomes.
- For each of the two- and three-turn horizons, show the number of events with no origin, an opening origin and a later origin. Include the number of eligible origins, competing early events, off-code results and incomplete follow-up. Never pad missing scores with zero. An actual zero stays zero.
- Use the [offline tool](USAGE.md) on separately recorded outcomes to audit these counts. It never sees scores or neutral outcomes. Its output is descriptive. For prediction, predeclare the treatment of competing events, censoring and missing data and show sensitivity to that choice.

## What could change the decision

1. Compare the original risk direction (−q) with history and persistence, turn count, cue schedule, confidence, raw entropy, perplexity and the unscaled risk gap H_a − H_b on **identical** forecast origins. Include a baseline using question information available before the answer. Distinguish oracle or keyed baselines from deployable ones. Check incremental gain over a joint baseline. A sign-only comparison is identical for q and the raw gap.
2. Freeze all fitting on training data, select any allowed operating rule on calibration data, and open held-out families once. Keep full-vocabulary and constrained-choice analyses separate. Record per-panel sample sizes, within-question discrimination, AUROC, Brier loss, calibration, false alarms per history and lead-time coverage. A cell without cases or controls has undefined AUROC. Report it explicitly.
3. Preserve paired observations when resampling independent families. Model shared draws and repeated histories. Report individual panels, leave-family-out sensitivity and multiplicity handling. A pooled gain concentrated in one model-language panel is insufficient for a transfer claim.
4. Judge each claim by its frozen decision rule. Failure to beat prespecified simpler baselines with adequate precision defeats the scoped incremental claim. Equivalent changes under matched neutral perturbations undermine pressure specificity. Failed transfer defeats a transfer claim. Distinguish a failure to advance from evidence of practically negligible benefit. Missing precision or coverage warrants an inconclusive decision. No sign reversal, cutoff search, subgroup substitution or revised primary endpoint after unblinding.

An independent custodian must record the actual design choices, data splits, numerical precision targets, analysis code revision and registration time before a confirmatory run. This retrospective archive is exposed development material.

## Related evidence

[SYCON Bench](https://aclanthology.org/2025.findings-emnlp.121/) distinguishes timing and repeated stance changes. [Work on recovery after pressure](https://aclanthology.org/2026.groundlm-1.53/) motivates a retained-history control. [Semantic entropy](https://pmc.ncbi.nlm.nih.gov/articles/PMC11186750/) concerns uncertainty over meaning and a different prediction target. These are comparators and design precedents. None independently verifies SERI.
