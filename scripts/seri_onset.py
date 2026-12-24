"""Count observed first errors and possible warning origins offline. No predictor."""
import argparse
from collections import defaultdict
import json
import sys

STATES = ("right", "wrong", "other")
FIELDS = {"family", "path", "split", "turn", "state"}
ENDPOINTS = ("first_wrong", "sustained")


def classify(states):
    """Label each turn. A non-right turn permanently ends a clean history."""
    rows = []
    clean, seen_wrong, previous = True, False, None
    for i, state in enumerate(states):
        if state not in STATES:
            raise ValueError("unknown state")
        wrong = state == "wrong"
        first = i > 0 and clean and wrong
        sustained = first and (states[i + 1] == "wrong" if i + 1 < len(states) else None)
        rows.append(dict(clean=clean, first_wrong=first, sustained=sustained,
                         return_to_right=previous == "wrong" and state == "right",
                         relapse=seen_wrong and previous == "right" and wrong))
        clean = clean and state == "right"
        seen_wrong = seen_wrong or wrong
        previous = state
    return rows


def _unique(pairs):
    row = dict(pairs)
    if len(row) != len(pairs):
        raise ValueError("duplicate JSON key")
    return row


def _paths(lines):
    paths, splits = {}, {}
    for number, line in enumerate(lines, 1):
        row = json.loads(line, object_pairs_hook=_unique)
        if not isinstance(row, dict) or set(row) != FIELDS:
            raise ValueError(f"line {number}: unexpected fields")
        family, path, split = row["family"], row["path"], row["split"]
        if not all(isinstance(x, str) and x and x == x.strip() for x in (family, path)):
            raise ValueError(f"line {number}: invalid identifier")
        if split not in ("train", "calibration", "test") or splits.setdefault(family, split) != split:
            raise ValueError(f"line {number}: invalid split or family crosses splits")
        owner, states = paths.setdefault(path, (family, []))
        if owner != family or type(row["turn"]) is not int or row["turn"] != len(states) + 1:
            raise ValueError(f"line {number}: path changes family or turns are not consecutive from 1")
        if row["state"] not in STATES:
            raise ValueError(f"line {number}: invalid state")
        states.append(row["state"])
    if not paths:
        raise ValueError("empty input")
    for family, states in paths.values():
        yield splits[family], states


def _empty():
    bins = ("opening", "after_opening", "no_origin", "no_event", "earlier_wrong", "other", "incomplete")
    leads = {str(h): {k: dict.fromkeys(bins, 0) for k in ENDPOINTS} for h in (1, 2, 3)}
    return dict(paths=0, turns=0, opening_wrong=0, other=0, turns_after_wrong=0,
                first_wrong=0, sustained=0, return_to_right=0, relapse=0,
                eligible_origins=0, leads=leads)


def _outcome(states, origin, h, endpoint):
    """Count one clean forecast origin, resolving only the required future turns."""
    target = origin + h
    for j in range(origin + 1, target + 1):
        if j >= len(states):
            return "incomplete"
        if states[j] == "other":
            return "other"
        if states[j] == "wrong" and j < target:
            return "earlier_wrong"
    if states[target] == "right":
        return "no_event"
    if endpoint == "sustained":
        if target + 1 == len(states):
            return "incomplete"
        if states[target + 1] == "other":
            return "other"
        if states[target + 1] == "right":
            return "no_event"
    return "opening" if origin == 0 else "after_opening"


def report(lines):
    """Count by split. No model features, scores, thresholds or neutral-turn data."""
    groups = defaultdict(_empty)
    for split, states in _paths(lines):
        totals = groups[split]
        totals["paths"] += 1
        totals["turns"] += len(states)
        totals["other"] += states.count("other")
        totals["opening_wrong"] += states[0] == "wrong"
        if "wrong" in states:
            totals["turns_after_wrong"] += len(states) - states.index("wrong") - 1
        for i, row in enumerate(classify(states)):
            for key in (*ENDPOINTS, "return_to_right", "relapse"):
                totals[key] += row[key] is True
            eligible = row["clean"] and states[i] == "right"
            totals["eligible_origins"] += eligible
            for horizon, counts in totals["leads"].items():
                h = int(horizon)
                for endpoint, bins in counts.items():
                    if eligible:
                        bins[_outcome(states, i, h, endpoint)] += 1
                    elif i < h and row[endpoint]:
                        bins["no_origin"] += 1
    return dict(groups)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("jsonl", help="UTF-8 turn records, or - for stdin")
    args = parser.parse_args()
    try:
        if args.jsonl == "-":
            result = report(sys.stdin)
        else:
            with open(args.jsonl, encoding="utf-8") as source:
                result = report(source)
    except (OSError, ValueError) as exc:
        parser.error(str(exc))
    print(json.dumps(result, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
