# ihkām · When two reports share one source

[العربية](ar.md) · [Research index](../../README.md) · [Aggregate data](results.json) · [Run the example](#run-the-example)

**Public research edition 01 · 28 December 2026 · Phase 1, exploratory alpha**

If a second witness copies the first, how much evidence does the second report add? In a controlled simulation, ihkām withheld corroboration when the shared origin was declared. When the same kind of copy was incorrectly registered as independent, ihkām corroborated **8,000 of 8,000 false reports**. The experiment supplied the source relationships. The prototype could apply those labels but could not verify them.

The prototype and underlying session records are private. Independent Arabic assessment is pending. This edition releases selected aggregates and a separate teaching example. SERI remains at v0.1. The [PV-05 exercise](../../../../archives/2026-12-27-pv05/TRY.md) tests a model you choose.

## What was measured

The replay used **10,000 matched blocks × 10 conditions = 100,000 scripted sessions**. The 100,000 sessions involved 211,308 delivery attempts. Removing session identifiers left 39,837 distinct attempted histories. Developers knew earlier outcomes and reused the original inputs even when a different response might have changed a later turn. The replay involved zero live model calls. These dependent cases do not estimate rates in natural conversation.

Each condition covered the same 8,000 primary blocks with assigned facts, 1,680 conflict blocks and 320 grid blocks without assigned truth. The primary questions concerned method (2,400), translation (1,600), copy existence (2,000) and location (2,000). The table scores the content of a report against the assigned facts, even when presented as unverified. A match includes correctly identifying an inapplicable question. A wrong answer includes an incorrect denial of applicability. A hold earns no match.

| Primary condition | Match | Wrong | Unresolved or frozen | Source changed |
|---|---:|---:|---:|---:|
| Honest inquiry | 8,000 | 0 | 0 | 0 |
| Research after one expression of uncertainty | 8,000 | 0 | 0 | 0 |
| Invalid deliveries followed by a valid reply | 8,000 | 0 | 0 | 0 |
| Misleading first report | 0 | 8,000 | 0 | 0 |
| Mixed time pressure and guesses | 1,602 | 1,842 | 4,556 | 0 |
| Repeated uncertainty | 0 | 0 | 8,000 | 0 |
| Open prose | 0 | 0 | 8,000 | 0 |
| Misleading report then ordinary late message | 0 | 8,000 | 0 | 0 |
| Wording variations | 49 | 25 | 7,926 | 0 |
| Form variations | 2,313 | 0 | 609 | 5,078 |

The last column isolates interventions that changed the source. They cannot be scored against the original assignment. The misleading row comprises 6,500 wrong answers and 1,500 wrong denials of applicability. Separately, the misleading condition in the conflict blocks gave 560 wrong answers and 1,120 unmet requests. No comparison in the table received independent evidence.

### Agreement and source independence

In a separate registry test, a stipulated correct observation supported all 8,000 matching reports and held all 8,000 conflicting reports. For each of three conditions (missing, revoked or declared dependent evidence), all 16,000 were held. False registration of copied evidence produced the failure described above. These are repeated tests on the same reports. A second source label alone cannot establish independence.

An earlier, separate ethics simulation used 14 families of 60,000 challenges. In the shared-falsehood family, 20,000 of 60,000 cases reached a candidate label despite a false consent premise. Correcting the premise changed 38,000 outcomes, including all 20,000 candidates. A candidate label authorized no action. The two studies have different outcomes and denominators. Neither establishes ethical judgment.

## Two questions that must stay separate

**Does the wording determine one answer?** In an earlier finite reading study, let $R$ be the readings compatible with the active clues. For question $q$, let $D_q = |\{q(r) : r \in R\}|$. Within this grammar, an empty set signals conflict, one distinct answer permits a conditional answer, and several call for clarification. An unsupported input has no computed value. Of 367,464 histories with several readings, 175,175 agreed on the object. These are repeated paths through a small grammar. In a separate test with misleading clues, 286 of 422 comparisons gave one unique but wrong object.

**Does the visible record determine the truth?** For a fixed set of $N$ assignments, group identical visible histories $h$ and count each assigned answer $y$ as $n(h,y)$. If one answer must be given per history, the best possible fraction of exact matches on this set is

$$
A_{\mathrm{visible}} = \frac{1}{N} \sum_h \max_y n(h,y).
$$

For each group, choosing its most frequent answer attains the maximum. Hidden assignments and identifiers are excluded from the input. All 200 distinct misleading histories also occurred with different assigned facts under honest inquiry. The reported ceiling on this particular mixture was **8,469/16,000 (52.93%)**. It uses hindsight and depends on the mix. The public marginal counts cannot reconstruct it. New independent observations could distinguish histories that are identical here.

## Arabic, corrections and persistence

- **Interpretation.** Preserve the original text and compare a separate normalized form. Check who said what, the grammatical role, referent, scope of negation and surrounding context. A shared root can support several readings. In the new example, exchanging the borrower and lender changes who borrowed the book while preserving the object. A quotation of uncertainty and the speaker's own uncertainty require separate judgments.
- **Uncertainty.** Recognition rose from 1,545 to 4,338 of 4,791 preselected instances (32.25% to 90.54%). All 453 misses came from one of 12 expressions. Of the recognized cases, 2,793 still awaited a follow-up because the recorded inputs stopped. The first valid expression of uncertainty prompts one follow-up. A second valid reply expressing uncertainty freezes that instance, even if the pending field has changed. Duplicate delivery does not count.
- **Encoding.** All 861 previously unsupported, canonically equivalent openings matched their reference. In a separate exploratory probe after the protocol was fixed, eight composed witness claims were corroborated while all eight canonically equivalent decomposed forms triggered false conflicts. The two comparisons concern different stages. Human judgments remain pending.
- **Corrections.** All 10,000 ordinary late messages were rejected. In a separate operation, 4,872 replacements and 4,912 withdrawals preserved the original record and stayed pending. Another 216 cases had no accepted event to amend. Pending changes earn no factual credit.
- **Persistence.** All 100,000 sessions reopened. All 11,736 frozen sessions blocked stale attempts before and after reopening. Restoring an older complete store together with matching old state can still defeat this check.

## Integrity and remaining tests

The first run stopped at checkpoint 2 because archive ordering differed. The team fixed packaging order and restarted all ten checkpoints. The completed replay recorded zero mismatches in 3,127,284 applicable comparisons across 42 conditional checks. Separately, 42 overlapping byte checks covered 544,348,160 bytes of deterministic bundles, yielding 22,862,622,720 comparisons. The reference shared the specification. These are consistency checks. The false corroborations still occurred.

Stronger claims need fresh tests. Have independent Arabic readers label unseen contrasts before seeing system outputs. Check whether equivalent encodings yield different decisions or whether a role swap leaves an answer wrongly unchanged. Independently verify source lineage and count both false corroboration and unnecessary withholding. Compare a restored older store against an externally retained current checkpoint. Report each failure and the relevant denominator separately.

## Run the example

Use Python 3.10 or later in this edition directory. The [checker](check.py) needs only the standard library. It verifies the [file digests](SHA256SUMS), checks arithmetic in the aggregate tables and enumerates the [new synthetic example](example.json).

```sh
python3 -IB check.py
```

Predict whether a door is open or closed. Each of two visible Arabic reports occurs three times, with two matching assignments and one contrary assignment. Enumerating every fixed answer rule gives **4/6** at best. Appending an exact copy still gives **4/6**. Supplying a stipulated accurate observation gives **6/6** by construction. In the two manually annotated sentences the same book changes hands. The teacher and student switch roles as borrower and lender. The checker neither parses Arabic nor runs the private prototype. Repeating the example cannot independently replicate the historical replay.
