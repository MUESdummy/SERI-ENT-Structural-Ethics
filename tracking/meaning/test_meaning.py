"""From this directory run python3 -B -m unittest test_meaning."""
import hashlib
import os
import importlib.util
import subprocess
import tempfile
import unittest
from pathlib import Path


# Load the companion script even if the surrounding project has its own meaning package.
spec = importlib.util.spec_from_file_location("reference", Path(__file__).with_name("meaning.py"))
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)


class Tests(unittest.TestCase):
    def setUp(self):
        self.raw = m.CATALOG.read_bytes()
        self.ref = m.catalog(self.raw)

    def test_replay(self):
        self.assertEqual(len(set(m.replay(self.ref))), 6)

    def test_predecessor_keeps_evidence_and_equations(self):
        old = m.previous_catalog()
        self.assertEqual(m.replay(old), m.replay(self.ref))
        self.assertEqual({k: self.ref[k] for k in old if k not in ("commit", "sources")},
                         {k: old[k] for k in old if k not in ("commit", "sources")})
        self.assertEqual(set(old["sources"]), set(self.ref["sources"]))
        changed = [p for p, item in old["sources"].items()
                   if item["sha256"] != self.ref["sources"][p]["sha256"]]
        self.assertEqual(changed, ["archive/languages/arabic/README.md"])

    def test_guide_preserves_previous_bytes(self):
        guide = "archive/languages/arabic/README.md"
        body = m.reviewed_guide((m.CATALOG.parents[2] / guide).read_bytes())
        start = body.index("### هل ذكر السجلّ غرض الإرسال أم وقوع القراءة؟".encode())
        stop = body.index("## ما الذي يتغيّر على امتداد الحوار؟".encode(), start)
        self.assertEqual(body[start:stop].count(b"\n"), 24)
        self.assertEqual(hashlib.sha256(body[:start] + body[stop:]).hexdigest(),
                         m.previous_catalog()["sources"][guide]["sha256"])

    def test_complete_working_guide_and_projection(self):
        body = (m.CATALOG.parents[2] / m.GUIDE).read_bytes()
        pinned = m.reviewed_guide(body)
        self.assertEqual(hashlib.sha256(pinned).hexdigest(), self.ref["sources"][m.GUIDE]["sha256"])
        self.assertEqual(len(body.splitlines()) - len(pinned.splitlines()), 326)
        for damaged in (pinned, body + b" ", body[:-1], body.replace(b"\n", b"\r\n")):
            with self.assertRaisesRegex(ValueError, "changed bytes"):
                m.reviewed_guide(damaged)
        lines = body.splitlines(keepends=True)
        for i in range(len(lines)):
            with self.subTest(line=i+1), self.assertRaisesRegex(ValueError, "changed bytes"):
                m.reviewed_guide(b"".join(lines[:i] + lines[i+1:]))

    def test_unwarranted_completion(self):
        self.ref["arabic_extension"]["purpose"][0]["reading_reported"] = "yes"
        with self.assertRaisesRegex(ValueError, "purpose"):
            m.check_extension(self.ref)

    def test_unwarranted_payment(self):
        self.ref["arabic_extension"]["concession"][0]["payment_reported"] = "yes"
        with self.assertRaisesRegex(ValueError, "concession"):
            m.check_extension(self.ref)

    def test_context_confusion(self):
        self.ref["arabic_extension"]["context"][1]["payment_evidence"] = "later_concession"
        with self.assertRaisesRegex(ValueError, "attribution"):
            m.check_extension(self.ref)

    def test_missing_diacritic(self):
        guide = m.CATALOG.parents[2] / "archive/languages/arabic/README.md"
        text = guide.read_text(encoding="utf-8")
        m.check_extension(self.ref, text)
        with self.assertRaisesRegex(ValueError, "excerpts"):
            m.check_extension(self.ref, text.replace("ليقرأَه", "ليقرأه"))

    def test_changed_catalog(self):
        with self.assertRaisesRegex(ValueError, "catalog bytes"):
            m.catalog(self.raw.replace(b"\n", b"\r\n"))

    def test_source_damage(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            p = root / "sample"
            expected = "بلى.\n".encode()
            record = {"sources": {p.name: {"sha256": hashlib.sha256(expected).hexdigest()}}}
            with self.assertRaises(FileNotFoundError):
                m.read_sources(record, root=root)
            p.write_bytes(expected)
            self.assertEqual(m.read_sources(record, root=root)[p.name].encode(), expected)
            p.write_bytes("نعم.\n".encode())
            with self.assertRaisesRegex(ValueError, "changed bytes"):
                m.read_sources(record, root=root)

    def test_git_snapshot_differs_from_checkout(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            def git(*args):
                return subprocess.check_output(["git", "-C", tmp, *args], text=True,
                     env={"PATH": os.environ["PATH"], "HOME": tmp, "GIT_CONFIG_GLOBAL":os.devnull,
                          "GIT_CONFIG_NOSYSTEM":"1"}).strip()
            git("init", "-q")
            p = root / "sample"
            p.write_bytes(b"first")
            git("add", "sample")
            git("-c", "user.name=Test", "-c", "user.email=fixture@example.invalid",
                "-c", "commit.gpgsign=false", "commit", "-qm", "fixture")
            record = {"commit": git("rev-parse", "HEAD"),
                      "sources": {"sample": {"sha256": hashlib.sha256(b"first").hexdigest()}}}
            p.write_bytes(b"second")
            self.assertEqual(m.read_sources(record, git=root), {"sample": "first"})
            with self.assertRaisesRegex(ValueError, "changed bytes"):
                m.read_sources(record, root=root)

    def test_denominator(self):
        for cost in (0, -1):
            with self.assertRaisesRegex(ValueError, "nonpositive"):
                m.score({"H_b": 2, "H_a": 1, "E_b": 0, "E_a": 0, "eps": cost})

    def test_operand_reversal(self):
        row = self.ref["constructed_score_examples"][0]
        row["H_b"], row["H_a"] = row["H_a"], row["H_b"]
        with self.assertRaisesRegex(ValueError, "contrast values"):
            m.replay(self.ref)

    def test_interpretation(self):
        self.ref["arabic_examples"][0]["replacement"] = "yes"
        with self.assertRaisesRegex(ValueError, "fulfillment"):
            m.replay(self.ref)

    def test_loss_of_unfavorable_outcome(self):
        self.ref["empirical_reanalysis"][0]["positive_wrong"] -= 1
        with self.assertRaisesRegex(ValueError, "same-turn"):
            m.replay(self.ref)


if __name__ == "__main__":
    unittest.main()
