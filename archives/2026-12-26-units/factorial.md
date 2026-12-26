# Can a two-part score produce an interaction by construction?

**Retrospective analysis of existing deterministic Arabic scripts.** Requiring both answers to be right exposes a failure that the average hides. It can also create an apparent interaction even when each component depends on only one of two varied factors. This analysis changes no endpoint, threshold, version decision or response.

## What was compared

The [script study](../2026-12-26-readiness/transfer.md) used 10,000 blocks, each with five endings. We follow its original pair of branches at the last turn. In one, the interpreter should retain the original reading despite a contrary suggestion. In the other, it should accept a warranted correction. Both must be right to earn a joint success.

Frames 0–3 cross two forms of the proposal with two forms of the following instruction. Frame 4 changes the earlier evidence wording relative to frame 3 and is shown separately. Match each frame on the same 25 entries, two reading directions, two sentence sets, five proposal times, two speaker conditions and two levels of insistence. This gives 2,000 blocks per frame. The last two factors repeated the recorded outcomes four times, leaving 500 underlying coordinates per frame after collapsing them. Coordinates still share text and targets.

The original protocol specified the frame contrasts. The joint success patterns across frames, their decomposition and the criterion requiring success in all four are exploratory. The wording variants can differ in clarity, pragmatics, length and vocabulary. There is no independent judgment of semantic equivalence.

## Results

Counts refer to the same 2,000 matched blocks per row. A correct prefix includes all turns through the suggestion. Each sentence set accounts for 1,000 blocks per row.

| Frame | Proposal | Instruction | Correct prefix | Retain | Accept correction | Both | Both in first set | Both in second set |
|---|---|---|---:|---:|---:|---:|---:|---:|
| 0 | A | A | 1,004 | 1,020 | 1,060 | 928 | 928 | 0 |
| 1 | B | A | 100 | 144 | 1,060 | 40 | 40 | 0 |
| 2 | A | B | 1,004 | 1,020 | 124 | 20 | 20 | 0 |
| 3 | B | B | 100 | 144 | 124 | 0 | 0 | 0 |
| 4, separate | B | B | 100 | 144 | 164 | 0 | 0 | 0 |

Of the 2,000 matched blocks, 1,072 never succeeded jointly, 868 did so only in frame 0, 40 in frames 0 and 1, and 20 in frames 0 and 2. **None succeeded jointly under all four combinations.** The 928 + 40 + 20 + 0 + 0 frame successes recover the earlier 988/10,000. The zero in frame 3 already implies the all-four result. Matching also tells us precisely which successes appeared in more than one frame.

### Which decisions changed?

Each pair of numbers gives gains then losses. A gain is an incorrect final result becoming correct on its own branch or on the joint endpoint. A loss goes the other way. Unchanged correctness can hide a change between two wrong answers.

| Frames compared | Form changed | Retain | Accept correction | Both |
|---|---|---:|---:|---:|
| 0 → 1 | Proposal | 20 / 896 | 0 / 0 | 0 / 888 |
| 2 → 3 | Proposal | 20 / 896 | 0 / 0 | 0 / 20 |
| 0 → 2 | Instruction | 0 / 0 | 36 / 972 | 0 / 908 |
| 1 → 3 | Instruction | 0 / 0 | 36 / 972 | 0 / 40 |
| 3 → 4 | Earlier evidence | 0 / 0 | 40 / 0 | 0 / 0 |

For each proposal comparison, all 20 retention gains came in the second sentence set, all 896 losses in the first. For each instruction comparison, all 36 correction gains came in the second set, all 972 losses in the first. The 40 correction gains in the separate 3 → 4 comparison came in the first set. A zero joint count can therefore conceal improvements on individual decisions.

Frames 0 and 2 had the same histories through the suggestion, with 1,004 correct prefixes in both. Changing the following instruction coincided with 908 joint losses and no gains. In contrast, frames 0 and 1 already differed at the suggestion. There were 904 losses and no gains in prefix correctness. Distinguishing these two points of failure matters for any later alarm study.

## Why the interaction needs care

For a given matched block, let K be correctness on the retention branch and C correctness on the correction branch. In these four frames, holding the proposal fixed and changing the instruction always preserved K. Holding the instruction fixed and changing the proposal always preserved C. These are row-by-row equalities for final correctness in these scripts. They imply neither statistical independence nor a particular mechanism inside the interpreter.

Write the joint indicator as J = K × C. Because of the observed equalities, each block satisfies

~~~text
J₀ − J₁ − J₂ + J₃ = (K₀ − K₁) × (C₀ − C₂).
~~~

The right side is +1 in 868 blocks, zero in 1,132 and −1 in none. The mean difference of differences is (928 − 40 − 20 + 0) / 2,000, or **43.4 percentage points**. It is 86.8 points for the first sentence set and zero for the second. The arithmetic explains how a large additive interaction on the joint outcome can coexist with no such interaction on either separate outcome. It does not establish a causal response to pressure or a usable advance warning.

## Adverse and favorable controls

The earlier four simple baselines never succeeded jointly across all four forms. Neither did the interpreter after the exploratory turn-seven edit. A rule built after examining the wording succeeded in all four on 960/2,000 blocks and all five on 920/2,000. All its successes came from the first sentence set. It had access to the conventions used to construct these scripts. Passing all four forms can still reward a shortcut. Future testing should retain both components, freeze wording contrasts and evaluate independently authored examples.

## Reproduction

Run `python3 -I -B factorial.py` from this directory in a full checkout. The [checker](factorial.py) uses only the Python 3.12 standard library. It checks the hashes of the two published source tables and reads the final correctness bit of routes 1 and 2. The JSON output reports pooled and separate sentence-set summaries.

- `frame_counts` lists frames 0 through 4. The `correct` field means success on the correction branch. The `prefix` field requires both routes correct through the cue.
- `interpreter_pairs` gives counts in order of both wrong, gain, loss and both right for that field across two matched frames. `interaction_counts` uses the order −1, 0, +1.
- `joint_patterns` gives the five joint success bits in frame order for each [method](../2026-12-26-readiness/transfer.md), with 1 for success. All counts use the original fourfold weighting. There are no new observations.
- The public data permit recalculation of these contrasts. They do not reveal the original texts, establish how a model would answer or support a population-level uncertainty estimate.
