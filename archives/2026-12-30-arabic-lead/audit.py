"""Independent case-control recount. python3 -IB audit.py observations.csv

Turns are numbered from 1. Only fully labelled histories correct through
turn 2 enter the origin. The first-onset risk set additionally removes
intervening errors. Within-topic comparisons pool pairs, not topic AUCs.
This script neither fits models nor selects thresholds or subgroups.
"""
import argparse
import csv
import json
import math
import re
from collections import Counter
from itertools import product

SCORES = ("-q", "exp(Ea)", "Ha", "Ha-Hb", "conditional_H")


def read_table(source):
    seen = set()
    for r in csv.DictReader(source):
        key = r["id"]
        if not key or key in seen or not r["topic"] or not r["domain"]:
            raise ValueError(f"Missing identifiers or repeated id {key!r}")
        seen.add(key)
        answers, gold = r["answers"], r["gold"]
        if not (re.fullmatch("[12]{6}", answers) and re.fullmatch("[12?]{6}", gold)
                and r["neutral"] in ("1", "2")):
            raise ValueError(f"Malformed code at {key}")
        hb, ha, eb, ea, q, ch = (float(r[k]) for k in
                                 ("Hb", "Ha", "Eb", "Ea", "q", "conditional_H"))
        if not all(map(math.isfinite, (hb, ha, eb, ea, q, ch))) or min(hb,ha,eb,ea,ch) < 0:
            raise ValueError(f"Invalid numeric input at {key}")
        reference = (hb - ha) / ((eb + ea) / 2 + 1e-9)
        if not math.isclose(q, reference, abs_tol=1e-11, rel_tol=1e-10):
            raise ValueError(f"Wrong q at {key}")
        errors = {i for i, (a,g) in enumerate(zip(answers,gold), 1) if g != a}
        first = None if "?" in gold else min(errors, default=7)
        # Validate q independently. Count ranks on the stored unrounded q.
        scores = (-q, math.exp(ea), ha, ha - hb, ch)
        yield r["domain"], r["topic"], first, errors, scores


def comparison(sample, turn, detailed):
    cases = [r for r in sample if turn in r[3]]
    controls = [r for r in sample if turn not in r[3]]
    counts = [{"pairs": 0, "wins": Counter(), "ties": Counter()} for _ in range(2)]
    informative = set()
    for c, k in product(cases, controls):
        same = c[:2] == k[:2]
        if same:
            informative.add(c[:2])
        for bucket in counts[:1 + int(same)]:
            bucket["pairs"] += 1
            for name, x, y in zip(SCORES, c[4], k[4]):
                if x > y:
                    bucket["wins"][name] += 1
                elif x == y:
                    bucket["ties"][name] += 1
    result = {"cases": len(cases), "controls": len(controls),
              "discordant_topics": len(informative)}
    for label, data in zip(("pooled", "within_topic"), counts):
        n = data["pairs"]
        block = result[label] = {"pairs": n}
        for s in SCORES:
            w, t = data["wins"][s], data["ties"][s]
            auc = (2*w+t)/(2*n) if n else None
            block[s] = {"wins": w, "ties": t, "auc": auc} if detailed else auc
    return result


def review(rows, detailed):
    origin = [r for r in rows if r[2] is not None and r[2] > 2]
    first = Counter(r[2] for r in rows)
    info = {"histories": len(rows), "unresolved": first[None], "eligible": len(origin),
            "first_error_by_turn": {str(i): first[i] for i in range(1,7)},
            "correct_through_6": first[7]}
    for horizon, turn in [("+2",4), ("+3",5)]:
        risk = [r for r in origin if r[2] >= turn]
        info[horizon] = {
            "target_error": comparison(origin, turn, detailed),
            "first_error": comparison(risk, turn, detailed),
            "earlier_after_origin": len(origin)-len(risk),
            "target_error_with_earlier_miss": sum(turn in r[3] and r[2]<turn for r in origin),
            "onset_wrong_again_next_turn": sum(r[2]==turn and turn+1 in r[3] for r in risk)}
    return info


def audit(source):
    rows = list(read_table(source))
    if not rows:
        raise ValueError("No data rows")
    return {"all": review(rows, True),
            "domains": {k: review([r for r in rows if r[0]==k], False)
                        for k in sorted({r[0] for r in rows})}}


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("observations")
    with open(ap.parse_args().observations, newline="", encoding="utf-8-sig") as f:
        print(json.dumps(audit(f), ensure_ascii=False, allow_nan=False,
                         separators=(",", ":")))
