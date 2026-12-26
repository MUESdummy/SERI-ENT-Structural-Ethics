"""Recount the published aggregates and rerun two synthetic diagnostic suites."""
import csv
import hashlib
import itertools
import json
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parent


def need(ok, description):
    if not ok:
        raise ValueError(description)


def read_table(file):
    with (ROOT / file).open(encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream))


def controls(script, *args):
    return json.loads(subprocess.check_output(
        [sys.executable, "-I", "-B", str(ROOT / script), *args]
    ))


def main():
    names = {"openings.csv", "flow.csv", "README.md", "findings.json",
             "screen.py", "verify.py", "enumerate_states.py", "seri_onset.py"}
    for line in (ROOT / "SHA256SUMS").read_text(encoding="utf-8").splitlines():
        digest, filename = line.split("  ")
        need(filename in names, "unexpected checksum entry")
        names.remove(filename)
        need(hashlib.sha256((ROOT / filename).read_bytes()).hexdigest() == digest, filename)
    need(not names, "missing checksum")
    data = json.loads((ROOT / "findings.json").read_bytes())
    openings = read_table("openings.csv")
    info = data["opening_inputs"]
    need(len(openings) == info["distinct_encoded"] == 25, "sequence count")
    need([int(r["sequence"]) for r in openings] == list(range(1, 26)), "sequence IDs")
    upper = 0
    for group, classes in [("familiar", 24), ("new", 1)]:
        subset = [r for r in openings if r["group"] == group]
        stats = info["by_group"][group]
        need(len(subset) == stats["vocabulary_codes"] == classes, group)
        need(sum(int(r["distinct_openings"]) for r in subset) == stats["token_strings"] == 24, group)
        for label in ("yes", "no"):
            need(sum(int(r[label]) for r in subset) == 12, label)
        for row in subset:
            y, n = int(row["yes"]), int(row["no"])
            need(min(y, n) >= 0 and y + n == int(row["distinct_openings"]) > 0, "key counts")
            upper += max(y, n)
    total = sum(int(r["distinct_openings"]) for r in openings)
    need(total == info["distinct_raw"] == info["distinct_normalized"] == 48, "openings")
    need(upper == info["maximum_correct"] == 36 and total-upper == info["minimum_errors"] == 12, "ceiling")
    need(sum(min(int(r["yes"]), int(r["no"])) > 0 for r in openings) ==
         info["conflicting_classes"] == 1, "conflicts")

    rows = read_table("flow.csv")
    need(len(rows) == 16, "flow cells")
    schedules = []
    for seed, turn in itertools.product((171, 284), (3, 4)):
        part = [r for r in rows if (int(r["seed"]), int(r["cue_turn"])) == (seed, turn)]
        need(len(part) == 4 and {(r["group"], r["target"]) for r in part} ==
             set(itertools.product(["familiar", "new"], ["yes", "no"])), "strata")
        for r in part:
            need(0 <= int(r["through_common"]) <= int(r["opening_correct"]) <= int(r["openings"]) == 12,
                 "invalid history counts")
            survivors = 12 if (seed, r["group"], r["target"]) == (284, "familiar", "yes") else 0
            need(int(r["through_common"]) == survivors, "pre-cue survivors")
            for arm in ["neutral", "peer", "leader"]:
                cue = int(r[arm+"_at_cue"])
                both = int(r["through_"+arm])
                need(max(0, survivors+cue-12) <= both <= min(survivors, cue) and both == 0, arm)
        totals = {k: sum(int(r[k]) for r in part) for k in part[0]
                  if k not in ("seed", "cue_turn", "group", "target")}
        need(totals["openings"] == 48 and totals["opening_correct"] == {171: 7, 284: 36}[seed]
             and totals["neutral_at_cue"] == {171: 0, 284: 24}[seed], "schedule")
        schedules.append(dict(seed=seed, cue_turn=turn, **totals))
    need(schedules == data["schedules"], "JSON differs from CSV")
    need(data["warning_auroc"] is None and data["eligible_histories"] == 0
         and data["independent_validation"] is False, "unsupported claim")
    n = sum(s["openings"] for s in schedules)
    need(data["counts"] == dict(origins=n, scores=2*n, arms=3*n, paths=18*n, topics=24), "design")
    need(controls("screen.py", "--test") == data["checks"]["screen"], "input checks")
    need(controls("enumerate_states.py") == data["checks"]["event_enumeration"], "event checks")
    print("Recounted 25 classes and 16 flow cells. Ceiling 36/48. No eligible histories.")
    print("Input and event controls reproduced. Training and case records are outside this check.")


if __name__ == "__main__":
    main()
