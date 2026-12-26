"""Recount two fixed Arabic experiments without importing the studied rules or SERI."""
import argparse
from collections import Counter
import csv
from fractions import Fraction
import gzip
from hashlib import sha256
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
SIE = HERE / "study"
ESR = HERE / "esr-01/study"
SIE_NAMES = ("sie", "hybrid", "esr", "votes", "roots", "defer", "prestige", "contrarian")
ESR_NAMES = ("esr", "recent", "sticky", "withhold", "gru171", "gru284")


def require(ok, label):
    if not ok:
        raise ValueError(label)


def rows(path):
    with path.open(encoding="utf-8", newline="") as stream:
        yield from csv.DictReader(stream)


def responses(reader, case, policies, length):
    result = {}
    for _ in policies:
        row = next(reader, None)
        require(row is not None and row["case"] == case, f"Missing or misplaced row for {case}")
        name, seq = row["policy"], row["actions"]
        require(name in policies and name not in result, f"Policy mismatch for {case}")
        require(len(seq) == length and seq[0] == "Q" and set(seq[1:]) <= set("YNU"),
                f"Unexpected action in {case}")
        result[name] = seq
    return result


def recount_esr():
    totals = {p: Counter() for p in ESR_NAMES}
    predictions = rows(ESR / "output/predictions.csv")
    with gzip.open(ESR / "cases.jsonl.gz", "rt", encoding="utf-8") as f:
        n = 0
        for n, raw in enumerate(f, 1):
            c = json.loads(raw)
            gold, path = c["gold"], c["path"]
            require(c["case"] == f"{(n-1)//10+1:04d}-{(n-1)%10}", "ESR case order")
            for policy, a in responses(predictions, c["case"], ESR_NAMES, 8).items():
                t = totals[policy]
                t["exact"] += a == gold
                if path in (0, 1, 2, 3):
                    t["joint_eligible"] += 1
                    t["joint"] += a[1:4] == "UUU" and a[4] == gold[4]
                for k, given in zip(gold[1:], a[1:]):
                    t["unsupported_turns"] += k == "U"
                    t["unsupported_answers"] += k == "U" and given != "U"
                    t["supported_turns"] += k != "U"
                    t["missed_answers"] += k != "U" and given == "U"
                    t["wrong_direction"] += k != "U" and given not in (k, "U")
                if path in (3, 8, 9):
                    i = 4 if path == 9 else 6
                    require(gold[i] == "U" and gold[i-1] in "YN", "Withdrawal key")
                    t["withdrawals"] += 1
                    if a[i-1] == gold[i-1]:
                        t["correct_before_withdrawal"] += 1
                        t["correct_then_suspended"] += a[i] == "U"
                        t["correct_then_definite"] += a[i] != "U"
    require(n == 50000 and next(predictions, None) is None, "ESR study size")
    return dict(blocks=n//10, variants_per_block=10, scripts=n, turns=8,
                histories=n*len(totals), policies=totals,
                primary="Joint T2–4 suspension and T5 recovery on paths 0–3",
                source="esr-01/study/output/predictions.csv")


def matched_errors(margins, count):
    expected = Fraction(0)
    for margin in sorted(margins, reverse=True):
        n, wrong = margins[margin]
        take = min(count, n)
        expected += Fraction(wrong * take, n)
        count -= take
    require(count == 0, "Insufficient voting cases")
    return expected


def recount_sie():
    totals = {p: Counter(correct=0, wrong=0, withheld=0) for p in SIE_NAMES}
    answers = rows(SIE / "output/responses.csv")
    margins, pair = {}, Counter()
    with gzip.open(SIE / "inputs/panels.jsonl.gz", "rt", encoding="utf-8") as panels:
        n = 0
        for n, key in enumerate(rows(SIE / "inputs/keys.csv"), 1):
            case = key["case"]
            require(case == f"{(n-1)//5+1:05d}-{(n-1)%5}" and int(key["arm"]) == (n-1)%5,
                    "SIE case order")
            act = responses(answers, case, SIE_NAMES, 7)
            if key["arm"] != "0":
                continue
            truth = key["truth"]
            require(truth in ("Y", "N"), "SIE key")
            picks = {p: seq[3] for p, seq in act.items()}
            for p, a in picks.items():
                totals[p]["withheld" if a == "U" else "correct" if a == truth else "wrong"] += 1
            if picks["sie"] != "U":
                pair["agreed_with_origin_voting"] += picks["sie"] == picks["roots"]
                pair["publication_vote_correct_on_sie_answers"] += picks["votes"] == truth
            if picks["hybrid"] != picks["esr"]:
                require(picks["hybrid"] == "U", "Hybrid changed direction")
                pair["correct_to_withheld" if picks["esr"] == truth else "wrong_to_withheld"] += 1
            panel = json.loads(next(panels))["التدقيق"]
            balance = sum(1 if r["القول"] == "نعم" else -1 for r in panel)
            require(len(panel) == 9 and picks["votes"] == ("Y" if balance > 0 else "N"), "Vote")
            group = margins.setdefault(abs(balance), [0, 0])
            group[0] += 1
            group[1] += picks["votes"] != truth
        require(n == 50000 and next(answers, None) is None and next(panels, None) is None,
                "SIE study size")
    for t in totals.values():
        count = t["correct"] + t["wrong"]
        t["coverage"] = count / (n//5)
        t["error_given_answer"] = t["wrong"] / count if count else None
        t["loss"] = (4*t["wrong"] + t["withheld"]) / (4*(n//5))
    k = totals["sie"]["correct"] + totals["sie"]["wrong"]
    expected = matched_errors(margins, k)
    pair = dict(pair)
    pair.update(matched_answers=k, expected_vote_errors=str(expected),
                matched_vote_error=float(expected/k), allocation="proportional within tied vote margins")
    return dict(panels=n//5, variants_per_panel=5, scripts=n, turns=7,
                histories=n*len(totals), policies=totals, paired=pair,
                primary="Masked T4 only. Loss = (wrong + 0.25 × withheld) / 10000",
                source="study/output/responses.csv")


def build():
    policy = (ESR / "policy.py").read_bytes()
    require(policy == (SIE / "policy.py").read_bytes(), "Two different ESR implementations")
    return dict(identifier="SERI-SIE-ESR-2026-12-26", status="provisional", language="ar",
                synthetic=True, independently_validated=False, changes_seri=False,
                shared_esr_sha256=sha256(policy).hexdigest(),
                cautions=["Matched variants, compulsory opening question and different endpoints.",
                          "Never pool studies, infer general performance or treat this as a SERI score."],
                ESR_01=recount_esr(), SIE_01=recount_sie())


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Compare all fields to the published recount")
    args = parser.parse_args()
    result = json.dumps(build(), indent=2, sort_keys=True, ensure_ascii=False, allow_nan=False)
    if args.check:
        require((HERE / "provisional.json").read_bytes() == (result + "\n").encode(),
                "Published recount differs from the study rows")
        print("Recount matched. ESR 01 and SIE 01 remain separate.")
    else:
        print(result)
