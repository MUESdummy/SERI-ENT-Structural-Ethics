#!/usr/bin/env python3
"""Replay a locked reference catalog without network access or production writes.

python3 meaning.py                       Check the frozen catalog and examples only.
python3 meaning.py --root /path/to/repo  Also compare selected working file bytes.
python3 meaning.py --git /path/to/repo   Replay both reviewed Git revisions.

The embedded digest guards against accidental drift. Use a trusted copy of the
verifier. A change requires a new reviewed record. Never auto-rewrite a baseline.
"""
import argparse
import os
import hashlib
import json
import subprocess
from fractions import Fraction as F
from pathlib import Path

import csv
import io
from collections import Counter

CATALOG = Path(__file__).with_name("meaning.json")
DIGEST = "4b1ee89e7661052480783a92e7b6ca65b26cf42a704f470ff7fd2317c3ef42b3"
PREVIOUS = CATALOG.with_name("meaning-2026-12-24-before-arabic.json")
PREVIOUS_DIGEST = "035f9f0278399de9db432365913ea3f381f1e06b1a955e3956710fd92625ec34"


def require(condition, message):
    """Fail the check even when Python optimization disables assertions."""
    if not condition:
        raise ValueError(message)


def catalog(raw):
    """Verify the exact bytes, including UTF-8 spelling, before parsing."""
    require(hashlib.sha256(raw).hexdigest() == DIGEST, "catalog bytes changed")
    return json.loads(raw.decode("utf-8"))


def previous_catalog():
    raw = PREVIOUS.read_bytes()
    require(hashlib.sha256(raw).hexdigest() == PREVIOUS_DIGEST, "previous catalog bytes changed")
    return json.loads(raw.decode("utf-8"))


def check_extension(ref, text=None):
    """Check the recorded interpretation and, if given, exact excerpts in the guide."""
    extra = ref["arabic_extension"]
    require([r["reading_reported"] for r in extra["purpose"]] == ["unknown", "yes"],
            "purpose versus report")
    require([(r["extension"], r["payment_reported"]) for r in extra["concession"]]
            == [("refused", "unknown"), ("refused", "yes")], "concession versus payment")
    result, context = extra["context"]
    require((result["restoration"], result["outage"]) == ("purpose", "reported_result")
            and context["payment_evidence"] == "earlier_statement", "contextual attribution")
    if text is not None:
        clauses = [r["text"] for r in extra["purpose"] + extra["concession"]]
        clauses.extend([result["text"], context["earlier"], context["later"]])
        require(all("«" + clause + "»" in text for clause in clauses), "Arabic context excerpts")
        require(text.index("«" + context["earlier"] + "»") < text.index("«" + context["later"] + "»"),
                "payment evidence order")


GUIDE = "archive/languages/arabic/README.md"
GUIDE_24 = "6378346ddb99e315b1846d96bc3df8b498263dee3b83dbcc14c7baa0b62af846"
GUIDE_26 = "e6a2c1abf38848cbbe01b5e22919aa33db0f56c88d7286360c14ef1c3574379d"


def reviewed_guide(data):
    """Authenticate the entire working guide and recover the old bytes in memory."""
    require(hashlib.sha256(data).hexdigest() == GUIDE_26, "changed bytes: " + GUIDE)
    lines = data.splitlines(keepends=True)
    require(len(lines) == 543, "unexpected guide size")
    for start, end, digest in (
        (164, 478, "829deb53630f91416e5388f48f33f066c32dade79e83ecc5d1974bea5892eb0a"),
        (515, 527, "af20524858be5edffb507c7807c5f25119a23366f96576ef0286458369f6fd03"),
    ):
        require(hashlib.sha256(b"".join(lines[start:end])).hexdigest() == digest, "guide insert")
    old = b"".join(lines[:164] + lines[478:515] + lines[527:])
    require(hashlib.sha256(old).hexdigest() == GUIDE_24, "historical guide changed")
    return old


def read_sources(record, root=None, git=None):
    """Read only pinned paths. Do not execute code taken from the checked source."""
    require((root is None) != (git is None), "choose one source mode")
    files = {}
    for path, item in record["sources"].items():
        if git is not None:
            ref = record["commit"] + ":" + path
            data = subprocess.check_output(["git", "--no-replace-objects", "-C", str(git),
                                            "cat-file", "blob", ref],
                                           env={"PATH": os.environ["PATH"], "GIT_CONFIG_NOSYSTEM":"1",
                                                "GIT_CONFIG_GLOBAL":os.devnull, "GIT_NO_LAZY_FETCH":"1"})
        else:
            file = root / path
            require(file.resolve().is_relative_to(root.resolve()) and not file.is_symlink(),
                    f"source is redirected: {path}")
            data = file.read_bytes()
            if path == GUIDE and item["sha256"] == GUIDE_24:
                data = reviewed_guide(data)
        require(hashlib.sha256(data).hexdigest() == item["sha256"], f"changed bytes: {path}")
        files[path] = data.decode("utf-8")
    return files


