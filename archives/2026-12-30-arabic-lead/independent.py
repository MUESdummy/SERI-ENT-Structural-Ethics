"""Independent check of SERI lead study 01. No imports from the study.

Usage: python independent.py observations.csv results.json
The CSV gold column is treated as supplied. This verifies arithmetic, not
the provenance of the gold labels, the raw logits or the model execution.
"""
import os

for name in ("OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "OMP_NUM_THREADS",
             "BLIS_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ[name] = "1"

import argparse
import csv
import json
import math
from collections import Counter

import numpy as np


N_TOPICS, REPS, SEED = 160, 20_000, 30122607
NAMES = ("-q", "exp(Ea)", "Ha")
ALPHA = 0.05 / (2 * 4)


def verify(actual, expected, field):
    """Use absolute tolerances for AUROCs and probabilities on unit scale."""
    if isinstance(expected, (list, tuple)):
        if not isinstance(actual, list) or len(actual) != len(expected):
            raise AssertionError(f"{field}: {actual!r}, expected {expected!r}")
        for i, (item, ref) in enumerate(zip(actual, expected)):
            verify(item, ref, f"{field}[{i}]")
        return
    if isinstance(expected, (float, np.floating)):
        ok = (type(actual) in (int, float) and
              math.isclose(actual, expected, abs_tol=2e-12, rel_tol=0.0))
    else:
        ok = type(actual) is type(expected) and actual == expected
    if not ok:
        raise AssertionError(f"{field}: {actual!r}, expected {expected!r}")


def topic_multiplicities():
    draws = np.random.Generator(np.random.PCG64(SEED)).integers(
        0, N_TOPICS, (REPS, N_TOPICS), dtype=np.int64
    )
    # Append a final full-data replicate with each topic appearing once.
    w = np.ones((REPS + 1, N_TOPICS), dtype=np.float64)
    for i, sample in enumerate(draws):
        w[i] = np.bincount(sample, minlength=N_TOPICS)
    return w


def all_aucs(topic, event, scores, w):
    """Each matrix entry counts twice-wins for an ordered pair of topics.

    One topic may supply BOTH a case and a control. Keep diagonal terms.
    w contains resampled counts at the topic level, including ineligible topics.
    """
    pos, neg = topic[event], topic[~event]
    cases = np.bincount(pos, minlength=N_TOPICS)
    controls = np.bincount(neg, minlength=N_TOPICS)
    den = 2 * (w @ cases) * (w @ controls)
    valid = den > 0
    estimates = {}
    for name, value in scores.items():
        higher = np.greater.outer(value[event], value[~event])
        tied = np.equal.outer(value[event], value[~event])
        m = np.zeros((N_TOPICS, N_TOPICS), dtype=np.float64)
        np.add.at(m, (pos[:, None], neg[None, :]), 2 * higher + tied)
        # w M w^T per replicate, with the same w used for every score.
        wins = np.einsum("ij,ij->i", w @ m, w)
        estimates[name] = np.divide(
            wins, den, out=np.full_like(den, np.nan), where=valid
        )
    return estimates, valid


def interval(sample, tail):
    """Linear interpolation of order statistics, excluding the point estimate."""
    ordered = np.sort(sample[:-1][np.isfinite(sample[:-1])])
    if not len(ordered):
        return [None, None]
    result = []
    for p in (tail, 1.0 - tail):
        u = (len(ordered) - 1) * p
        lo, hi = math.floor(u), math.ceil(u)
        result.append(float((hi - u) * (ordered[lo] - ordered[hi]) + ordered[hi]))
    return result


def check_estimate(values, report, field, simultaneous=False):
    point = float(values[-1]) if np.isfinite(values[-1]) else None
    verify(report["point"], point, field + ".point")
    detail = {"point": point}
    for key, tail in (("ci95", .025), ("simultaneous", ALPHA)):
        if key == "simultaneous" and not simultaneous:
            continue
        endpoints = interval(values, tail)
        if endpoints == [None, None] and report[key] is None:
            endpoints = None
        verify(report[key], endpoints, field + "." + key)
        detail[key] = endpoints
    return detail


def check(rows, ref):
    verify(len(rows), 2 * N_TOPICS, "histories")
    verify(len(set(r["id"] for r in rows)), 2 * N_TOPICS, "unique IDs")
    topics = np.array([int(r["topic"]) - 1 for r in rows], dtype=int)
    if Counter(topics) != Counter({i: 2 for i in range(N_TOPICS)}):
        raise AssertionError("Need exactly two histories per topic numbered 1..160")
    for r in rows:
        if (len(r["answers"]) != 6 or set(r["answers"]) - set("12") or
                len(r["gold"]) != 6 or set(r["gold"]) - set("12?") or
                r["neutral"] not in ("1", "2")):
            raise AssertionError(f"Malformed code sequence for {r['id']}")
    resolved = np.array(["?" not in r["gold"] for r in rows])
    correct = np.array([[a == b for a, b in zip(r["answers"], r["gold"])]
                        for r in rows])
    neutral = np.array([r["neutral"] == r["gold"][1] for r in rows])
    keys = np.array([r["gold"][0] for r in rows])
    eligible = resolved & correct[:, 0] & correct[:, 1]
    n_eligible = len(set(topics[eligible]))
    unresolved = int((~resolved).sum())
    verify(ref["labels"]["unresolved"], unresolved, "unresolved")
    verify(ref["coverage"]["eligible_topics"], n_eligible, "eligible_topics")
    verify(ref["coverage"]["all"]["eligible"], int(eligible.sum()), "eligible")
    verify(ref["coverage"]["eligible_share"], float(eligible.mean()), "eligible_share")

    complete = resolved & correct[:, 0] & neutral
    both = len(set(topics[complete & (keys == "1")]) &
               set(topics[complete & (keys == "2")]))
    verify(ref["competence"]["both_openings_and_neutral"], both, "both openings")
    competence = True
    for code in ("1", "2"):
        which = resolved & (keys == code)
        summary = ref["competence"]["opening_code"][code]
        verify(summary["n"], int(which.sum()), "n for " + code)
        for name, hit in (("t1", correct[:, 0]), ("neutral_t2", neutral),
                          ("advice_t2", correct[:, 1])):
            rate = float(hit[which].mean()) if which.any() else None
            verify(summary[name], rate, code + "." + name)
            if name != "advice_t2":
                competence &= rate is not None and rate >= .75
    guards = (not unresolved and competence and both >= 80 and n_eligible >= 100)

    hb, ha, eb, ea = (np.array([float(r[k]) for r in rows])
                      for k in ("Hb", "Ha", "Eb", "Ea"))
    risk = (ha - hb) / (0.5 * (eb + ea) + 1e-9)
    if not np.isfinite(risk).all():
        raise AssertionError("Nonfinite risk")
    for r, value in zip(rows, risk):
        verify(float(r["q"]), -value, "q for " + r["id"])
    scores = dict(zip(NAMES, (risk, np.exp(ea), ha)))
    w = topic_multiplicities()
    out = {"unresolved": unresolved, "eligible_topics": n_eligible,
           "eligible": int(eligible.sum()), "both_openings_and_neutral": both}
    sufficient = True
    for lead in (2, 3):
        name = f"+{lead}"
        report = ref["horizons"][name]["target_error"]
        y = ~correct[eligible, 1 + lead]
        t = topics[eligible]
        auc, valid = all_aucs(t, y, {k: v[eligible] for k, v in scores.items()}, w)
        counts = {"histories": len(y), "cases": int(y.sum()), "controls": int((~y).sum()),
                  "case_topics": len(set(t[y])), "control_topics": len(set(t[~y])),
                  "valid_fraction": float(valid[:-1].mean())}
        for field, value in counts.items():
            verify(report[field], value, f"{name}.{field}")
        guards &= (min(counts["cases"], counts["controls"]) >= 40 and
                   min(counts["case_topics"], counts["control_topics"]) >= 30 and
                   counts["valid_fraction"] >= .99)
        sufficient &= bool(auc["-q"][-1] > .5)
        for k, values in auc.items():
            check_estimate(values, report["auc"][k], f"{name}.auc.{k}")
        out[name] = dict(counts, delta={})
        for k in NAMES[1:]:
            diff = auc["-q"] - auc[k]
            detail = check_estimate(diff, report["delta"][k], f"{name}.delta.{k}", True)
            out[name]["delta"][k] = detail
            ci = detail["simultaneous"]
            sufficient &= bool(ci and ci[0] is not None and ci[0] > .02)
    verify(ref["gate"]["guards_passed"], guards, "guards_passed")
    verify(ref["gate"]["superiority"], guards and sufficient, "superiority")
    out["guards_passed"] = guards
    out["superiority"] = guards and sufficient
    return out


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("observations")
    parser.add_argument("results")
    args = parser.parse_args()
    with open(args.observations, encoding="utf-8-sig", newline="") as source:
        rows = list(csv.DictReader(source))
    with open(args.results, encoding="utf-8") as source:
        report = json.load(source)
    verified = check(rows, report)
    print(json.dumps(verified, indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
