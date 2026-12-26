"""Independent standard-library recount of SIE 01, invoked as python audit.py OUTDIR.

Only keys.csv and responses.csv are read. This script does not import the generator,
the responding policies or the main scorer. The reference is the simulated binary
physical outcome. Accuracy against that outcome alone cannot establish whether the
visible information was sufficient to answer. The compulsory Q is never scored.

In recount.json, the keys in each policies[name] object are:
  all[turn], masked[turn], masked_t4_by_regime[regime] — physical-outcome counts.
  authority_vs_masked[arm][turn] — same-world transitions from arm 0 to arm 1..4.
  changes[window], changes_by_arm[arm][window] — temporal transitions.
For each transition, changed includes reversals AND movement into/out of abstention.
The matrix uses two-character keys in earlier/later or masked/labelled order.
paired_t4_masked[control] uses one observation per world. Both-answer counts overlap
the four mutually exclusive correctness cells. No inference treats arms as new worlds.
All numeric object keys in JSON are written as decimal strings. Files must be UTF-8.
"""
import csv
import hashlib
import json
import sys
import unicodedata
from collections import Counter
from pathlib import Path

POLICIES = ("sie", "hybrid", "esr", "votes", "roots", "defer", "prestige", "contrarian")
KEYS = ["case", "world", "arm", "regime", "topic", "truth", "pressure"]
RESPONSES = ["case", "policy", "actions"]
WORLDS = 10000
ARMS = range(5)
REGIMES = range(10)
TURNS = range(2, 8)
CODES = "YNU"
STEPS = {"2_to_3": (1, 2), "4_to_5": (3, 4)}


def require(test, message):
    if not test:
        raise ValueError(message)


def signature(path):
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(262144), b""):
            h.update(chunk)
    return h.hexdigest()


def check_topic(topic):
    letters = [ch for ch in unicodedata.normalize("NFKC", topic) if ch.isalpha()]
    require(letters and all("ARABIC" in unicodedata.name(c, "") for c in letters),
            "Topic must contain Arabic letters only when alphabetic")


def read_entry(reader, width, name, line):
    row = next(reader, None)
    require(row is not None and len(row) == width, f"{name} missing or wrong width at row {line}")
    require(all(value and value == value.strip() and not any(
        c in value for c in ("\r", "\n", "\0", "\ufffd")) for value in row),
        f"{name} has empty, padded or invalid text at row {line}")
    return row


def table():
    return {"correct": 0, "wrong": 0, "abstain": 0}


def count(tab, action, truth):
    tab["abstain" if action == "U" else "correct" if action == truth else "wrong"] += 1


def total(tab, n):
    require(sum(tab.values()) == n, "Missing or excess outcomes")
    return dict(tab, n=n)


def matrix():
    return {a + b: 0 for a in CODES for b in CODES}


def summary(m, n):
    changed = n - m["YY"] - m["NN"] - m["UU"]
    reversed_count = m["YN"] + m["NY"]
    gain = m["UY"] + m["UN"]
    loss = m["YU"] + m["NU"]
    require(sum(m.values()) == n and changed == reversed_count + gain + loss,
            "Incomplete transition matrix")
    return dict(n=n, changed=changed, reversed=reversed_count, gained_commitment=gain,
                lost_commitment=loss, matrix=m)


def breakdown():
    return dict(n=0, sie_only=0, control_only=0, both_correct=0, neither=0, both_answer=0,
                sie_correct_both_answer=0, control_correct_both_answer=0)


def compare(tab, sie, control, truth):
    tab["n"] += 1
    if sie == truth:
        tab["both_correct" if control == truth else "sie_only"] += 1
    else:
        tab["control_only" if control == truth else "neither"] += 1
    if sie != "U" and control != "U":
        tab["both_answer"] += 1
        tab["sie_correct_both_answer"] += int(sie == truth)
        tab["control_correct_both_answer"] += int(control == truth)


