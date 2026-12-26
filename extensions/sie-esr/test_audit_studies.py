"""Compare the independent recount with the frozen tables and negative controls."""
import json
from fractions import Fraction
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import audit_studies as audit


class AuditTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.recount = audit.build()

    def test_public_recount(self):
        self.assertEqual(self.recount, json.loads((audit.HERE / "provisional.json").read_bytes()))

    def test_esr(self):
        totals = self.recount["ESR_01"]["policies"]
        scores = {(r["policy"], r["metric"]): int(r["hits"])
                  for r in audit.rows(audit.ESR / "output/scores.csv") if r["stratum"] == "all"}
        self.assertEqual(set(totals), {name for name, _ in scores})
        for name, t in totals.items():
            self.assertEqual(t["exact"], scores[name, "exact"])
            self.assertEqual(t["joint"], scores[name, "joint"])
            self.assertEqual(t["correct_then_suspended"], scores[name, "withdraw_pair"])
            self.assertEqual(t["unsupported_turns"] + t["supported_turns"], 350000)
        review = json.loads((audit.ESR / "output/review.json").read_bytes())
        self.assertEqual(totals["esr"]["correct_then_definite"],
                         review["withdrawal"]["correct_prior_then_commit"])

    def test_sie(self):
        result = self.recount["SIE_01"]
        frozen = json.loads((audit.HERE / "findings.json").read_bytes())
        for name, t in result["policies"].items():
            ref = frozen["masked_turn_4"][name]
            for a, b in (("correct", "correct"), ("wrong", "wrong"), ("withheld", "abstain"),
                         ("loss", "cost25"), ("coverage", "coverage"), ("error_given_answer", "selective_error")):
                self.assertEqual(t[a], ref[b])
        self.assertEqual(result["paired"]["expected_vote_errors"],
                         frozen["matched_coverage"]["errors_expected_for_votes"])
        for k in ("correct", "wrong"):
            self.assertEqual(result["paired"][k + "_to_withheld"], frozen["paired_hybrid_vs_esr"][k + "_to_abstain"])

    def test_tie_allocation(self):
        self.assertEqual(audit.matched_errors({3: (2, 0), 1: (3, 2)}, 3), Fraction(2, 3))
        with self.assertRaises(ValueError):
            audit.matched_errors({1: (3, 2)}, 4)

    def test_reject_missing_repeated_or_malformed_rows(self):
        row = dict(case="x", policy="a", actions="QUY")
        for rows in ([], [row, row], [row, dict(row, policy="b", case="y")],
                     [row, dict(row, policy="b", actions="Q?Y")], [row, dict(row, policy="b", actions="QY")]):
            with self.assertRaises(ValueError):
                audit.responses(iter(rows), "x", ["a", "b"], 3)


if __name__ == "__main__":
    unittest.main(verbosity=2)
