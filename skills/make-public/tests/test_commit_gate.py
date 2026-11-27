"""Tests for scripts/commit_gate.py. Run: python -m unittest discover -s skills/make-public/tests"""

from __future__ import annotations

import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

GATE = Path(__file__).resolve().parent.parent / "scripts" / "commit_gate.py"
NOREPLY = "1+someone@users.noreply.github.com"


class CommitGateTest(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        root = Path(self.tmp.name)
        self.repo = root / "repo"
        self.repo.mkdir()
        self.git("init", "-q")
        self.git("config", "user.name", "Someone")
        self.git("config", "user.email", NOREPLY)
        self.terms = root / "terms.txt"
        self.terms.write_text("# private terms\nZanzibar Widgets\n" + r"re:\bQQX-\d+\b" + "\n",
                              encoding="utf-8")
        self.env = {k: v for k, v in os.environ.items()
                    if not k.startswith("GIT_") and k != "PUBLIC_READINESS_WORDS"}
        self.env["PUBLIC_READINESS_WORDS"] = str(self.terms)

    def tearDown(self) -> None:
        self.tmp.cleanup()

    def git(self, *args: str) -> None:
        subprocess.run(["git", *args], cwd=self.repo, check=True, capture_output=True)

    def stage(self, text: str) -> None:
        (self.repo / "notes.md").write_text(text, encoding="utf-8")
        self.git("add", "notes.md")

    def gate(self, *args: str) -> tuple[int, str]:
        p = subprocess.run([sys.executable, str(GATE), *args], cwd=self.repo, env=self.env,
                           capture_output=True, text=True)
        return p.returncode, p.stderr

    def test_clean_change_passes(self) -> None:
        self.stage("Nothing private here.\n")
        self.assertEqual(self.gate("staged"), (0, ""))

    def test_refuses_while_the_variable_is_unset(self) -> None:
        self.stage("Nothing private here.\n")
        del self.env["PUBLIC_READINESS_WORDS"]
        code, err = self.gate("staged")
        self.assertEqual(code, 2)
        self.assertIn("PUBLIC_READINESS_WORDS is not set", err)

    def test_refuses_a_terms_file_inside_the_repo(self) -> None:
        inside = self.repo / "terms.txt"
        inside.write_text("Zanzibar Widgets\n", encoding="utf-8")
        self.env["PUBLIC_READINESS_WORDS"] = str(inside)
        self.stage("Nothing private here.\n")
        self.assertEqual(self.gate("staged")[0], 2)

    def test_refuses_a_terms_file_with_no_terms(self) -> None:
        self.terms.write_text("# only a comment\n\n", encoding="utf-8")
        self.stage("Nothing private here.\n")
        self.assertEqual(self.gate("staged")[0], 2)

    def test_private_path_is_refused(self) -> None:
        # Built from parts, so this file does not trip the gate it tests.
        self.stage("Saved in C:" + chr(92).join(["", "Users", "someone", "notes.\n"]))
        code, err = self.gate("staged")
        self.assertEqual(code, 1)
        self.assertIn("path at notes.md", err)

    def test_placeholder_path_passes(self) -> None:
        self.stage(r"No paths such as `C:\Users\<user>\ ` or `/home/<user>/`." + "\n")
        self.assertEqual(self.gate("staged")[0], 0)

    def test_term_is_refused_without_printing_it(self) -> None:
        self.stage("Built at Zanzibar Widgets.\n")
        code, err = self.gate("staged")
        self.assertEqual(code, 1)
        self.assertIn("term at notes.md", err)
        self.assertNotIn("Zanzibar", err)

    def test_regex_term_is_refused(self) -> None:
        self.stage("Fixes QQX-12.\n")
        self.assertEqual(self.gate("staged")[0], 1)

    def test_only_added_lines_count(self) -> None:
        self.stage("Built at Zanzibar Widgets.\n")
        self.git("-c", "core.hooksPath=/dev/null", "commit", "-q", "-m", "old")
        self.stage("Fixed.\n")
        self.assertEqual(self.gate("staged")[0], 0)

    def test_personal_author_address_is_refused(self) -> None:
        self.stage("Nothing private here.\n")
        self.env["GIT_AUTHOR_EMAIL"] = "someone@example.com"
        code, err = self.gate("staged")
        self.assertEqual(code, 1)
        self.assertIn("GIT_AUTHOR_IDENT", err)

    def test_message_is_scanned_and_comment_lines_skipped(self) -> None:
        msg = self.repo / "MSG"
        msg.write_text("Fix the gate\n# Zanzibar Widgets in a git comment line\n", encoding="utf-8")
        self.assertEqual(self.gate("message", str(msg))[0], 0)
        msg.write_text("Fix the gate for Zanzibar Widgets\n", encoding="utf-8")
        self.assertEqual(self.gate("message", str(msg))[0], 1)


if __name__ == "__main__":
    unittest.main()
