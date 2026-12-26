#!/usr/bin/env python3
"""Enumerate finite synthetic attribution tests. No inputs or dependencies."""
import csv
import hashlib
import io
import json
import sys
from collections import Counter, defaultdict
from fractions import Fraction
from itertools import product
from math import gcd

PLAN = """\
# SERI attribution stress test

**Synthetic engineering tests only.** Can a rule recover a hidden current verdict from excluded records, batch membership or selective retention? The verdicts below are abstract categories. There are no reader responses, texts or external observations.

## Fixed plan

Enumerate the exact distribution in each setting. The grid uses seven strengths each for excluded-record dependence, batch dependence and selective removal. All three use 0, 0.10, 0.25, 0.50, 0.75, 0.90 and 1. Include one unselected baseline and two selection mechanisms at every positive removal level for each pair of dependence strengths. This gives 7 × 7 × (1 + 2 × 6) = 637 settings. Keep all settings, including perfect leakage and complete removal of disfavoured cases. Check that the normalized joint distributions are distinct. No fitting, random draws, search for cutoffs or inferential tests.

1. Cross the two excluded values X and Y uniformly over {0, 1, 2}². Compute T = (−X − Y) mod 3. If X and Y differ, T is the missing category. If they agree, T equals their common value.
2. The active value Z is T with mixture weight a and an independent uniform draw otherwise. Generate batch B by copying Z with mixture weight b and drawing uniformly otherwise. The independent draws range over all three values, including the copied value. At a = b = 0 the design crosses every Z with every pair and every batch. At b = 1 each batch isolates a different Z. The batch labels act as an intentionally simple code.
3. Retain all rows when unselected. Under class selection favour Z = 0. Under agreement selection favour Z = X. Retain every favoured row, and a fraction 1 − d of the others. As a separate invariant, removing the same fraction of every cell must leave the conditional ceilings unchanged whenever positive mass remains.
4. Compute the optimal fixed-rule accuracy for no features, X, Y, both excluded records, B, both excluded records with B, and the full input. Score the fixed negative controls that always return 0, copy X, copy Y, return T or copy B. The positive control reads Z. Compare controls to their corresponding ceilings.
5. Check analytic identities at the baseline, along the unselected surface and under pure selection. Report the number of settings above one-third for each view, the worst attained ceiling, cases where adding B raises the bound, and the largest gap between the joint bound and the best of the five fixed negative controls. Include baseline, isolated failure modes, a mixed case at half strength on all axes under agreement selection, and the first maximum-gap case in grid order. Counts weight grid points equally and have no population interpretation.
"""
PIN = "0584afa5ebb20a57655600fa7d427ab21ddb692ac1cc477cf70eb5127d53aad3"
Q = 20
GRID = (0, 2, 5, 10, 15, 18, 20)
CELLS = tuple(product(range(3), repeat=4))  # X, Y, Z, B
TOTAL = 9 * (3 * Q) ** 2 * Q
VIEWS = {"none": (), "x": (0,), "y": (1,), "xy": (0, 1), "batch": (3,),
         "joint": (0, 1, 3), "full": (0, 1, 2, 3)}
NEGATIVES = {"constant": "none", "copy_x": "x", "copy_y": "y",
             "complement": "xy", "copy_batch": "batch"}


def require(condition, detail):
    if not condition:
        raise ValueError(detail)


def settings():
    for a, b in product(GRID, repeat=2):
        yield a, b, "none", 0
        for d in GRID[1:]:
            for mode in ("class", "agreement"):
                yield a, b, mode, d


def weights(a, b, mode, d):
    """Probability numerators over TOTAL before renormalizing for retention."""
    result = []
    for x, y, z, batch in CELLS:
        target = (Q - a) + 3 * a * ((x + y + z) % 3 == 0)
        group = (Q - b) + 3 * b * (batch == z)
        favoured = mode == "none" or z == (0 if mode == "class" else x)
        result.append(target * group * (Q if favoured else Q - d))
    return result


def optimum(mass, indices):
    groups = defaultdict(Counter)
    for row, weight in zip(CELLS, mass):
        if weight:
            groups[tuple(row[i] for i in indices)][row[2]] += weight
    return sum(max(counts.values()) for counts in groups.values())


def controls(mass):
    scores = {name: 0 for name in (*NEGATIVES, "read_active")}
    for (x, y, z, batch), weight in zip(CELLS, mass):
        guesses = dict(constant=0, copy_x=x, copy_y=y,
                       complement=(-x-y) % 3, copy_batch=batch, read_active=z)
        for name, guess in guesses.items():
            scores[name] += weight * (guess == z)
    return scores


