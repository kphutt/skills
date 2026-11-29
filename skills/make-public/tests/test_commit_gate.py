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

    def test_unset_variable_skips_only_the_terms_check(self) -> None:
        del self.env["PUBLIC_READINESS_WORDS"]
        self.stage("Built at Zanzibar Widgets.\n")
        code, err = self.gate("staged")
        self.assertEqual(code, 0)
        self.assertEqual(
            err, "commit gate: private terms not checked: PUBLIC_READINESS_WORDS unset\n"
        )

    def test_unset_variable_still_checks_paths_and_addresses(self) -> None:
        del self.env["PUBLIC_READINESS_WORDS"]
        self.stage("/home/" + "someone/notes\n")
        self.env["GIT_AUTHOR_EMAIL"] = "someone@example.com"
        code, err = self.gate("staged")
        self.assertEqual(code, 1)
        self.assertIn("private terms not checked", err)
        self.assertIn("path at notes.md:1", err)
        self.assertIn("GIT_AUTHOR_IDENT", err)

    def test_unset_variable_still_checks_the_message(self) -> None:
        del self.env["PUBLIC_READINESS_WORDS"]
        msg = self.repo / "MSG"
        msg.write_text("Saved under /home/" + "someone/x\n", encoding="utf-8")
        self.assertEqual(self.gate("message", str(msg))[0], 1)

    def test_refuses_an_empty_variable(self) -> None:
        self.env["PUBLIC_READINESS_WORDS"] = "  "
        self.stage("Nothing private here.\n")
        code, err = self.gate("staged")
        self.assertEqual(code, 2)
        self.assertIn("set but empty", err)

    def test_refuses_a_missing_terms_file_without_naming_it(self) -> None:
        missing = Path(self.tmp.name) / "secret-place" / "gone.txt"
        self.env["PUBLIC_READINESS_WORDS"] = str(missing)
        self.stage("Nothing private here.\n")
        code, err = self.gate("staged")
        self.assertEqual(code, 2)
        self.assertIn("cannot be read", err)
        self.assertNotIn("secret-place", err)

    def test_refuses_a_terms_path_that_is_a_folder(self) -> None:
        self.env["PUBLIC_READINESS_WORDS"] = self.tmp.name
        self.stage("Nothing private here.\n")
        self.assertEqual(self.gate("staged")[0], 2)

    def test_refuses_a_terms_file_that_is_not_utf8(self) -> None:
        self.terms.write_text("Zanzibar Widgets\n", encoding="utf-16")
        self.stage("Built at Zanzibar Widgets.\n")
        code, err = self.gate("staged")
        self.assertEqual(code, 2)
        self.assertIn("not UTF-8", err)

    def test_terms_file_with_a_bom_still_matches_its_first_term(self) -> None:
        self.terms.write_text("Zanzibar Widgets\n", encoding="utf-8-sig")
        self.stage("Built at Zanzibar Widgets.\n")
        self.assertEqual(self.gate("staged")[0], 1)

    def test_bad_regex_line_stops_the_gate_without_echoing_it(self) -> None:
        self.terms.write_text("Zanzibar Widgets\nre:Quux(\n", encoding="utf-8")
        self.stage("Nothing private here.\n")
        code, err = self.gate("staged")
        self.assertEqual(code, 2)
        self.assertIn("line 2 of the terms file", err)
        self.assertNotIn("Quux", err)
        self.assertNotIn("Traceback", err)

    def test_missing_message_file_stops_the_gate(self) -> None:
        code, err = self.gate("message", str(self.repo / "NO-SUCH-MSG"))
        self.assertEqual(code, 2)
        self.assertNotIn("Traceback", err)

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
        self.assertIn("path at notes.md:1", err)
        self.assertNotIn("someone", err)

    def test_placeholder_path_passes(self) -> None:
        self.stage(r"No paths such as `C:\Users\<user>\ ` or `/home/<user>/`." + "\n")
        self.assertEqual(self.gate("staged")[0], 0)

    def test_term_is_refused_without_printing_it(self) -> None:
        self.stage("Built at Zanzibar Widgets.\n")
        code, err = self.gate("staged")
        self.assertEqual(code, 1)
        self.assertIn("term at notes.md:1", err)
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

    def test_message_is_scanned(self) -> None:
        msg = self.repo / "MSG"
        msg.write_text("Fix the gate\n", encoding="utf-8")
        self.assertEqual(self.gate("message", str(msg)), (0, ""))
        msg.write_text("Fix the gate\n\nfor Zanzibar Widgets\n", encoding="utf-8")
        code, err = self.gate("message", str(msg))
        self.assertEqual(code, 1)
        self.assertIn("term at commit message:3", err)

    def test_message_comment_lines_are_scanned(self) -> None:
        # `git commit -m "# ..."` keeps the line, so skipping it would let it through.
        msg = self.repo / "MSG"
        msg.write_text("Fix the gate\n# Zanzibar Widgets\n", encoding="utf-8")
        self.assertEqual(self.gate("message", str(msg))[0], 1)

    def test_message_diff_below_the_cut_line_is_skipped(self) -> None:
        cut = "# " + "-" * 24 + " >8 " + "-" * 24
        msg = self.repo / "MSG"
        msg.write_text(f"Fix the gate\n{cut}\n-Zanzibar Widgets\n", encoding="utf-8")
        self.assertEqual(self.gate("message", str(msg))[0], 0)

    def test_added_line_that_looks_like_a_file_header_is_scanned(self) -> None:
        self.stage("++ Zanzibar Widgets\n")
        code, err = self.gate("staged")
        self.assertEqual(code, 1)
        self.assertIn("term at notes.md:1", err)

    def test_finding_names_the_line_of_a_later_hunk(self) -> None:
        self.stage("one\ntwo\nthree\nfour\n")
        self.git("-c", "core.hooksPath=/dev/null", "commit", "-q", "-m", "old")
        self.stage("one\ntwo\nthree\nZanzibar Widgets\n")
        code, err = self.gate("staged")
        self.assertEqual(code, 1)
        self.assertIn("term at notes.md:4", err)

    def test_textconv_cannot_hide_added_text(self) -> None:
        (self.repo / ".gitattributes").write_text("*.md diff=hide\n", encoding="utf-8")
        self.git("config", "diff.hide.textconv", "git hash-object --stdin")
        self.stage("Built at Zanzibar Widgets.\n")
        self.assertEqual(self.gate("staged")[0], 1)

    def test_file_git_calls_binary_is_scanned(self) -> None:
        (self.repo / "blob.bin").write_bytes(b"\x00\x01Zanzibar Widgets\n")
        self.git("add", "blob.bin")
        code, err = self.gate("staged")
        self.assertEqual(code, 1)
        self.assertIn("term at blob.bin:1", err)

    def test_user_diff_prefix_config_does_not_change_the_file_name(self) -> None:
        self.git("config", "diff.noprefix", "true")
        self.stage("Built at Zanzibar Widgets.\n")
        self.assertIn("term at notes.md:1", self.gate("staged")[1])


if __name__ == "__main__":
    unittest.main()
