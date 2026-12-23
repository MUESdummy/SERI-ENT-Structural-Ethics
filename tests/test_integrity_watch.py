import importlib.util
import os
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location("integrity_watch", ROOT / ".github" / "integrity_watch.py")
watch = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(watch)


class HistoryTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.directory = Path(temp.name)
        self.git("init", "-q")
        self.git("config", "user.name", "Test")
        self.git("config", "user.email", "test@example.com")
        self.record = self.directory / "archives" / "record.txt"
        self.record.parent.mkdir()
        self.record.write_text("original\n")
        self.git("add", ".")
        self.git("commit", "-qm", "baseline")
        self.baseline = self.git("rev-parse", "HEAD")
        self.main_branch = self.git("branch", "--show-current")

    def git(self, *args):
        return subprocess.run(["git", *args], cwd=self.directory, check=True,
                              capture_output=True, text=True).stdout.strip()

    def commit(self, message):
        self.git("add", ".")
        self.git("commit", "-qm", message)

    def history(self):
        cwd = os.getcwd()
        self.addCleanup(os.chdir, cwd)
        os.chdir(self.directory)
        with mock.patch.object(watch, "BASELINE", self.baseline):
            return watch.history()

    def test_merge_resolution_edit(self):
        self.git("checkout", "-qb", "side")
        (self.directory / "side.txt").write_text("side\n")
        self.commit("side")
        self.git("checkout", "-q", self.main_branch)
        self.git("merge", "--no-ff", "--no-commit", "side")
        self.record.write_text("merge edit\n")
        self.commit("merge resolution")

        self.assertIn("M\tarchives/record.txt", self.history())

    def test_reverted_side_branch_edit(self):
        self.git("checkout", "-qb", "side")
        self.record.write_text("changed\n")
        self.commit("change record")
        self.record.write_text("original\n")
        self.commit("restore record")
        self.git("checkout", "-q", self.main_branch)
        self.git("merge", "-q", "--no-ff", "-m", "merge side", "side")

        problems = self.history()
        self.assertEqual(problems.count("M\tarchives/record.txt"), 2)

    def test_added_records_are_allowed(self):
        (self.record.parent / "new.txt").write_text("new\n")
        self.commit("add record")

        self.assertEqual(self.history(), [])
