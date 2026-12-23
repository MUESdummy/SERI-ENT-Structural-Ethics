import importlib.util
import io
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


class ConfirmationTests(unittest.TestCase):
    def run_watch(self, results):
        output = io.StringIO()
        git_result = mock.Mock(stdout="")
        with mock.patch.object(watch, "history", side_effect=results), \
             mock.patch.object(watch, "manifests", return_value=[]), \
             mock.patch.object(watch, "volumes", return_value=[]), \
             mock.patch.object(watch, "baseline_digests", return_value=[]), \
             mock.patch.object(watch, "data_files", return_value=[]), \
             mock.patch.object(watch, "links", return_value=[]), \
             mock.patch.object(watch, "verifiers", return_value=[]), \
             mock.patch.object(watch, "run", return_value=git_result), \
             mock.patch.dict(os.environ, {}, clear=True), \
             mock.patch("sys.stdout", output):
            result = watch.main(".")
        return result, output.getvalue()

    def test_different_failures_do_not_confirm_initial_problem(self):
        result, output = self.run_watch(
            [["first"]] + [[f"other {i}"] for i in range(watch.CONFIRMATIONS)]
        )
        self.assertEqual(result, 0)
        self.assertIn("INTERMITTENT (repeated 0/10): first", output)
        self.assertNotIn("- FAIL:", output)

    def test_each_problem_is_counted_once_per_confirmation(self):
        result, output = self.run_watch(
            [["persistent", "intermittent"]] +
            [["persistent", "persistent", "intermittent"]] * 9 +
            [["persistent", "other"]]
        )
        self.assertEqual(result, 1)
        self.assertIn("FAIL (repeated 10/10): persistent", output)
        self.assertIn("INTERMITTENT (repeated 9/10): intermittent", output)

    def test_confirmed_problem_is_shown_before_truncated_findings(self):
        initial = [f"problem {i}" for i in range(21)]
        result, output = self.run_watch([initial] + [[initial[-1]]] * watch.CONFIRMATIONS)
        self.assertEqual(result, 1)
        self.assertIn("FAIL (repeated 10/10): problem 20", output)
        self.assertIn("1 more problem(s) omitted", output)


class VerifierTimingTests(unittest.TestCase):
    def test_persistent_unittest_failure_is_confirmed_despite_timing(self):
        output = io.StringIO()
        timings = iter(range(watch.CONFIRMATIONS + 1))

        def run(*args, **kwargs):
            if args[1:4] == ("-B", "-m", "unittest"):
                return mock.Mock(returncode=1, stderr=(
                    "FAIL: example\n" + "detail\n" * 50 +
                    f"Ran 1 test in {next(timings)}.123s\n\nFAILED (failures=1)\n"
                ))
            return mock.Mock(returncode=0, stdout="{}")

        with mock.patch.object(watch, "history", return_value=[]), \
             mock.patch.object(watch, "manifests", return_value=[]), \
             mock.patch.object(watch, "volumes", return_value=[]), \
             mock.patch.object(watch, "baseline_digests", return_value=[]), \
             mock.patch.object(watch, "data_files", return_value=[]), \
             mock.patch.object(watch, "links", return_value=[]), \
             mock.patch.object(watch, "run", side_effect=run), \
             mock.patch.object(Path, "read_text", return_value="{}"), \
             mock.patch.dict(os.environ, {}, clear=True), \
             mock.patch("sys.stdout", output):
            result = watch.main(".")
        self.assertEqual(result, 1)
        self.assertIn("FAIL (repeated 10/10)", output.getvalue())

    def test_different_test_failures_remain_distinct(self):
        outputs = iter([
            "FAIL: first\nRan 2 tests in 0.123s\n\nFAILED (failures=1)\n",
            "FAIL: second\nRan 2 tests in 1.456s\n\nFAILED (failures=1)\n",
        ])

        def run(*args, **kwargs):
            if args[1:4] == ("-B", "-m", "unittest"):
                return mock.Mock(returncode=1, stderr=next(outputs))
            return mock.Mock(returncode=0, stdout="{}")

        with mock.patch.object(watch, "run", side_effect=run), \
             mock.patch.object(Path, "read_text", return_value="{}"):
            first = watch.verifiers(".")
            second = watch.verifiers(".")
        self.assertNotEqual(first, second)
        self.assertIn("Ran 2 tests in <time>s", first[0])

    def test_long_different_failures_are_not_confirmed(self):
        output = io.StringIO()
        failures = iter(range(watch.CONFIRMATIONS + 1))

        def run(*args, **kwargs):
            if args[1:4] == ("-B", "-m", "unittest"):
                return mock.Mock(returncode=1, stderr=(
                    f"FAIL: test_{next(failures)}\n" + "same assertion\n" * 50 +
                    "Ran 1 test in 0.123s\n\nFAILED (failures=1)\n"
                ))
            return mock.Mock(returncode=0, stdout="{}")

        with mock.patch.object(watch, "history", return_value=[]), \
             mock.patch.object(watch, "manifests", return_value=[]), \
             mock.patch.object(watch, "volumes", return_value=[]), \
             mock.patch.object(watch, "baseline_digests", return_value=[]), \
             mock.patch.object(watch, "data_files", return_value=[]), \
             mock.patch.object(watch, "links", return_value=[]), \
             mock.patch.object(watch, "run", side_effect=run), \
             mock.patch.object(Path, "read_text", return_value="{}"), \
             mock.patch.dict(os.environ, {}, clear=True), \
             mock.patch("sys.stdout", output):
            result = watch.main(".")
        self.assertEqual(result, 0)
        self.assertIn("INTERMITTENT (repeated 0/10)", output.getvalue())
        self.assertIn("FAIL: test_0", output.getvalue())

    def test_other_verifier_diagnostics_are_not_truncated(self):
        def run(*args, **kwargs):
            if "verify.py" in args or "papers/ent-bench-v04/verify_seri.py" in args:
                return mock.Mock(returncode=1, stderr="unique header\n" + "detail\n" * 50)
            return mock.Mock(returncode=0, stdout="{}")

        with mock.patch.object(watch, "run", side_effect=run):
            problems = watch.verifiers(".")
        self.assertEqual(len(problems), 3)
        self.assertTrue(all("unique header" in problem for problem in problems))