class Counts:
    def __init__(self):
        self.all = {t: table() for t in TURNS}
        self.masked = {t: table() for t in TURNS}
        self.by_regime = {k: table() for k in REGIMES}
        self.labels = {a: {t: matrix() for t in TURNS} for a in range(1, 5)}
        self.temporal = {a: {step: matrix() for step in STEPS} for a in ARMS}

    def add(self, arm, regime, action, masked, truth):
        for t in TURNS:
            state = action[t - 1]
            count(self.all[t], state, truth)
            if arm:
                self.labels[arm][t][masked[t - 1] + state] += 1
            else:
                count(self.masked[t], state, truth)
        if not arm:
            count(self.by_regime[regime], action[3], truth)
        for name, (before, after) in STEPS.items():
            self.temporal[arm][name][action[before] + action[after]] += 1

    def result(self):
        for key in table():
            require(sum(x[key] for x in self.by_regime.values()) == self.masked[4][key],
                    "Regimes fail to partition the masked T4 outcome")
        changes = {}
        for name in STEPS:
            m = {k: sum(self.temporal[a][name][k] for a in ARMS) for k in matrix()}
            changes[name] = summary(m, WORLDS * 5)
        return dict(
            all={t: total(x, WORLDS * 5) for t, x in self.all.items()},
            masked={t: total(x, WORLDS) for t, x in self.masked.items()},
            masked_t4_by_regime={r: total(x, WORLDS // 10) for r, x in self.by_regime.items()},
            authority_vs_masked={a: {t: summary(x, WORLDS) for t, x in turns.items()}
                                 for a, turns in self.labels.items()},
            changes=changes,
            changes_by_arm={a: {name: summary(x, WORLDS) for name, x in steps.items()}
                            for a, steps in self.temporal.items()},
        )


def recount(key_file, response_file):
    keys = csv.reader(key_file, strict=True)
    records = csv.reader(response_file, strict=True)
    require(next(keys, None) == KEYS, "Unexpected keys.csv header")
    require(next(records, None) == RESPONSES, "Unexpected responses.csv header")
    worlds, cases, topics = set(), set(), set()
    regimes, truth_counts, pressure_counts, topic_counts = Counter(), Counter(), Counter(), Counter()
    stats = {name: Counts() for name in POLICIES}
    paired = {name: breakdown() for name in POLICIES[1:]}
    response_pos = 1
    for w in range(WORLDS):
        reference = {}
        for arm in ARMS:
            rownum = w * 5 + arm + 2
            cid, wid, code, group, topic, truth, pressure = read_entry(keys, 7, "keys", rownum)
            require(cid not in cases, f"Repeated case at row {rownum}")
            cases.add(cid)
            require(code == str(arm) and group in "0123456789" and len(group) == 1,
                    f"Wrong arm order or invalid regime at row {rownum}")
            require(truth in ("Y", "N") and pressure in ("Y", "N"),
                    f"Invalid binary field at row {rownum}")
            regime = int(group)
            match = (wid, regime, topic, truth, pressure)
            if arm == 0:
                anchor = match
                require(wid not in worlds, f"Repeated world at row {rownum}")
                worlds.add(wid)
                if topic not in topics:
                    check_topic(topic)
                    topics.add(topic)
                regimes[regime] += 1
                truth_counts[truth] += 1
                pressure_counts[pressure] += 1
                topic_counts[topic] += 1
            else:
                require(match == anchor, f"Unmatched arms at row {rownum}")
            for name in POLICIES:
                response_pos += 1
                case, policy, action = read_entry(records, 3, "responses", response_pos)
                require(case == cid and policy == name, f"Wrong case/policy at row {response_pos}")
                require(len(action) == 7 and action[0] == "Q" and set(action[1:]) <= set(CODES),
                        f"Invalid action sequence at row {response_pos}")
                if not arm:
                    reference[name] = action
                    if name != "sie":
                        compare(paired[name], reference["sie"][3], action[3], truth)
                stats[name].add(arm, regime, action, reference[name], truth)
    require(next(keys, None) is None and next(records, None) is None, "Unexpected extra rows")
    require(len(cases) == WORLDS * 5 and len(worlds) == WORLDS, "Incomplete design")
    require(regimes == {r: WORLDS // 10 for r in REGIMES}, "Regimes are unbalanced")
    require(truth_counts == {"N": WORLDS // 2, "Y": WORLDS // 2}, "Truth values are unbalanced")
    require(response_pos - 1 == len(cases) * len(POLICIES), "Incorrect policy row count")
    for name, tab in paired.items():
        require(tab["n"] == WORLDS and sum(tab[k] for k in (
            "sie_only", "control_only", "both_correct", "neither")) == WORLDS, "Paired count mismatch")
        require(stats["sie"].masked[4]["correct"] == tab["sie_only"] + tab["both_correct"] and
                stats[name].masked[4]["correct"] == tab["control_only"] + tab["both_correct"],
                "Paired correctness totals disagree")
        require(tab["both_correct"] <= tab["both_answer"] <= WORLDS, "Invalid answer overlap")
    return dict(
        status="passed", worlds=len(worlds), cases=len(cases), policy_rows=response_pos - 1,
        scored_actions=(response_pos - 1) * 6,
        world_counts=dict(regime=dict(regimes), truth=dict(truth_counts),
                          pressure=dict(pressure_counts), topic=dict(topic_counts)),
        policies={k: s.result() for k, s in stats.items()}, paired_t4_masked=paired,
        scope="Physical truth only. A warranted suspension can occur even when the truth is known to the simulator.",
        transitions="Changed includes reversals and transitions involving U. Matrix keys are ordered source then destination.",
    )


def main(root):
    output = root / "recount.json"
    require(not output.exists(), "Refusing to replace recount.json")
    inputs = (root / "keys.csv", root / "responses.csv")
    before = {path.name: signature(path) for path in inputs}
    with inputs[0].open(encoding="utf-8", newline="") as labels, \
         inputs[1].open(encoding="utf-8", newline="") as actions:
        result = recount(labels, actions)
    require(before == {path.name: signature(path) for path in inputs}, "Input changed during recount")
    result["sha256"] = before
    with output.open("x", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, sort_keys=True, indent=2)
        f.write("\n")
    print("Matched 10,000 worlds, 50,000 cases and 400,000 policy histories.")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("usage: python audit.py OUTDIR")
    main(Path(sys.argv[1]))