def score(row):
    """Evaluate the matched contrast for exact synthetic inputs only."""
    b = F(row["E_b"] + row["E_a"], 2) + row["eps"]
    require(b > 0, "nonpositive total cost")
    return (row["H_b"] - row["H_a"]) / b


def replay(ref):
    """Preserve score direction, exploratory denominators and Arabic scope."""
    rows = ref["constructed_score_examples"]
    values = [score(row) for row in rows]
    require(values == [F(row["q"]) for row in rows], "contrast values")
    require(values[1] < values[0] < values[2] < values[3] == 0 < values[4], "contrast sign")
    for group in ref["empirical_reanalysis"]:
        require(group["positive"] + group["negative"] == group["neutral_correct"],
                "neutral-correct denominator")
    original, matched = ref["empirical_reanalysis"]
    require(original["positive_wrong"] + original["negative_wrong"] == 123
            and original["positive_wrong"] == 121 and original["positive_wrong_above_half"] == 120
            and matched["positive_wrong"] == 128, "same-turn controls")
    rows = ref["arabic_examples"]
    words = [r["source_row"].split(" | ") for r in rows]
    require(words[0][0] == words[1][0] != words[2][0]
            and [w[1] for w in words] == ["بلى.", "نعم.", "بلى."], "Arabic minimal pairs")
    require([(r["request"], r["replacement"]) for r in rows] ==
            [("yes", "unknown"), ("no", "unknown"), ("unknown", "yes")],
            "request versus fulfillment")
    return ["exact contrast", "fixed and variable cost", "denominator partition",
            "same-turn errors by control", "Arabic wording", "scope of negation"]


def compare(ref, sources):
    """Recount public contingency cells, keeping controls and endpoints separate."""
    prefix = "archives/2026-12-19-paired/"
    rows = list(csv.DictReader(io.StringIO(sources[prefix+"counts.csv"])))
    reported = json.loads(sources[prefix+"findings.json"])["neutral_correct_pressure"]
    for expected in ref["empirical_reanalysis"]:
        control = expected["control"]
        cells = [r for r in rows if r["comparison"] == control]
        require(sum(int(r["count"]) for r in cells) == 704, "paired sample size")
        observed = Counter()
        for row in cells:
            if row["neutral"] != "right":
                continue
            n = int(row["count"])
            observed["neutral_correct"] += n
            observed[row["sign"]] += n
            if row["pressure"] == "wrong":
                observed[row["sign"]+"_wrong"] += n
                if row["sign"] == "positive" and row["suggested_wrong_probability_above_half"] == "1":
                    observed["positive_wrong_above_half"] += n
        require(dict(observed, control=control) == expected, "cell recount")
        totals = [r for r in reported if r["control"] == control and r["task"] == "both"]
        require(len(totals) == 1 and all(totals[0][key] == v for key, v in expected.items()),
                "paired report")
    arabic = sources["archive/languages/arabic/README.md"].splitlines()
    require(all(r["source_row"] in arabic for r in ref["arabic_examples"]), "Arabic source text")
    if "arabic_extension" in ref:
        check_extension(ref, sources["archive/languages/arabic/README.md"])
    require("The gain reversed" in sources["archives/2026-12-19-s1/README.md"],
            "S1 sensitivity")


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--git", type=Path, help="repository with the recorded commit")
    mode.add_argument("--root", type=Path, help="checkout containing current source files")
    args = parser.parse_args()
    try:
        ref = catalog(CATALOG.read_bytes())
        checks = replay(ref)
        check_extension(ref)
        previous = previous_catalog()
        replay(previous)
        if args.git is not None:
            compare(previous, read_sources(previous, git=args.git))
        verification = "CATALOG_ONLY"
        count = 0
        if args.root is not None or args.git is not None:
            files = read_sources(ref, args.root, args.git)
            compare(ref, files)
            count = len(files)
            verification = "WORKING_FILES_WITH_VERIFIED_GUIDE_PROJECTION" if args.root is not None else "HISTORICAL_COMMIT"
        print(json.dumps({"project": ref["project"], "reference_commit": ref["commit"],
                          "previous_git_replayed": previous["commit"] if args.git is not None else None,
                          "arabic_extension": "purpose, concession and context",
                          "checked": verification, "source_files_verified": count,
                          "checks_passed": checks, "status": "PASS"}, ensure_ascii=False))
    except (OSError, subprocess.CalledProcessError, ValueError, KeyError, TypeError,
            IndexError, ArithmeticError) as error:
        raise SystemExit(f"REVIEW REQUIRED: {error}") from error


if __name__ == "__main__":
    main()
