"""Tests for scripts/public_readiness.py. Run: python -m unittest discover skills/make-public/tests"""

from __future__ import annotations

import contextlib
import importlib.util
import io
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

SCRIPT = Path(__file__).resolve().parent.parent / "scripts" / "public_readiness.py"
spec = importlib.util.spec_from_file_location("public_readiness", SCRIPT)
pr = importlib.util.module_from_spec(spec)
spec.loader.exec_module(pr)

NOREPLY = "1+someone@users.noreply.github.com"


def git(repo: Path, *args: str) -> None:
    subprocess.run(["git", *args], cwd=repo, check=True, capture_output=True)


class ReadinessTest(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        root = Path(self.tmp.name)
        self.repo = root / "repo"
        self.repo.mkdir()
        git(self.repo, "init", "-q")
        git(self.repo, "config", "user.name", "Someone")
        git(self.repo, "config", "user.email", NOREPLY)
        git(self.repo, "config", "commit.gpgsign", "false")
        (self.repo / "notes.md").write_text("Nothing private here.\n", encoding="utf-8")
        git(self.repo, "add", "notes.md")
        git(self.repo, "commit", "-q", "-m", "first commit")
        # The terms file must live outside the repository.
        self.words = root / "terms.txt"
        self.words.write_text("# private terms\nZanzibar Widgets\n", encoding="utf-8")

    def tearDown(self) -> None:
        self.tmp.cleanup()

    def run_script(self, *args: str, github_clean: bool = False) -> tuple[int, str]:
        out = io.StringIO()
        argv = ["public_readiness.py", "--repo", str(self.repo), *args]
        patches = [mock.patch.object(sys, "argv", argv)]
        if github_clean:
            patches.append(mock.patch.object(pr, "check_github", return_value=(0, {})))
        with contextlib.ExitStack() as stack:
            for p in patches:
                stack.enter_context(p)
            stack.enter_context(contextlib.redirect_stdout(out))
            code = pr.main()
        return code, out.getvalue()

    def line(self, output: str, name: str) -> str:
        for ln in output.splitlines():
            if ln.startswith(f"[{name}]"):
                return ln
        self.fail(f"no [{name}] line in:\n{output}")

    def test_scrubs_with_no_input_say_not_checked_never_clean(self) -> None:
        code, out = self.run_script()
        self.assertEqual(code, 2)
        for name in ("tracker ID scrub", "personal data and employer-name scrub",
                     "PR and issue text review"):
            ln = self.line(out, name)
            self.assertIn("NOT CHECKED", ln)
            self.assertNotIn("clean", ln)
            # One line per component, so a second "clean" line can't follow it.
            self.assertEqual(out.count(f"[{name}]"), 1, out)
        self.assertIn("--id-pattern", self.line(out, "tracker ID scrub"))
        self.assertIn("--words", self.line(out, "personal data and employer-name scrub"))

    def test_scrubs_that_need_no_input_still_run(self) -> None:
        _, out = self.run_script()
        self.assertEqual(self.line(out, "personal email scrub"), "[personal email scrub] clean")
        self.assertEqual(self.line(out, "private path scrub"), "[private path scrub] clean")

    def test_every_check_given_and_clean_exits_0(self) -> None:
        code, out = self.run_script("--words", str(self.words), "--id-pattern", r"\bABC-\d+\b",
                                    "--github", "owner/repo", github_clean=True)
        self.assertEqual(code, 0, out)
        self.assertEqual(self.line(out, "tracker ID scrub"), "[tracker ID scrub] clean")
        self.assertEqual(self.line(out, "personal data and employer-name scrub"),
                         "[personal data and employer-name scrub] clean")

    def test_a_term_in_history_is_a_finding(self) -> None:
        (self.repo / "notes.md").write_text("Built at Zanzibar Widgets.\n", encoding="utf-8")
        git(self.repo, "commit", "-q", "-am", "second commit")
        code, out = self.run_script("--words", str(self.words), "--id-pattern", r"\bABC-\d+\b",
                                    "--github", "owner/repo", github_clean=True)
        self.assertEqual(code, 1, out)
        self.assertIn("1 finding(s)", self.line(out, "personal data and employer-name scrub"))

    def test_one_missing_input_keeps_exit_2(self) -> None:
        code, out = self.run_script("--words", str(self.words),
                                    "--github", "owner/repo", github_clean=True)
        self.assertEqual(code, 2, out)
        self.assertIn("NOT CHECKED", self.line(out, "tracker ID scrub"))

    def test_a_terms_file_with_no_terms_is_not_a_pass(self) -> None:
        self.words.write_text("# only a comment\n\n", encoding="utf-8")
        code, out = self.run_script("--words", str(self.words), "--id-pattern", r"\bABC-\d+\b",
                                    "--github", "owner/repo", github_clean=True)
        self.assertEqual(code, 2, out)
        self.assertIn("NOT CHECKED", self.line(out, "personal data and employer-name scrub"))


if __name__ == "__main__":
    unittest.main()
