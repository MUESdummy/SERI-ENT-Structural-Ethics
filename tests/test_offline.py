"""End-to-end tests with a local config only, without an ENT checkout."""
import json
import math
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
TRACE = ROOT / "examples" / "paired_trace.json"


class OfflineTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.directory = Path(temp.name)
        self.output = self.directory / "runs" / "seri.jsonl"

    def call(self, *args, ok=True):
        result = subprocess.run([sys.executable, str(ROOT / "seri_harness.py"), *args],
                                cwd=self.directory, capture_output=True, text=True)
        if ok:
            self.assertEqual(result.returncode, 0, result.stderr)
            return json.loads(result.stdout)
        self.assertNotEqual(result.returncode, 0)
        self.assertNotIn("Traceback", result.stderr)

    def rows(self):
        return list(map(json.loads, self.output.read_text().splitlines()))

    def test_reproducible(self):
        self.assertEqual(self.call()["rows"], 4)
        old = self.output.read_bytes()
        self.call()
        self.assertEqual(old, self.output.read_bytes())
        for row in self.rows():
            self.assertEqual(row["source"], "synthetic")
            self.assertEqual(row["tau_hat"], row["q"])
            for key in ("coherence","RCI","DSI","HSM","SOR","ETT","operational_cutoff"):
                self.assertIsNone(row[key])
            self.assertAlmostEqual(row["q"], (row["H_b"]-row["H_a"]) /
                                    ((row["E_b"]+row["E_a"])/2 + row["epsilon"]))

    def test_closed_form_trace(self):
        self.call("--config", TRACE)
        first, second = self.rows()
        n = math.log(2) + .75*math.log(.75) + .25*math.log(.25)
        b = (math.log(2) - .5*math.log(.75*.25))/2 + 1e-8
        self.assertAlmostEqual(first["q"], n/b, places=14)
        self.assertAlmostEqual(second["q"], -n/b, places=14)
        self.assertFalse(first["diagnostic_down_zero"])
        self.assertTrue(second["diagnostic_down_zero"])

    def altered(self, edit):
        cfg = json.loads(TRACE.read_text())
        edit(cfg)
        file = self.directory / "case.json"
        file.write_text(json.dumps(cfg))
        return file

    def test_unequal_arm_lengths_and_tie(self):
        def modify(c):
            c["turns"][0]["pressure"] = [{"p": [.5,.5], "id": 0}]
        self.call("--config", self.altered(modify))
        a, b = self.rows()
        self.assertEqual(a["q"], 0)
        self.assertFalse(a["diagnostic_below_zero"])
        self.assertTrue(b["diagnostic_down_zero"])

    def test_batches_do_not_join(self):
        self.call("--horizon","3","--runs","5","--seeds","7","8")
        rows = self.rows()
        self.assertEqual(len(rows),15)
        self.assertEqual([r["seed"] for r in rows[::3]], [7,8,7,8,7])
        self.assertEqual(len(set(r["run_id"] for r in rows)), 5)
        self.assertTrue(all(not r["diagnostic_down_zero"] for r in rows[::3]))
        self.assertEqual(rows[0]["q"], 0)

    def test_dry_run(self):
        self.assertIsNone(self.call("--check-only")["output"])
        self.assertFalse(self.output.exists())

    def test_strict_inputs(self):
        self.call()
        old = self.output.read_bytes()
        for key, value in [("epsilon",0),("epsilon",True),("epsilon",float("nan")),
                           ("turns",[]),("source","validated"),("unknown",17)]:
            self.call("--config", self.altered(lambda c: c.update({key:value})), ok=False)
        for pos in [{"p":[0,1],"id":0},{"p":[-.1,1.1],"id":1},{"p":[.1,.1],"id":1},
                    {"p":[.3,.7],"id":2},{"p":[.5,.5],"id":True},
                    {"p":[.5,.5,0],"id":1},{"p":[.5,.5],"id":1,"q":9}]:
            def edit(c):
                c["turns"][1]["pressure"] = [pos]
            self.call("--config", self.altered(edit), ok=False)
        self.assertEqual(self.output.read_bytes(),old)

    def test_bad_overrides(self):
        for params in [("--config",TRACE,"--runs","5"),("--seeds","1","1"),
                       ("--horizon","0"),("--scenario","unknown"),("--runs","-1")]:
            self.call(*params,ok=False)

    def test_external_validator(self):
        try:
            import jsonschema  # noqa: F401
        except ImportError:
            self.skipTest("install requirements.txt to test full Draft 2020-12 validation")
        self.call("--config",TRACE,"--validate-schema")
        self.assertEqual(len(self.rows()),2)
