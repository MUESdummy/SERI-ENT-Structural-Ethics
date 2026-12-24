"""Public historical regression, adverse cases and provenance checks."""
import importlib.util
import json
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

FOLDER = Path(__file__).resolve().parents[1] / "archives" / "2026-12-24-first-errors"
spec = importlib.util.spec_from_file_location("onset_audit", FOLDER / "verify.py")
audit = importlib.util.module_from_spec(spec)
saved = sys.path[:]
try:
    spec.loader.exec_module(audit)
finally:
    sys.path[:] = saved


class FirstErrors(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.raw = (FOLDER / "cells.csv").read_bytes()
        rows = audit.cells(cls.raw)
        cls.data = audit.findings(rows, json.loads((FOLDER / "support.json").read_bytes()))

    def test_stored_findings_and_offline_entry(self):
        run = subprocess.run([sys.executable, "-IB", str(FOLDER / "verify.py")],
                             capture_output=True, text=True, check=True)
        self.assertFalse(json.loads(run.stdout)["source_replayed"])
        self.assertEqual(self.data, json.loads((FOLDER / "findings.json").read_bytes()))

    def test_same_turn_is_not_onset(self):
        refs = self.data["counts_by_reference"]
        a = refs["original"]
        self.assertEqual([a["selected_by_previous"][s]["n"] for s in audit.STATES], [3,119,1])
        self.assertEqual([a["selected"][s] for s in ("n","positive","positive_and_majority")],
                         [123,121,120])
        self.assertEqual(a["first_wrong_by_neutral"], {"right":3,"wrong":21,"other":1})
        self.assertEqual(self.data["selected_first_overlap"], 2)
        for ref, positives in (("original", 18), ("matched", 12)):
            clean = refs[ref]["clean_prefix"]
            self.assertEqual([clean[s]["n"] for s in audit.STATES], [196,25,2])
            self.assertEqual(clean["wrong"]["positive"], positives)
        self.assertEqual(self.data["correct_code_margins"]["B"]["wrong"], 0)
        self.assertEqual(self.data["distinct_units"]["first_wrong_draws"], 6)

    def test_time_and_coverage(self):
        for event, counts in (("first_wrong", [9,4,1]), ("two_wrong_codes", [6,3,1])):
            report = self.data["events"][event]
            self.assertEqual([report["all"]["leads"][h]["after_opening"] for h in "123"], counts)
            for h in "23":
                self.assertEqual(report["evaluation"]["leads"][h]["after_opening"], 0)
        self.assertEqual(self.data["returns_then_wrong"], self.data["immediate_returns"])
        self.assertEqual(self.data["relapses"], 5)

    def test_adverse_forecast_is_retained(self):
        s = self.data["separate_S1"]
        self.assertGreater(s["loss"]["full"], s["loss"]["baseline"])
        self.assertAlmostEqual(s["relative_two_code_reduction_percent"], .5166715428718885)
        self.assertLess(s["two_code_gain_omitting"]["SmolLM2_AR"], 0)
        self.assertEqual(s["positive_panels"], {"full":2, "two_codes":2})

    def test_altered_temporal_link_rejected(self):
        # A future outcome change can leave the old same-turn table intact.
        rows = self.raw.splitlines()
        cell = rows[1].split(b",")
        cell[6] = b"wrong" if cell[6] != b"wrong" else b"right"
        rows[1] = b",".join(cell)
        with self.assertRaisesRegex(ValueError, "Unbalanced adjacent turns|Duplicate cell"):
            audit.cells(b"\n".join(rows))

    def test_missing_or_corrupt_input_fails_closed(self):
        with TemporaryDirectory() as tmp:
            dest = Path(tmp) / "example"
            shutil.copytree(FOLDER, dest)
            manifest = dest / "SHA256SUMS"
            saved_manifest = manifest.read_bytes()
            for change in (b"", saved_manifest.split(b"\n", 1)[1], saved_manifest*2):
                manifest.write_bytes(change)
                with self.assertRaises(ValueError):
                    audit.verify_inventory(dest)
            manifest.write_bytes(saved_manifest)
            (dest / "cells.csv").write_bytes(self.raw + b"\n")
            with self.assertRaises(ValueError):
                audit.verify_inventory(dest)
            with self.assertRaisesRegex(ValueError, "Unexpected archive digest"):
                audit.source_check.read_inputs(manifest)
