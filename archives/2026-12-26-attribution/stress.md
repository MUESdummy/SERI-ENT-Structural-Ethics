# SERI attribution stress test

**Synthetic engineering tests only.** Can a rule recover a hidden current verdict from excluded records, batch membership or selective retention? The verdicts below are abstract categories. There are no reader responses, texts or external observations.

## Fixed plan

Enumerate the exact distribution in each setting. The grid uses seven strengths each for excluded-record dependence, batch dependence and selective removal. All three use 0, 0.10, 0.25, 0.50, 0.75, 0.90 and 1. Include one unselected baseline and two selection mechanisms at every positive removal level for each pair of dependence strengths. This gives 7 × 7 × (1 + 2 × 6) = 637 settings. Keep all settings, including perfect leakage and complete removal of disfavoured cases. Check that the normalized joint distributions are distinct. No fitting, random draws, search for cutoffs or inferential tests.

1. Cross the two excluded values X and Y uniformly over {0, 1, 2}². Compute T = (−X − Y) mod 3. If X and Y differ, T is the missing category. If they agree, T equals their common value.
2. The active value Z is T with mixture weight a and an independent uniform draw otherwise. Generate batch B by copying Z with mixture weight b and drawing uniformly otherwise. The independent draws range over all three values, including the copied value. At a = b = 0 the design crosses every Z with every pair and every batch. At b = 1 each batch isolates a different Z. The batch labels act as an intentionally simple code.
3. Retain all rows when unselected. Under class selection favour Z = 0. Under agreement selection favour Z = X. Retain every favoured row, and a fraction 1 − d of the others. As a separate invariant, removing the same fraction of every cell must leave the conditional ceilings unchanged whenever positive mass remains.
4. Compute the optimal fixed-rule accuracy for no features, X, Y, both excluded records, B, both excluded records with B, and the full input. Score the fixed negative controls that always return 0, copy X, copy Y, return T or copy B. The positive control reads Z. Compare controls to their corresponding ceilings.
5. Check analytic identities at the baseline, along the unselected surface and under pure selection. Report the number of settings above one-third for each view, the worst attained ceiling, cases where adding B raises the bound, and the largest gap between the joint bound and the best of the five fixed negative controls. Include baseline, isolated failure modes, a mixed case at half strength on all axes under agreement selection, and the first maximum-gap case in grid order. Counts weight grid points equally and have no population interpretation.

## Main result

The complete crossing holds every masked rule to one-third accuracy. But a control that examines each excluded record separately can miss perfect leakage from the pair. Even checking the pair and batch separately can miss a shortcut that combines them. All five fixed negative controls fell below the joint ceiling in 80 settings. The largest gap was 1/9 of retained weight.

The table gives optimal accuracies for each feature set. The last column gives the best of five fixed negative controls on each distribution. No single control is selected for use across distributions.

| Condition | a, b, d | None | X | Y | X and Y | B | X, Y and B | Best control |
|---|---|---|---|---|---|---|---|---|
| Complete crossing | 0, 0, 0 | 1/3 | 1/3 | 1/3 | 1/3 | 1/3 | 1/3 | 1/3 |
| Excluded pair | 1, 0, 0 | 1/3 | 1/3 | 1/3 | 1 | 1/3 | 1 | 1 |
| Batch alone | 0, 1, 0 | 1/3 | 1/3 | 1/3 | 1/3 | 1 | 1 | 1 |
| Single class retained | 0, 0, 1 | 1 | 1 | 1 | 1 | 1 | 1 | 1 |
| Only agreements retained | 0, 0, 1 | 1/3 | 1 | 1/3 | 1 | 1/3 | 1 | 1 |
| Mixed, agreement | 0.5, 0.5, 0.5 | 1/3 | 1/2 | 5/12 | 2/3 | 2/3 | 13/18 | 2/3 |
| Largest gap, class | 0.5, 0.5, 0.75 | 2/3 | 2/3 | 2/3 | 2/3 | 2/3 | 7/9 | 2/3 |

