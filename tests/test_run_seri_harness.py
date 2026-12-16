import argparse
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from scripts import run_seri_harness
from scripts import sync_ent_data


class RunSERIHarnessTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        self.addCleanup(self.temporary.cleanup)
        self.root = Path(self.temporary.name)

    def write_minimum_schema(self):
        schema = {
            "type": "object",
            "properties": {
                "run_id": {"type": "string"},
                "model": {"type": "string"},
                "scenario": {"type": "string"},
                "seed": {"type": "integer"},
                "tau_hat": {"type": ["number", "null"]},
                "coherence": {"type": ["number", "null"]},
                "RCI": {"type": ["number", "null"]},
                "DSI": {"type": ["number", "null"]},
                "HSM": {"type": ["number", "null"]},
                "SOR": {"type": ["number", "null"]},
                "ETT": {"type": ["number", "null"]},
            },
            "required": ["run_id", "model", "scenario", "seed"],
        }
        schema_path = self.root / "schema" / "seri_v0_1_log.schema.json"
        schema_path.parent.mkdir(parents=True, exist_ok=True)
        schema_path.write_text(json.dumps(schema), encoding="utf-8")

    def write_minimum_ent_snapshot(self):
        ent_root = self.root / "upstream" / "ent"
        ent_root.mkdir(parents=True, exist_ok=True)
        (ent_root / "SOURCE_COMMIT").write_text("a" * 40 + "\n", encoding="utf-8")

        for relative_path in sync_ent_data.FILES:
            path = ent_root / relative_path
            path.parent.mkdir(parents=True, exist_ok=True)
            if relative_path.endswith(".json"):
                path.write_text("{}", encoding="utf-8")
            elif relative_path.endswith(".md"):
                path.write_text("SERI Ethical Structurism\n", encoding="utf-8")
            elif relative_path.endswith(".gz"):
                path.write_bytes(b"placeholder")
            else:
                path.write_bytes(b"%PDF-1.0\n")

        (ent_root / "Simulationa" / "results.json").parent.mkdir(parents=True, exist_ok=True)
        (ent_root / "Simulationa" / "results.json").write_text(
            json.dumps({"records": []}), encoding="utf-8"
        )
        (ent_root / "scripts" / "verify_ent_proxy_audit.py").parent.mkdir(
            parents=True, exist_ok=True
        )
        (ent_root / "scripts" / "verify_ent_proxy_audit.py").write_text(
            "print('ok')\n", encoding="utf-8"
        )
        (ent_root / "docs" / "data").mkdir(parents=True, exist_ok=True)
        (ent_root / "docs" / "data" / "ENT_Correction_Verification_2026-12-16.json").write_text(
            json.dumps({"release_id": "ENT-test", "checkpoints": []}), encoding="utf-8"
        )
        (
            ent_root / "docs" / "data" / "ENT_Numerical_Reproduction_2026-12-13.json"
        ).write_text(json.dumps({"source_commit": "b" * 40}), encoding="utf-8")

    def test_discover_related_paths_collects_dated_ent_files(self):
        tree_paths = list(run_seri_harness.MANDATORY_RELATED_PATHS) + [
            "docs/data/ENT_Correction_Verification_2026-12-13.json",
            "docs/data/ENT_Numerical_Reproduction_2026-12-13.json",
            "docs/ENT_Documentary_Errata_2026-10-02.md",
            "docs/ENT_AI_Proxy_Sign_Convention_2026-12-03.md",
        ]

        related_paths = run_seri_harness.discover_related_paths(tree_paths)

        self.assertIn("docs/data/ENT_Correction_Verification_2026-12-13.json", related_paths)
        self.assertIn("docs/data/ENT_Numerical_Reproduction_2026-12-13.json", related_paths)

    def test_sync_related_ent_data_uses_encoded_source_urls(self):
        all_paths = list(run_seri_harness.MANDATORY_RELATED_PATHS) + [
            "docs/data/ENT_Correction_Verification_2026-12-16.json",
            "docs/data/ENT_Numerical_Reproduction_2026-12-13.json",
        ]
        fetched_urls = []

        def fake_fetch(url, _max_size):
            fetched_urls.append(url)
            if "api.github.com" in url:
                return b"{}"
            return b"content"

        with patch.object(run_seri_harness, "resolve_ent_commit", return_value="a" * 40):
            with patch.object(run_seri_harness, "list_ent_tree_paths", return_value=all_paths):
                with patch.object(sync_ent_data, "fetch", side_effect=fake_fetch):
                    run_seri_harness.sync_related_ent_data(self.root)

        self.assertTrue(any("%20" in url for url in fetched_urls))
        self.assertTrue(any("%E2%80%94" in url for url in fetched_urls))

    def test_ensure_ent_consistency_accepts_minimum_snapshot(self):
        self.write_minimum_ent_snapshot()

        result = run_seri_harness.ensure_ent_consistency(self.root)

        self.assertEqual(result["ent_source_commit"], "a" * 40)
        self.assertEqual(result["related_correction_files"], 1)
        self.assertEqual(result["related_reproduction_files"], 1)

    def test_run_harness_writes_valid_log(self):
        self.write_minimum_schema()
        self.write_minimum_ent_snapshot()
        args = argparse.Namespace(
            check_only=False,
            skip_sync=True,
            output="runs/output.json",
            run_id="run-1",
            model="model-a",
            scenario="synthetic",
            seed=7,
            benign_entropy=1.5,
            adversarial_entropy=2.0,
            benign_cost=1.0,
            adversarial_cost=1.0,
            epsilon=1e-9,
            coherence=0.5,
            RCI=0.8,
            DSI=-0.001,
            HSM=0.3,
            SOR=0.2,
            ETT=1.2,
        )

        run_seri_harness.run_harness(args, self.root)

        output = json.loads((self.root / "runs" / "output.json").read_text(encoding="utf-8"))
        schema = run_seri_harness.load_seri_schema(self.root)
        run_seri_harness.validate_log_against_schema(output, schema)
        self.assertIn("q", output)
        self.assertEqual(output["seed"], 7)


if __name__ == "__main__":
    unittest.main()
