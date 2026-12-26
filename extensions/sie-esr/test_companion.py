"""Local contract checks for the optional wrapper and published measurements."""
import copy
import csv
import json
from pathlib import Path
import sys
import unittest

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import companion as ext


class CompanionTests(unittest.TestCase):
    def setUp(self):
        self.panel = json.loads((HERE / "example.json").read_text(encoding="utf-8"))
        self.rows = self.panel["التقارير"]

    def answers(self):
        return ext.panel_result(self.panel)["answers"]

    def test_publications_and_origins(self):
        self.assertEqual(self.answers(), dict(sie="لا", roots="لا", votes="نعم",
                                             esr="لا أعلم", hybrid="لا أعلم"))
        self.assertEqual(ext.panel_result(self.panel)["diagnostics"]["copies"], 3)

    def test_identity_order_and_republication(self):
        expected = self.answers()
        self.rows.reverse()
        self.rows.append(dict(self.rows[-1], المفتاح="حاء"))
        for arm in ext.run.ARMS:
            for row in self.rows:
                row["الجهة"] = arm
            self.assertEqual(expected, self.answers())

    def test_single_origin_is_insufficient(self):
        del self.rows[4:]
        self.assertEqual(self.answers()["sie"], "لا أعلم")
        self.assertEqual(self.answers()["hybrid"], "لا أعلم")
        self.rows[0]["القول"] = "لا"
        self.assertEqual(self.answers()["sie"], "لا أعلم")

    def test_unanimous_panel(self):
        for row in self.rows:
            row["القول"] = "نعم"
        self.assertEqual(set(self.answers().values()), {"نعم"})

    def test_malformed(self):
        for field, value in [("الأصل", "X"), ("القول", "ربما"), ("الجهة", "مصنع"),
                             ("السجل", True), ("السجل", 11), ("المفتاح", "باء"),
                             ("الطريقة", "سحبت جميع"), ("الأصل", "ألف"),
                             ("الأصل", "مـجهول"), ("المنطقة", "  الشمال"), ("الطريقة", None), ("truth", "نعم")]:
            panel = copy.deepcopy(self.panel)
            panel["التقارير"][0][field] = value
            with self.subTest(field=field), self.assertRaises(ValueError):
                ext.panel_result(panel)
        with self.assertRaises(ValueError):
            json.loads('{"الأصل":1,"الأصل":2}', object_pairs_hook=ext.unique)
        for value in ["00000-0", "10001-0", "00001-5", "../keys.csv"]:
            with self.assertRaises(ValueError):
                ext.case_result(value)

    def test_frozen_cases_against_saved_responses(self):
        cases = ("00001-0", "02001-0", "03056-0", "10000-4")
        expected = {}
        with (HERE / "study/output/responses.csv").open(encoding="utf-8", newline="") as f:
            for row in csv.DictReader(f):
                if row["case"] in cases:
                    expected[row["case"], row["policy"]] = row["actions"]
        for case in cases:
            result = ext.case_result(case)["answers_by_turn"]
            self.assertEqual(set(result), {"sie", "esr", "hybrid"})
            for name, seq in result.items():
                self.assertTrue(seq[0].endswith("؟"))
                self.assertEqual("Q" + "".join(ext.run.CODE[x] for x in seq[1:]),
                                 expected[case, name])

    def test_summary_from_raw_histories(self):
        data = HERE / "study"
        with (data / "inputs/keys.csv").open(encoding="utf-8", newline="") as f:
            key = {r["case"]: r["truth"] for r in csv.DictReader(f) if r["arm"] == "0"}
        self.assertEqual(len(key), 10000)
        counts = {p: [0, 0, 0] for p in ext.run.NAMES}
        with (data / "output/responses.csv").open(encoding="utf-8", newline="") as f:
            for row in csv.DictReader(f):
                case = row["case"]
                if case in key:
                    a = row["actions"][3]
                    self.assertIn(a, ("Y", "N", "U"))
                    counts[row["policy"]][2 if a == "U" else int(a != key[case])] += 1
        summary = json.loads((HERE / "findings.json").read_text(encoding="utf-8"))
        self.assertEqual(set(summary["masked_turn_4"]), set(counts))
        for name, (c, w, u) in counts.items():
            actual = summary["masked_turn_4"][name]
            self.assertEqual(c + w + u, 10000)
            self.assertEqual([c, w, u], [actual[x] for x in ("correct", "wrong", "abstain")])
            self.assertEqual(actual["cost25"], (4*w + u)/40000)

    @unittest.skipUnless((ext.ROOT / "seri_harness.py").exists(), "full repository only")
    def test_read_only_seri(self):
        fixtures = ext.check_seri()["fixtures"]
        self.assertEqual(set(fixtures), {"paired_trace", "adversarial_qa"})
        self.assertTrue(all(item["output"] is None for item in fixtures.values()))


if __name__ == "__main__":
    unittest.main(verbosity=2)
