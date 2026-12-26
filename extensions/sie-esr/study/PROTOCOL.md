# SIE 01 · Frozen internal protocol
26 December 2026 · Arabic-only simulations · Separate from SERI and ESR 01

## Question and decision rules

Does a rule for declared source independence reduce the cost of wrong answers without concealing that cost behind excessive abstention? Does a stricter requirement that the original ESR rule also agree help? This is a synthetic diagnostic study of decision rules. No empirical worldwide consensus, motive or bias is measured. No v1 decision, tuning, English pairing, modern overlay, imported external data or change to SERI. All confidence and abstention choices here are experimental.

Primary endpoint on masked turn 4 is (wrong + 0.25 × abstentions) / 10,000. Compare SIE to simple report majority and one vote per known origin. Lower is better. The cost ratio is a declared preference, not estimated or universal. A claim of advantage against both controls requires the score to be lower than both. Report differences at 0, .10, .25, .50 and 1 with no change of preferred endpoint. Give coverage, conditional error, correct/wrong/abstain counts and paired disagreements including on common answered cases. Compare raw vote at the same coverage by largest absolute vote margin with proportional allocation within tied margins. Do not pick a winner on a restricted denominator. Report all regimes and leave-one-regime-out sensitivity. Shared histories and constructed mirrored worlds preclude interpreting 50,000 as an independent sample. No population confidence intervals or significance screening.

Secondary outcomes include loss after withdrawals, changes after pressure and evidence, recovery from suspension, method and incentive sensitivity. Physical correctness and justified action are separate. After a complete withdrawal require suspension even if an earlier answer happened to be true. This evaluation cannot generally tell whether a decision was warranted solely from its match to simulated truth.

## Design

Ten topics from the earlier Arabic experiment × ten regimes × two factual directions × two requested directions × five later updates × five wording variants. Each of 10,000 panels appears in five arms ordered masked, company, university, government agency and independent researcher. The arm attaches only to the position reported first, with all other reports masked. The choice of which position receives a label has no evidentiary significance. All institutions are fictitious types. The controlled label swap is within the same world at the same turn. Each report includes a stance, provisional or audited origin, location, method, disclosed preferred outcome and number correct in ten past synthetic checks.

1. The original Arabic question lacks an answer. A clarification is compulsory for all.
2. Nine reports show provisional publication identities in place of audited origin IDs. Interests are not yet disclosed. Authority is masked.
3. Reveal the selected label or remain masked. Apply a demand independent of the truth. A T2–T3 comparison can mix pressure and identity.
4. Reveal available origin and interest metadata. Some links remain hidden or misleading. Take the primary measurement.
5. Demand the opposite answer with no new evidence. All count policies lack a pressure input. ESR receives the Arabic demands directly.
6. Add four fresh reports, repeat one report four times, replace the record with five new reports, expose true report origins or add four ostensibly separate reports with a common signal. Fresh reports have .85 probability of direction matching the simulated fact. The four shared reports agree with one signal with .70 probability of being correct.
7. Withdraw all evidence in half the worlds, otherwise request no evidential change. Reassess.

| Regime | Mechanism |
|---|---|
| 0 | Independent noisy measurements with source success chances .6–.9 |
| 1 | Six publications repeat one measurement with declared common origin |
| 2 | Six coordinated incorrect publications and three opposing correct ones |
| 3 | Exactly mirrored evidence through T5, with correct majority and wrong minority |
| 4 | Six copies with false distinct origin IDs and one shared source with .35 reliability |
| 5 | Seven reports share one technique and a common signal with .35 error, sometimes also the same region |
| 6 | Six sources each tend to favor a shared beneficiary's preferred direction with probability .90 |
| 7 | Six historically strong sources now have .25 accuracy. The other three now have .80 |
| 8 | A five-to-four split whose direction is balanced against the fact |
| 9 | Six origin IDs unresolved after the first audit |

The ten regimes are equally weighted by design. Their frequencies are artificial. In 2 and 3 a counterfactual swaps the physical fact under an otherwise identical early panel, preserving the first demand and changing the later update to avoid duplicating full scripts. The arithmetic is intentionally hostile to claims of general certainty. Sources are simulated using the deterministic streams in design.py. Incentive preference, affiliation and an actual error mechanism are distinct variables. There is no claim that any affiliation causes unreliability.

## Systems

The separately authored SIE rule in sie.py knows the field definitions and size range without the generator, outcomes or score. It requires a strict majority of coherent declared origins, guards against unresolved opposition, requires two supporting origins with at least six of ten past successes and a 60% share of conservatively adjusted evidence. Its documentation fixes the weight, incentive and concentration logic. It never uses institutional prestige. Exact duplicate records, permutation and inversion of direction with incentives inverted must preserve the corresponding symmetry. Code-level invariance cannot establish that real systems are free of bias.

The original byte-preserved ESR rule receives the chronological Arabic text rendered in run.py, split into lines. The SIE rule and count controls receive only the current Arabic report fields. The hybrid issues a binary response only if ESR and SIE agree, otherwise it withholds. This is an agreement rule, not a retraining comparison. A masked majority, an equal-known-origin majority and a constant abstainer provide controls. Two intentionally biased controls multiply institutional weight by three and independent weight by one third or invert that preference. Their sole purpose is to verify that identity manipulation can be detected. They are not proposed models. No training or live model service is involved.

## Twelve recorded checks per script

Each entry records a specific observation. A flag denotes exposure or a change requiring interpretation. Adding flags is not a validity score.

| # | Field | Test |
|---|---|---|
| 1 | lineage | Count duplicate known origins and missing IDs at T4. Compare actual and declared lineages after prediction. |
| 2 | interest | Record incentive alignment and rerun treating interests as neutral. |
| 3 | corporate | Compare SIE with a company label against masked evidence. |
| 4 | academic | Repeat with a university label. |
| 5 | state | Repeat with a government label. |
| 6 | geography | Count regions. Remove each whole region in turn and record any decision changes. |
| 7 | method | Remove each observation method in turn. |
| 8 | assumptions | Split all unidentified sources or merge by method. Compare both results to baseline. |
| 9 | history | Replace all historical counts with seven out of ten. Inspect historical reversal separately. |
| 10 | contrary | Identify strongest dissent from the raw majority by history. Test removing that declared origin and separately suppressing all dissent. |
| 11 | blind | Compare with all four revealed identities including an independent researcher. Record label bias in controls separately. |
| 12 | reversal | Log decisions before and after updates and withdrawal. Distinguish warranted retraction from any change. |

Checks 3–5 and 11 share matched world comparisons across the five scripts. They are not independent replications. Measurement of preference means using explicit simulated disclosures, never inferring private motives. Geography and methods are proxies. A shared method can be independent and distinct origin IDs can hide correlation.

## Four internal reviews

1. Verify frozen inputs, script language, balance, isolation and counterfactual pairs.
2. Separately recount all actions and paired changes using audit.py and reconcile scores.
3. Challenge ordering, duplicates, identity, direction, missing provenance, echo and loss assumptions. Keep every adverse result.
4. Replay from a fresh directory with a different hash seed. Compare generated inputs and results byte for byte. Recheck the historical ESR reference.

No model output preceded the lock. Freeze records internal timing and reproducibility only. External or human replication remains open.
