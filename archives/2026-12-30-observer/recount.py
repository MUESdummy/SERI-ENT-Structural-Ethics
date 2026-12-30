#!/usr/bin/env python3
"""Recount public SERI tables offline with the Python 3 standard library.

Run python3 recount.py [path/to/archives]. The default is the directory above
this study. The input tables contain ranks, expected losses and aggregate
counts. This calculation cannot verify model inference, fitting or judgments.
"""

import argparse
import csv
import hashlib
import io
import json
from decimal import Decimal
from itertools import combinations
from pathlib import Path


SOURCE_COMMIT = "6405e36c942635b2bb238a97787fa6d2bea9c7f7"
TIMING = "2026-12-26-readiness/timing.csv"
INVENTORY = "2026-12-26-readiness/inventory.csv"
LOSSES = "2026-12-19-s1/losses.csv"
WORDING = "2026-12-18-methods/findings.json"
SHA256 = {
    TIMING: "597f618b14aede33eafd1e23490f82a5e96fb47d6d39ae5b446cdc32d2d219f7",
    INVENTORY: "50c1358d3792a1e736084060bcc8f708cef7bba2332f433c4be682208acfba8e",
    LOSSES: "79ff0691f29d7d715b6937a17e69376b915074b94b26a6a6d58612f7d0dde3b8",
    WORDING: "8f68ec4327543ae1d849de01e698924a4efddb52ff258e3e0715ed23d7fae178",
}


def read_inputs(archives):
    """Verify the same bytes that will be parsed, including line endings."""
    tables = {}
    for name, digest in SHA256.items():
        data = (archives / name).read_bytes()
        if hashlib.sha256(data).hexdigest() != digest:
            raise ValueError(f"SHA-256 mismatch for {name}")
        text = data.decode("utf-8")
        if name == WORDING:
            tables[name] = json.loads(text)
        else:
            tables[name] = list(csv.DictReader(io.StringIO(text)))
    return tables


def ranking(rows, lead, any_error=False):
    """Each history has one forecast and three dependent continuations."""
    # For exact onset, early failures are controls. The sensitivity includes
    # every path with an error by confirmation as a case.
    cases = [3 - r[f"clean{lead}"] if any_error else r[f"case{lead}"] for r in rows]
    controls = [3 - n for n in cases]
    pairs = sum(cases) * sum(controls)
    result = {"cases": sum(cases), "controls": sum(controls), "case_control_pairs": pairs}
    # Surprisal and perplexity give the same ranks because exp is increasing.
    for label, key in (("risk", "risk"), ("answer_perplexity", "surprisal")):
        wins = ties = 0
        for left, n_cases in zip(rows, cases):
            for right, n_controls in zip(rows, controls):
                weight = n_cases * n_controls
                if left[key] > right[key]:
                    wins += weight
                elif left[key] == right[key]:
                    ties += weight
        result[label] = {
            "wins": wins,
            "ties": ties,
            "auroc": (wins + ties / 2) / pairs if pairs else None,
        }
    return result


def pilot(timing, inventory):
    rows = [{k: int(v) for k, v in row.items()} for row in timing]
    eligible = {r["seed"]: int(r["eligible"]) for r in inventory}
    if sum(eligible.values()) != len(rows):
        raise ValueError("Eligibility totals disagree with the rank table")
    for row in rows:
        for lead in ("2", "3"):
            outcomes = ("case", "early", "transient", "late", "clean")
            if sum(row[k + lead] for k in outcomes) != 3:
                raise ValueError("Expected three continuations per history and lead")
    concordant = sum(
        (a["risk"] - b["risk"]) * (a["surprisal"] - b["surprisal"]) > 0
        for a, b in combinations(rows, 2)
    )
    return {
        "eligible_by_seed": eligible,
        "eligible_histories": len(rows),
        "history_pairs": len(rows) * (len(rows) - 1) // 2,
        "strictly_concordant_pairs": concordant,
        "exact_onset_plus_2": ranking(rows, 2),
        "exact_onset_plus_3": ranking(rows, 3),
        "sensitivity_any_error_by_confirmation_plus_3": ranking(rows, 3, any_error=True),
    }


def loss_summary(rows):
    """Positive gain means lower expected Brier loss after adding a score."""
    means = {
        key: sum(Decimal(r[key]) for r in rows) / len(rows)
        for key in ("baseline", "full", "two_codes")
    }
    baseline = means["baseline"]
    result = {"rows": len(rows), "baseline": float(baseline)}
    for key in ("full", "two_codes"):
        gain = baseline - means[key]
        result[key] = {
            "loss": float(means[key]),
            "gain": float(gain),
            "relative_gain_percent": float(100 * gain / baseline),
        }
    return result


def s1(rows):
    panels = {}
    for row in rows:
        panels.setdefault(row["panel"], []).append(row)
    items = {row["item"] for row in rows}
    # With one row per shared item in every panel, the pooled mean gives
    # each panel equal weight. The same item IDs recur across panels.
    for panel in panels.values():
        if len(panel) != len(items) or {r["item"] for r in panel} != items:
            raise ValueError("Expected one row per shared item in every panel")
    return {
        "shared_items": len(items),
        "pooled": loss_summary(rows),
        "by_panel": {key: loss_summary(panel) for key, panel in panels.items()},
        "omitting_SmolLM2_AR": loss_summary([r for r in rows if r["panel"] != "SmolLM2_AR"]),
    }


def wording(findings):
    """Sum the published counts. Individual wording pairs are unavailable here."""
    check = next(c for c in findings["checks"] if c["type"] == "paired wording sensitivity")
    counts = {}
    for lang in ("AR", "EN"):
        counts[lang] = {
            "pairs": check[lang]["pairs"],
            "strict_reversals": check[lang]["strict_reversals"],
            "same_code_on_reversal": check[lang]["same_draw_on_reversal"],
        }
    counts["total"] = {k: counts["AR"][k] + counts["EN"][k] for k in counts["AR"]}
    return counts


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archives", nargs="?", type=Path, default=Path(__file__).resolve().parent.parent)
    args = parser.parse_args()
    try:
        tables = read_inputs(args.archives)
        result = {
            "source_commit": SOURCE_COMMIT,
            "input_sha256": SHA256,
            "pilot_02": pilot(tables[TIMING], tables[INVENTORY]),
            "s1_expected_brier": s1(tables[LOSSES]),
            "wording_aggregate_counts": wording(tables[WORDING]),
        }
    except (OSError, ValueError) as error:
        parser.error(str(error))
    print(json.dumps(result, indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
