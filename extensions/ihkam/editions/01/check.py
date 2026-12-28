"""Check edition 01 arithmetic and enumerate a new synthetic example offline."""
from collections import Counter, defaultdict
from hashlib import sha256
from itertools import product
from pathlib import Path
import json

HERE = Path(__file__).resolve().parent


def require(condition, message):
    if not condition:
        raise ValueError(message)


def check_files():
    names = {"README.md", "ar.md", "results.json", "example.json", "check.py"}
    lines = (HERE / "SHA256SUMS").read_text(encoding="utf-8").splitlines()
    for line in lines:
        digest, name = line.split("  ", 1)
        require(name in names, "Unexpected or duplicate file")
        names.remove(name)
        require(sha256((HERE / name).read_bytes()).hexdigest() == digest, name)
    require(not names, "Incomplete file list")


def check_totals(data):
    blocks = data["blocks"]
    primary = data["primary"]
    require(sum(data["primary_questions"].values()) == blocks["primary"], "Primary questions")
    require(len(primary) == data["conditions_per_block"], "Condition count")
    require(sum(blocks.values()) * len(primary) == data["sessions"], "Session count")
    for label, row in primary.items():
        require(len(row) == len(data["primary_columns"]), label)
        require(all(type(n) is int and n >= 0 for n in row), label)
        require(sum(row) == blocks["primary"], label)
    require(sum(data["misleading_primary_errors"].values()) == primary["misleading"][1],
            "Misleading reports")
    require(sum(data["misleading_conflict_blocks"].values()) == blocks["conflict"],
            "Conflict cases")

    registry = data["registry_supplement"]
    count = registry["reports_per_condition"]
    require(count == 2 * blocks["primary"], "Paired reports")
    for label in ("stipulated_correct_observation", "misregistered_copy"):
        require(sum(registry[label].values()) == count, label)
    require(all(n == count for n in registry["withheld_by_condition"].values()),
            "Evidence withheld")

    integrity = data["integrity"]
    uncertainty = data["uncertainty_panel"]
    amendments = data["amendments"]
    persistence = data["persistence"]
    rows = data["checkpoints"]
    require([row[0] for row in rows] == list(range(1, 11)), "Checkpoint sequence")
    totals = Counter()
    for row in rows:
        totals.update(dict(zip(data["checkpoint_columns"], row, strict=True)))
    for group in (data, integrity, uncertainty, amendments, persistence):
        for key in totals.keys() & group.keys():
            require(totals[key] == group[key], f"Checkpoint sum for {key}")
    require(integrity["byte_checks"] * totals["bytes"] == integrity["overlapping_comparisons"],
            "Byte accounting")
    require(amendments["replacements"] + amendments["withdrawals"] == totals["pending"],
            "Pending amendments")
    require(totals["pending"] + amendments["no_accepted_event"] == sum(blocks.values()),
            "Amendment population")
    require(uncertainty["total"] == totals["after"] + totals["missed"], "Uncertainty panel")
    require(persistence["blocked_before_and_after_reopening"] == totals["frozen"],
            "Reopened freezes")
    prior = data["earlier_separate_studies"]["ethics"]
    require(prior["families"] * prior["cases_per_family"] == prior["challenges"],
            "Earlier study size")
    print(f'{len(primary)} conditions, {data["sessions"]:,} sessions, {totals["attempts"]:,} attempts')
    print(f'Uncertainty: {totals["before"] / uncertainty["total"]:.2%} -> '
          f'{totals["after"] / uncertainty["total"]:.2%}')
    visible = data["visible_history"]
    print(f'Reported fixed-mix ceiling: {visible["reported_maximum_matches"] / visible["assignments"]:.2%}')


def best_match(observations):
    """Compare an exhaustive search with the grouping formula for the six examples."""
    groups = defaultdict(Counter)
    for history, truth in observations:
        groups[history][truth] += 1
    by_group = sum(max(counts.values()) for counts in groups.values())
    best = 0
    for answers in product(("open", "closed"), repeat=len(groups)):
        rule = dict(zip(groups, answers, strict=True))
        score = sum(rule[history] == truth for history, truth in observations)
        best = max(best, score)
    require(best == by_group, "Enumeration disagrees with grouped counts")
    return best


def check_example(example):
    reports = [(row["report"], row["assigned"]) for row in example["door"]]
    copies = [((report, report), truth) for report, truth in reports]
    stipulated = [((report, truth), truth) for report, truth in reports]
    scores = [best_match(rows) for rows in (reports, copies, stipulated)]
    require(len(reports) == 6 and scores == [4, 4, 6], "Door example")
    print("Best matches for report, copy, stipulated observation:", *scores, "out of 6")
    readings = example["manual_readings"]
    for role, expected in (("object", 1), ("borrower", 2), ("lender", 2)):
        distinct = len({reading[role] for reading in readings})
        require(distinct == expected, role)
        print(f"Distinct {role} answers across manual readings: {distinct}")


if __name__ == "__main__":
    check_files()
    check_totals(json.loads((HERE / "results.json").read_bytes()))
    check_example(json.loads((HERE / "example.json").read_bytes()))