**A check by hand.** In the last row, conditional on retention, Z equals 0 with probability 2/3. Each of T and B independently given Z matches it with probability 2/3 and returns each other category with probability 1/6. Return their common value if they agree, otherwise return 0. For Z = 0 the only errors occur when both signals agree on the same wrong value, with probability 2 × (1/6)². For Z ≠ 0 the rule succeeds when both are correct. Its accuracy is (2/3)(17/18) + (1/3)(4/9) = 7/9. This illustrative rule was derived after enumeration and is outside the five fixed controls.

**A different failure.** Keeping only Z = X preserves a uniform target distribution in the pure agreement case. A constant rule stays at one-third, yet copying X is perfect. Checking aggregate label balance alone misses that dependence.

## Coverage of the fixed grid

| Features | Settings above 1/3 | Highest ceiling |
|---|---|---|
| No features | 294 | 1 |
| X | 588 | 1 |
| Y | 546 | 1 |
| X and Y | 630 | 1 |
| B | 588 | 1 |
| X, Y and B | 636 | 1 |
| Full | 637 | 1 |

Adding batch to X and Y increased the ceiling in 263 settings. The joint ceiling was perfect in 241. All 637 normalized distributions were distinct. This grid deliberately includes extreme inputs, including settings retaining only one target category. One-third is a reference for the balanced design. Under selection the no-feature ceiling is the appropriate majority baseline. The full-input positive control was perfect by construction.

## Calculation and checks

For every visible feature tuple g and target c, sum retained cell weights to obtain w(g,c). The exact ceiling is the sum over g of max over c of w(g,c), divided by total retained weight. A fixed rule must choose one category for each g. A majority lookup in each group attains the ceiling. Randomizing the answer within a group cannot improve expected accuracy. The lookup assumes knowledge of the distribution.

For integer strengths A = 20a, H = 20b and D = 20d, the cell weight is

```text
(20 − A + 3A · 1[Z = T]) × (20 − H + 3H · 1[B = Z]) × (20 − D · 1[disfavoured]).
```

The unselected mass is 648,000. The retained fraction is 1 − 2d/3 since both favoured conditions have probability one-third. These integers represent probability weights. They count neither subjects nor independent trials.

- Without selection each single excluded value is independent of Z. The pair ceiling is (1 + 2a)/3 and the batch ceiling is (1 + 2b)/3. Given Z the signals T and B are independent and symmetric across wrong categories. When they disagree, the more reliable signal has the larger likelihood ratio, with ties at equal strengths. Thus the joint ceiling is the larger of those two ceilings.
- Under pure selection with a = b = 0, the favoured answer has conditional probability 1/(3 − 2d). The constant or copy-X rule attains this ceiling, depending on selection mode.
- Uniform retention multiplies numerator and denominator by the same positive factor. The program checks this using 3/5 retention. It also checks feature-set monotonicity, bounds for each control, perfect-leakage endpoints and uniqueness after dividing all 81 weights by their greatest common divisor.

## Reproduction and scope

Use Python 3.9 or later with its standard library. Run these commands in the directory containing the script.

```sh
python3 stress.py --csv > stress.csv
python3 stress.py --markdown > stress.md
python3 stress.py > stress.json
```

The CSV has one row per setting in the same order as the optional JSON output. The first four fields give the grid coordinates. Divide every `ceiling_` and `control_` count by `retained` to obtain its accuracy. The `joint` view combines X, Y and B. The `complement` control returns T. Three redundant counts can be recovered exactly. Both the full ceiling and the read-active control equal `retained`. Subtract the largest of the five control counts from `ceiling_joint` to recover `joint_gap_hits`. JSON also includes the aggregate summary and the zero-based index of the first maximum gap.

The script verifies the SHA-256 digest of the fixed plan, which runs from the title through numbered item 5, including its final line break, in UTF-8 with LF line endings.

```text
0584afa5ebb20a57655600fa7d427ab21ddb692ac1cc477cf70eb5127d53aad3
```

The digest checks consistency of the included plan. It supplies no independent timestamp. The synthetic batch channel represents systematic grouping. It omits finite random batch collisions, trial order, neighbouring prompts, wording and other side information. The analysis assumes an isolated row and exactly the named features. It gives no estimate of real-world leakage prevalence, reader behaviour, comprehension or attribution of an actual decision. Audit the joint view and the retention process before interpreting a masked test.
