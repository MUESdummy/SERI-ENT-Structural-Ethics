"""Recount the archived Research integrity push runs. Requires full Git history."""
import csv
import hashlib
import json
import re
import subprocess
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
FIRST = "f90640ebca1b61b2a8f26985ab7195262e0f186c"
LAST = "99201b478b4541b57c22fd6811527141cfb835c1"
RECEIPTS = HERE / "integrity-runs-2026-12-27.csv"


def git(*args):
    return subprocess.check_output(["git", "--no-replace-objects", *args], cwd=ROOT)


def load_runs():
    with RECEIPTS.open(encoding="ascii", newline="") as stream:
        rows = list(csv.DictReader(stream))
    sequence = git("rev-list", "--first-parent", "--reverse", FIRST + "^.." + LAST).decode().splitlines()
    if [row["commit"] for row in rows] != sequence:
        raise ValueError("Missing, duplicated or reordered revision")
    ids = [row["run_id"] for row in rows]
    if len(ids) != len(set(ids)) or not all(re.fullmatch("[1-9][0-9]*", value) for value in ids):
        raise ValueError("Invalid run identifiers")
    return rows


def differences(expected, actual):
    # Report every listed path, including any absent from the checkout at that revision.
    return tuple(sorted(p for p, sha in expected.items() if actual.get(p) != sha))


def recount():
    rows = load_runs()
    cache = {}
    counts = Counter()
    comparisons = 0
    for row in rows:
        rev = row["commit"]
        entries = git("ls-tree", "-rz", rev).split(b"\0")
        tree = {}
        for entry in filter(None, entries):
            header, path = entry.split(b"\t", 1)
            tree[path.decode()] = header.split()[-1].decode()
        ledger = json.loads(git("show", rev + ":tracking/edition.json"))
        expected = ledger["files"]
        actual = {}
        for path in expected:
            oid = tree.get(path)
            if oid is None:
                continue
            if oid not in cache:
                cache[oid] = hashlib.sha256(git("cat-file", "blob", oid)).hexdigest()
            actual[path] = cache[oid]
        changed = differences(expected, actual)
        comparisons += len(expected)
        counts[changed] += 1
        # A disagreement warrants investigation. Other workflow steps can also fail.
        if row["conclusion"] != ("failure" if changed else "success"):
            raise ValueError(f"Investigate run {row['run_id']} at {rev} with differences {changed}")
    print(f"{len(rows)} historical pushes, {comparisons} path comparisons")
    for paths, n in counts.items():
        print(n, ", ".join(paths) or "all listed files matched")


if __name__ == "__main__":
    recount()