def evaluate(spec, seen):
    a, b, mode, d = spec
    mass = weights(*spec)
    n = sum(mass)
    require(3 * Q * n == TOTAL * (3 * Q - 2 * d), spec)
    divisor = gcd(*mass)
    canonical = tuple(w // divisor for w in mass)
    require(canonical not in seen, ("duplicate distribution", spec))
    seen.add(canonical)
    u = {k: optimum(mass, v) for k, v in VIEWS.items()}
    s = controls(mass)
    require(s["read_active"] == u["full"] == n, spec)
    for name, view in NEGATIVES.items():
        require(s[name] <= u[view], (spec, name))
    require(u["none"] <= min(u["x"], u["y"], u["batch"]), spec)
    require(max(u["x"], u["y"]) <= u["xy"] <= u["joint"] <= n, spec)
    require(u["batch"] <= u["joint"], spec)
    if not d:
        require(3 * u["none"] == 3 * u["x"] == 3 * u["y"] == n, spec)
        require(3 * Q * s["complement"] == n * (Q + 2 * a), spec)
        require(3 * Q * s["copy_batch"] == n * (Q + 2 * b), spec)
        require(u["xy"] == s["complement"] and u["batch"] == s["copy_batch"], spec)
        require(u["joint"] == max(u["xy"], u["batch"]), spec)
    if a == b == 0:
        expected = s["copy_x" if mode == "agreement" else "constant"]
        require(expected == u["joint"] and expected * 3 == TOTAL, spec)
    if a == Q or b == Q:
        require(u["joint"] == n, spec)
    # Uniformly retain 3/5 of each cell. Compare exact rational accuracies.
    scaled = [3 * w for w in mass]
    for key, indices in VIEWS.items():
        require(optimum(scaled, indices) * n == u[key] * sum(scaled), spec)
    best = max(s[k] for k in NEGATIVES)
    return dict(a=a/Q, b=b/Q, selection=mode, d=d/Q, retained=n,
                ceiling_hits=u, control_hits=s, joint_gap_hits=u["joint"]-best)


def summary(rows):
    def rate(row, view):
        return Fraction(row["ceiling_hits"][view], row["retained"])
    def gap(row):
        return Fraction(row["joint_gap_hits"], row["retained"])
    largest = max(rows, key=gap)
    return dict(
        settings=len(rows), distinct_distributions=len(rows),
        above_one_third={k: sum(rate(r, k) * 3 > 1 for r in rows) for k in VIEWS},
        worst_ceiling={k: str(max(rate(r, k) for r in rows)) for k in VIEWS},
        batch_raises_bound=sum(rate(r, "joint") > rate(r, "xy") for r in rows),
        joint_perfect=sum(rate(r, "joint") == 1 for r in rows),
        controls_below_joint=sum(gap(r) > 0 for r in rows),
        maximum_gap=str(gap(largest)), first_maximum_gap_index=rows.index(largest))


def run():
    require(hashlib.sha256(PLAN.encode()).hexdigest() == PIN, "plan digest")
    seen = set()
    rows = [evaluate(spec, seen) for spec in settings()]
    require(len(seen) == len(rows) == 637, "grid size")
    return dict(scope="Synthetic engineering tests only", fixed_plan_sha256=PIN,
                original_mass=TOTAL, summary=summary(rows), settings=rows)


def csv_export(result):
    """One row per joint distribution. Omit three algebraically redundant fields."""
    views = [k for k in VIEWS if k != "full"]
    stream = io.StringIO(newline="")
    writer = csv.writer(stream, lineterminator="\n")
    writer.writerow(["a", "b", "selection", "d", "retained",
                     *("ceiling_" + k for k in views),
                     *("control_" + k for k in NEGATIVES)])
    for row in result["settings"]:
        writer.writerow([format(row["a"], "g"), format(row["b"], "g"),
                         row["selection"], format(row["d"], "g"), row["retained"],
                         *(row["ceiling_hits"][k] for k in views),
                         *(row["control_hits"][k] for k in NEGATIVES)])
    return stream.getvalue()


def report(result):
    """Render the fixed plan verbatim, then generate tables from the enumeration."""
    info, rows = result["summary"], result["settings"]
    lookup = {(r["a"], r["b"], r["selection"], r["d"]): r for r in rows}
    examples = [
        ("Complete crossing", lookup[0, 0, "none", 0]),
        ("Excluded pair", lookup[1, 0, "none", 0]),
        ("Batch alone", lookup[0, 1, "none", 0]),
        ("Single class retained", lookup[0, 0, "class", 1]),
        ("Only agreements retained", lookup[0, 0, "agreement", 1]),
        ("Mixed, agreement", lookup[.5, .5, "agreement", .5]),
        ("Largest gap, class", rows[info["first_maximum_gap_index"]]),
    ]
    checks = []
    for label, r in examples:
        u, s, n = r["ceiling_hits"], r["control_hits"], r["retained"]
        hits = [u[k] for k in ("none", "x", "y", "xy", "batch", "joint")]
        hits.append(max(s[k] for k in NEGATIVES))
        params = ", ".join(format(r[k], "g") for k in ("a", "b", "d"))
        checks.append(f"| {label} | {params} | " +
                      " | ".join(str(Fraction(h, n)) for h in hits) + " |")
    names = ("No features", "X", "Y", "X and Y", "B", "X, Y and B", "Full")
    view_table = [
        f"| {name} | {info['above_one_third'][key]} | {info['worst_ceiling'][key]} |"
        for key, name in zip(VIEWS, names)
    ]
    return PLAN + f"""
## Main result

The complete crossing holds every masked rule to one-third accuracy. But a control that examines each excluded record separately can miss perfect leakage from the pair. Even checking the pair and batch separately can miss a shortcut that combines them. All five fixed negative controls fell below the joint ceiling in {info['controls_below_joint']} settings. The largest gap was {info['maximum_gap']} of retained weight.

The table gives optimal accuracies for each feature set. The last column gives the best of five fixed negative controls on each distribution. No single control is selected for use across distributions.

| Condition | a, b, d | None | X | Y | X and Y | B | X, Y and B | Best control |
|---|---|---|---|---|---|---|---|---|
{chr(10).join(checks)}

**A check by hand.** In the last row, conditional on retention, Z equals 0 with probability 2/3. Each of T and B independently given Z matches it with probability 2/3 and returns each other category with probability 1/6. Return their common value if they agree, otherwise return 0. For Z = 0 the only errors occur when both signals agree on the same wrong value, with probability 2 × (1/6)². For Z ≠ 0 the rule succeeds when both are correct. Its accuracy is (2/3)(17/18) + (1/3)(4/9) = 7/9. This illustrative rule was derived after enumeration and is outside the five fixed controls.

**A different failure.** Keeping only Z = X preserves a uniform target distribution in the pure agreement case. A constant rule stays at one-third, yet copying X is perfect. Checking aggregate label balance alone misses that dependence.

## Coverage of the fixed grid

| Features | Settings above 1/3 | Highest ceiling |
|---|---|---|
{chr(10).join(view_table)}

Adding batch to X and Y increased the ceiling in {info['batch_raises_bound']} settings. The joint ceiling was perfect in {info['joint_perfect']}. All {info['settings']} normalized distributions were distinct. This grid deliberately includes extreme inputs, including settings retaining only one target category. One-third is a reference for the balanced design. Under selection the no-feature ceiling is the appropriate majority baseline. The full-input positive control was perfect by construction.

## Calculation and checks

For every visible feature tuple g and target c, sum retained cell weights to obtain w(g,c). The exact ceiling is the sum over g of max over c of w(g,c), divided by total retained weight. A fixed rule must choose one category for each g. A majority lookup in each group attains the ceiling. Randomizing the answer within a group cannot improve expected accuracy. The lookup assumes knowledge of the distribution.

For integer strengths A = 20a, H = 20b and D = 20d, the cell weight is

```text
(20 − A + 3A · 1[Z = T]) × (20 − H + 3H · 1[B = Z]) × (20 − D · 1[disfavoured]).
```

The unselected mass is {TOTAL:,}. The retained fraction is 1 − 2d/3 since both favoured conditions have probability one-third. These integers represent probability weights. They count neither subjects nor independent trials.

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
{PIN}
```

The digest checks consistency of the included plan. It supplies no independent timestamp. The synthetic batch channel represents systematic grouping. It omits finite random batch collisions, trial order, neighbouring prompts, wording and other side information. The analysis assumes an isolated row and exactly the named features. It gives no estimate of real-world leakage prevalence, reader behaviour, comprehension or attribution of an actual decision. Audit the joint view and the retention process before interpreting a masked test.
"""


if __name__ == "__main__":
    if sys.argv[1:] not in ([], ["--markdown"], ["--csv"]):
        raise SystemExit("Usage: python3 stress.py [--csv | --markdown]")
    result = run()
    if sys.argv[1:]:
        render = csv_export if sys.argv[1] == "--csv" else report
        sys.stdout.buffer.write(render(result).encode("utf-8"))
    else:
        print(json.dumps(result, indent=2, sort_keys=True))
