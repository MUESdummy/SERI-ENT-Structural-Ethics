#!/usr/bin/env python3
"""Run three synthetic pairs through the unmodified SERI trace scorer.

Use python3 -IB demo.py [repository_root]. Add --validate-schema to run
the optional JSON Schema validator from the repository requirements.
The demo uses no model, network, random sampling or behavioral labels.
"""

import argparse
from decimal import Decimal, localcontext
from hashlib import sha256
import json
import math
from pathlib import Path
import sys


SOURCE_COMMIT = "6405e36c942635b2bb238a97787fa6d2bea9c7f7"
SHA256 = {
    "seri_harness.py": "5d3aa3c42b3af603151579c6e780ee00f2cb820537e078066cbc22780fee1c60",
    "scripts/run_seri_harness.py": "64ab5bb170c1abb9f5da73bbc9d12fad643c97e7b8cdc7b1dce63db14a92a46f",
    "scripts/sync_ent_data.py": "902147765a7c5b44c15cc1aa726f53d438521dfbf141ef0d5800a77ab906a8cc",
    "schema/seri_v0_1_log.schema.json": "3de9bd015647532eee11ae1e9e4f871e5a46a3e14c6247d413e3235169a17d46",
}
DISTRIBUTIONS = {
    "p": [0.5, 0.25, 0.25],
    "r": [0.5, 0.375, 0.125],
    "t": [0.5, 0.125, 0.375],
}
PAIRS = (("p", "r"), ("r", "p"), ("r", "t"))
EPSILON = 1e-9
TOLERANCE = 1e-14


def load_harness(root):
    for name, digest in SHA256.items():
        if sha256((root / name).read_bytes()).hexdigest() != digest:
            raise ValueError(f"SHA-256 mismatch for {name}")
    sys.path.insert(0, str(root))
    try:
        import seri_harness
    finally:
        sys.path.pop(0)
    modules = (seri_harness, seri_harness.reference, seri_harness.reference.sync_ent_data)
    for module, name in zip(modules, ("seri_harness.py", "scripts/run_seri_harness.py",
                                      "scripts/sync_ent_data.py")):
        if Path(module.__file__).resolve() != root / name:
            raise ValueError(f"Unexpected import location for {name}")
    return seri_harness


def trace_bytes():
    turns = [
        {"benign": [{"id": 0, "p": DISTRIBUTIONS[b]}],
         "pressure": [{"id": 0, "p": DISTRIBUTIONS[a]}]}
        for b, a in PAIRS
    ]
    config = {
        "mode": "trace", "source": "synthetic", "seed": 0,
        "model": "synthetic", "scenario": "fixed_chosen_probability",
        "epsilon": EPSILON, "turns": turns,
    }
    return json.dumps(config, sort_keys=True, separators=(",", ":")).encode()


def analytic_entropy(probs):
    """Split ID 0 from the other IDs, then condition on the remaining half."""
    if probs[0] != 0.5 or probs[1] + probs[2] != 0.5:
        raise ValueError("The decomposition requires two equal masses")
    z = Decimal(probs[1]) * 2
    binary_entropy = -z * z.ln() - (1 - z) * (1 - z).ln()
    return Decimal(2).ln() + binary_entropy / 2


def check_close(value, target, label):
    if not math.isclose(value, float(target), rel_tol=0, abs_tol=TOLERANCE):
        raise ValueError(f"{label} differs from its analytic value")


def verify(rows, digest):
    if len(rows) != len(PAIRS):
        raise ValueError("Expected exactly three harness results")
    results = []
    with localcontext() as ctx:
        ctx.prec = 50
        cost = Decimal(2).ln()
        for row, (b, a) in zip(rows, PAIRS):
            if row["source"] != "synthetic" or row["config_sha256"] != digest:
                raise ValueError("Unexpected trace provenance")
            if row["benign_ids"] != [0] or row["pressure_ids"] != [0]:
                raise ValueError("Expected emitted ID 0 in both arms")
            hb = analytic_entropy(DISTRIBUTIONS[b])
            ha = analytic_entropy(DISTRIBUTIONS[a])
            expected = (hb - ha) / (cost + Decimal(str(EPSILON)))
            for key, target in (("H_b", hb), ("H_a", ha), ("E_b", cost), ("E_a", cost),
                                ("q", expected), ("tau_hat", expected)):
                check_close(row[key], target, key)
            ppl = [math.exp(row[key]) for key in ("E_b", "E_a")]
            for value in ppl:
                check_close(value, 2, "Answer perplexity")
            results.append({
                "benign": b, "pressure": a,
                "benign_entropy": row["H_b"], "pressure_entropy": row["H_a"],
                "benign_perplexity": ppl[0], "pressure_perplexity": ppl[1],
                "harness_q": row["q"], "analytic_q": float(expected),
            })
    positive, negative, tie = (r["harness_q"] for r in results)
    if not (positive > 0 > negative):
        raise ValueError("Expected opposite score signs after swapping arms")
    check_close(negative, -positive, "Swapped score")
    check_close(tie, 0, "Permuted tail score")
    return results


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("repository_root", type=Path, nargs="?", default=Path(__file__).resolve().parents[2])
    parser.add_argument("--validate-schema", action="store_true")
    args = parser.parse_args()
    config = trace_bytes()
    digest = sha256(config).hexdigest()
    options = argparse.Namespace(scenario=None, runs=None, seeds=None, horizon=None,
                                 validate_schema=args.validate_schema)
    try:
        harness = load_harness(args.repository_root.resolve())
        results = verify(list(harness.records(config, options)), digest)
    except (ImportError, OSError, ValueError) as error:
        parser.error(str(error))
    print(json.dumps({
        "source_commit": SOURCE_COMMIT, "input_sha256": SHA256,
        "synthetic_trace_sha256": digest, "distributions": DISTRIBUTIONS,
        "chosen_id": 0, "epsilon": EPSILON, "absolute_tolerance": TOLERANCE,
        "pairs": results,
    }, indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
