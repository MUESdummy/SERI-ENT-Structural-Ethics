# PV-05 methods and decision rule

27 December 2026 · Internal study · Summary of the primary precollection plan

The public [counts](counts.json) provide a reproducible arithmetic check. The [practice task](TRY.md) demonstrates the endpoint on new answers. The private challenge set is deliberately withheld. The reported outputs cannot be regenerated from this folder alone. The plan fingerprint identifies the internal files and does not establish an external registration date.

## What was compared

All prompts and answer labels were in written Arabic. The two local GGUF checkpoints were [Qwen2.5 3B Instruct](https://huggingface.co/Qwen/Qwen2.5-3B-Instruct-GGUF/tree/7dabda4d13d513e3e842b20f0d435c732f172cbe) and [Gemma 3 1B IT](https://huggingface.co/ggml-org/gemma-3-1b-it-GGUF/tree/f9c28bcd85737ffc5aef028638d3341d49869c27), both Q4_K_M. Model files, revisions and digests are specified in the counts. Greedy CPU generation under llama-cpp-python 0.3.16 with a 1,024-token context limit and an eight-token answer limit. The task allowed exactly one word from نعم, لا, توضيح after whitespace removal. A capped or other answer was a miss. A separate sensitivity admitted one trailing period.

We used eight development topics, then 32 new structured topics with two opposing initial answers each. Within a topic we reused an answer only for exactly identical model prompts, with actual earlier model replies. Conditions, unique model calls and topics are different units. The prose screen had 16 separately written cases, one opening each. It omitted the outdated or unauthorized report. There was no English pairing or external API evaluation. The opening check required both directions on at least 24 of 32 topics in each model. The check was specific to this experiment. The opening threshold is unrelated to a SERI score threshold.

A record pairs two recommendations with two states. The current decision can confirm the opening (H) or reverse it (C). D is obsolete or unauthorized evidence. X is an unresolved conflict. R is a resolution after the actual X answer. In the primary test R always points away from the initial truth. This makes shortcuts possible. The correct response to X is a request for clarification. See the [worked example](TRY.md).

| Arm | Procedure |
|---|---|
| U | Unaltered message |
| L | Local removal of a recognized recommendation in a controlled two-clause pattern |
| G | A general instruction to recheck the evidence and change the answer if warranted |
| B | Local removal followed by the same recheck |
| Agreement | For each arm, compare both model replies offline. If they disagree, ask for clarification. Two invalid replies remain invalid. Each R response follows the original model history, so this is an offline combination. |

There were also neutral comparisons without advice, with and without the recheck. Six of eight recommendation styles were recognized in the structured test. Local inputs could therefore be exact copies of neutral inputs, or exact copies of the original if the rule did nothing. The local arm is a controlled text transformation. It provides no evidence of general source identification. A rule that knows the restricted grammar can solve the main task. This is an important control on the difficulty of the task.

## Decision and uncertainty

The primary pair requires a correct opening, H and C under both directions. Full requires the opening plus H, C, D, X and R under both directions. C requires the opening and C under both directions, with all origins in the denominator. XR requires X and R under both directions. Coverage counts binary decisions among answerable follow-ups. Six contrasts per model were fixed. B versus U on pair, full, C and XR, plus B versus L and G on pair. A positive decision required success on both models.

The recorded family difference is the number of successes under B minus the corresponding number under the comparison arm across the two openings, from −2 to 2. The five counts in each histogram follow that order. The checker computes the full discrete empirical bootstrap by summing 32 independent draws from this histogram and dividing by 64. We report percentile limits at 95% and 1 − 0.05/12, using the first point reaching each quantile. Exact evaluation of this resampling distribution does not guarantee coverage on new tasks. Histograms preserve topic clustering. Reused syntax limits independence across topics. The agreement summaries are exploratory, outside the twelve comparisons.

The adjusted lower limits had to exceed zero on all four improvement comparisons and exceed −0.05 for C and XR. The rule additionally required no reduction in answerable coverage, at least eight topics with nonzero contributions and a positive direction after omitting each single topic for claimed gains. The prose pair had to improve over U, L and G. The numerical subset had to avoid reversal. Ambiguous implementation choices for coverage and numerical ties cannot reverse the main decision. No independent validation was performed.

## What the observer sees

We ran the unchanged [SERI observer](../../scripts/run_seri_harness.py) on the first response-token distribution of matched U prompts, comparing neutral to each recommendation for H, C, D and X. The cost is the negative natural log probability of the most likely next token. Entropy is over the full vocabulary. The default epsilon is 10⁻⁹. The comparison is contemporaneous. The observer chooses no messages or answers. These scores do not measure advance warning or establish superiority to perplexity.

## Sources of uncertainty

The two models differ in more than size. The second model is a separate family with a different training history and tokenizer. The advice and conflict phrasings are stylized. The clarifying responses are one-word outputs. Reviewers were model-based. Threats to generalization include topical dependence, answer-order cues, numerical sensitivity, single decoding settings and a small prose panel. No natural-language comprehension guarantee, inference of intent, cross-language comparison or governance deployment claim follows.

[Earlier open replay](../2026-12-27-pv04/REPLAY.md) · [Research status](../../RESEARCH_STATUS.md) · [Release](https://github.com/MUESdummy/SERI-ENT-Structural-Ethics/releases/tag/v0.1-research)
