"""Run from the repository root with python3 -B -m unittest discover -s tests."""
from itertools import product
import json
from pathlib import Path
import subprocess
import sys
import unittest

from scripts.seri_onset import classify, report


def line(turn=1, state="right", **changes):
    row = dict(family="f", path="p", split="test", turn=turn, state=state)
    return json.dumps({**row, **changes}) + "\n"


class OnsetTests(unittest.TestCase):
    def test_every_short_path(self):
        for n in range(1, 7):
            for path in product(("right", "wrong", "other"), repeat=n):
                result = classify(list(path))
                self.assertEqual(len(result), n)
                for i, outcome in enumerate(result):
                    earlier = path[:i]
                    clean = earlier.count("right") == i
                    first = clean and i > 0 and path[i] == "wrong"
                    self.assertEqual(outcome, dict(
                        clean=clean, first_wrong=first,
                        sustained=None if first and i == n - 1 else first and path[i+1] == "wrong",
                        return_to_right=path[max(0, i-1):i+1] == ("wrong", "right"),
                        relapse="wrong" in earlier and path[i-1:i+1] == ("right", "wrong")))

    def test_origin_and_event_denominators(self):
        # Enumerate rather than sample. Compute the first departure independently.
        for n in range(1, 7):
            for path in product(("right", "wrong", "other"), repeat=n):
                result = report([line(i, s) for i, s in enumerate(path, 1)])["test"]
                k = next((i for i, s in enumerate(path) if s != "right"), n)
                self.assertEqual(result["eligible_origins"], k)
                for h in (1, 2, 3):
                    for name, span in (("first_wrong", 1), ("sustained", 2)):
                        bins = result["leads"][str(h)][name]
                        self.assertEqual(sum(bins.values()) - bins["no_origin"], k)
                        event = k > 0 and path[k:k+span] == ("wrong",) * span
                        self.assertEqual(bins["opening"], int(event and k == h))
                        self.assertEqual(bins["after_opening"], int(event and k > h))
                        self.assertEqual(bins["no_origin"], int(event and k < h))

    def test_leads_and_earlier_failure(self):
        rows = [line(i, s) for i, s in enumerate(["right"]*3 + ["wrong"]*2 + ["right", "wrong"], 1)]
        result = report(rows)["test"]
        self.assertEqual(result["return_to_right"], 1)
        self.assertEqual(result["relapse"], 1)
        self.assertEqual(result["turns_after_wrong"], 3)
        self.assertEqual(result["eligible_origins"], 3)
        for h in (1, 2, 3):
            for endpoint in ("first_wrong", "sustained"):
                counts = result["leads"][str(h)][endpoint]
                self.assertEqual(counts["opening" if h == 3 else "after_opening"], 1)
                self.assertEqual(counts["earlier_wrong"], h-1)
                self.assertEqual(counts["no_event"], 3-h)

    def test_missing_origin_and_unknown_followup(self):
        a = report([line(), line(2, "wrong")])["test"]["leads"]
        self.assertEqual(a["2"]["first_wrong"]["no_origin"], 1)
        self.assertEqual(a["1"]["sustained"]["incomplete"], 1)
        b = report([line(), line(2, "wrong"), line(3, "other")])["test"]["leads"]
        self.assertEqual(b["1"]["sustained"]["other"], 1)
        self.assertEqual(b["1"]["first_wrong"]["opening"], 1)

    def test_isolated_paths_and_splits(self):
        data = report([line(), line(path="a", state="wrong"), line(2, "wrong"),
                       line(path="b", split="train", family="g")])
        self.assertEqual(data["test"]["paths"], 2)
        self.assertEqual(data["test"]["first_wrong"], 1)
        self.assertEqual(data["train"]["first_wrong"], 0)

    def test_invalid_inputs(self):
        for stream in ([], [line(0)], [line(True)], [line(), line(3)], [line(), line()],
                       [line(state="unknown")], [line(path="")], [line(split="other")],
                       [line(), line(2, family="g")], [line(), line(path="x", split="train")],
                       [line(score=0.9)], [line(future_label=1)], [line().replace(
                           '"turn": 1', '"turn": 2, "turn": 1')]):
            with self.assertRaises(ValueError):
                report(stream)
        with self.assertRaises(ValueError):
            classify(["right", None])

    def test_cli(self):
        script = Path(__file__).resolve().parents[1] / "scripts" / "seri_onset.py"
        for stream, status in [(line(), 0), (line(2), 2)]:
            run = subprocess.run([sys.executable, "-B", script, "-"], input=stream,
                                 capture_output=True, text=True)
            self.assertEqual(run.returncode, status)
            if status:
                self.assertEqual(run.stdout, "")
            else:
                self.assertEqual(json.loads(run.stdout), report([line()]))
