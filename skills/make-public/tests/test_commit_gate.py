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


# Home folder paths, cut in two so this file holds none.
WIN = "\\Us" + "ers\\someone"
HOMES = ["c:" + WIN, "C:" + WIN.lower(), "C:" + WIN.upper(), "-IC:" + WIN, "/IC:" + WIN]
HOMES += [flag + drive + WIN for drive in ("C:", "c:")
          for flag in ("/Fo", "-isystem", "/external:I", "-external:I", "hi")]
HOMES += [flag + "C:" + WIN.replace(chr(92), "/") for flag in ("-I", "/external:I")]
HOMES += [f"{top}{name}" for top in ("/ho" + "me/", "/Us" + "ers/")
          for name in ("someone", "someone, then", "someone.", r"someone\n", "someone:/bin",
                       "Zo\u00eb/x", "Zoe\u0308/x", "J\u00f8rn")]
# Web addresses, not a drive and a home folder.
PAGES = ["https:/" + "/users/list", "GET:" + "/users/list"]
# A private term with a mark at one end, and text that holds it beside a letter.
MARKED = [("@zorb.example", "bob@zorb.example"), ("zorb-", "zorb-widgets"), ("_zorb_", "a_zorb_b")]
# The other end of such a term is a letter, so there it must be a whole word.
PART_OF_A_WORD = [("@zorb", "bob@zorbing"), ("zorb-", "bezorb-widgets")]
# Written-out codes that end in a letter or a digit, each straight before a private term.
CODES = [r"\a", r"\b", r"\f", r"\n", r"\r", r"\t", r"\v", r"\x20", r"\xA0", r"\u0020",
         r"\u00A0", r"\U0001F4A9", r"\U0001f4a9", "%20", "%2F", "%c3%a9"]
# Not a whole code, or the term is only part of a longer word after it.
NOT_CODES = ["n", r"\q", r"\x2", r"\xg0", r"\u002", r"\u00g0", r"\U0001F4A", r"\U0001F4Ag",
             "%2", "%g0", "x20", "u0020", "20", r"\nx", "%20x"]


class CommitGateTest(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        root = Path(self.tmp.name)
        self.repo = root / "repo"
        self.repo.mkdir()
        self.env = {
            k: v
            for k, v in os.environ.items()
            if not k.startswith("GIT_") and k != "PUBLIC_READINESS_WORDS"
        }
        self.git("init", "-q")
        self.git("config", "user.name", "Someone")
        self.git("config", "user.email", NOREPLY)
        self.terms = root / "terms.txt"
        self.terms.write_text("# private terms\nZanzibar Widgets\n" + r"re:\bQQX-\d+\b" + "\n",
                              encoding="utf-8")
        self.env["PUBLIC_READINESS_WORDS"] = str(self.terms)

    def tearDown(self) -> None:
        self.tmp.cleanup()

    def git(self, *args: str) -> None:
        subprocess.run(
            ["git", *args], cwd=self.repo, env=self.env, check=True, capture_output=True
        )

    def commit(self) -> None:
        self.git("-c", "core.hooksPath=/dev/null", "-c", "commit.gpgsign=false", "commit", "-q", "-m", "old")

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

    def test_a_term_with_its_words_joined_by_a_mark_stops_the_commit(self) -> None:
        for text in ("see zanzibar-widgets-demo\n", "a_zanzibar_widgets\n"):
            with self.subTest(text):
                self.stage(text)
                self.assertIn("term at notes.md:1", self.gate("staged")[1])
        self.stage("zanzibarwidgets\n")
        self.assertEqual(self.gate("staged"), (0, ""))

    def test_a_term_beside_an_underscore_stops_the_commit(self) -> None:
        self.terms.write_text("Zanzibar\n", encoding="utf-8")
        for text in ("a zanzibar_x\n", "a_zanzibar\n"):
            with self.subTest(text):
                self.stage(text)
                self.assertIn("term at notes.md:1", self.gate("staged")[1])
        for text in ("zanzibars\n", "1zanzibar\n"):
            with self.subTest(text):
                self.stage(text)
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

    def test_refuses_a_terms_file_in_utf_16_with_no_byte_order_mark(self) -> None:
        # The last two have no plain letter and no line end, so they hold no zero byte.
        for text in ("Zanzibar Widgets\n", "# only a comment", "\u0416\u0443\u043a", "\u0e44\u0e17\u0e22", "\u7f57\u6c49"):
            for code in ("utf-16-le", "utf-16-be"):
                with self.subTest(text, code=code):
                    self.terms.write_bytes(text.encode(code))
                    self.stage("Built at Zanzibar Widgets.\n")
                    status, err = self.gate("staged")
                    self.assertEqual(status, 2)
                    says = "the file PUBLIC_READINESS_WORDS names is not UTF-8. Save it as UTF-8"
                    self.assertEqual(err.strip(), f"commit gate: {says}")

    def test_a_terms_file_with_accents_tabs_and_windows_line_ends_is_read(self) -> None:
        self.terms.write_bytes("\tCaf\u00e9 Zorb\r\n\u0416\u0443\u043a\r\n".encode())
        for text in ("At Caf\u00e9 Zorb.\n", "By \u0416\u0443\u043a.\n"):
            with self.subTest(text):
                self.stage(text)
                self.assertEqual(self.gate("staged")[0], 1)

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
        code, err = self.gate("staged")
        self.assertEqual(code, 2)
        self.assertIn("inside the repository", err)
        self.assertNotIn(self.tmp.name, err)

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

    def test_a_term_after_a_written_out_code_is_refused(self) -> None:
        for code in CODES:
            with self.subTest(code):
                self.stage(f'print("hi{code}Zanzibar Widgets")\n')
                self.assertEqual(self.gate("staged")[0], 1)

    def test_a_term_that_starts_or_ends_with_a_mark_is_refused_beside_a_letter(self) -> None:
        for term, text in MARKED:
            with self.subTest(term):
                self.terms.write_text(term + "\n", encoding="utf-8")
                self.stage(text + "\n")
                self.assertEqual(self.gate("staged")[0], 1)

    def test_a_marked_term_still_needs_a_whole_word_at_its_other_end(self) -> None:
        for term, text in PART_OF_A_WORD:
            with self.subTest(term):
                self.terms.write_text(term + "\n", encoding="utf-8")
                self.stage(text + "\n")
                self.assertEqual(self.gate("staged"), (0, ""))

    def test_a_term_is_refused_with_either_kind_of_accent(self) -> None:
        # An accented letter can be stored as one character or as two.
        one, two = "Zorb\u00e9 Labs", "Zorbe\u0301 Labs"
        for term, text in [(one, two), (two, one)]:
            with self.subTest(ascii(term)):
                self.terms.write_text(term + "\n", encoding="utf-8")
                self.stage(f"Made at {text}.\n")
                self.assertEqual(self.gate("staged")[0], 1)

    def test_a_regex_for_a_two_part_accent_still_matches(self) -> None:
        self.terms.write_text(r"re:Zorbe\u0301 Labs" + "\n", encoding="utf-8")
        self.stage("Made at Zorbe\u0301 Labs.\n")
        self.assertEqual(self.gate("staged")[0], 1)

    def test_an_ordinary_word_beside_a_code_passes(self) -> None:
        for text in [f"{c}Zanzibar Widgets" for c in NOT_CODES] + [
            f"{c}Zanzibar Widgetsmith" for c in CODES
        ]:
            with self.subTest(text):
                self.stage(f'print("hi{text}")\n')
                self.assertEqual(self.gate("staged"), (0, ""))

    def test_a_windows_path_after_a_written_out_code_is_refused(self) -> None:
        path = "C:" + chr(92).join(["", "Users", "someone", "notes"])
        self.stage("".join(f'print("hi{code}{path}")\n' for code in CODES))
        code, err = self.gate("staged")
        self.assertEqual(code, 1)
        for number in range(1, len(CODES) + 1):
            self.assertRegex(err, rf"path at notes\.md:{number}\b")

    def test_a_web_address_is_not_a_windows_path(self) -> None:
        self.stage("\n".join(PAGES) + "\n")
        self.assertEqual(self.gate("staged"), (0, ""))

    def test_regex_term_is_refused(self) -> None:
        self.stage("Fixes QQX-12.\n")
        self.assertEqual(self.gate("staged")[0], 1)

    def test_only_added_lines_count(self) -> None:
        self.stage("Built at Zanzibar Widgets.\n")
        self.commit()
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

    def test_message_diff_below_the_cut_line_is_scanned(self) -> None:
        # The hook runs before git's cleanup, and `git commit -F` keeps every line.
        cut = "# " + "-" * 24 + " >8 " + "-" * 24
        msg = self.repo / "MSG"
        for body in ("-Zanzibar Widgets", " Zanzibar Widgets"):
            with self.subTest(body=body):
                msg.write_text(f"Fix the gate\n{cut}\n{body}\n", encoding="utf-8")
                self.assertEqual(self.gate("message", str(msg))[0], 1)

    def test_commit_f_keeps_a_fake_diff_below_a_cut_line(self) -> None:
        # Proof that the exemption was a real hole: git stores these lines.
        cut = "# " + "-" * 24 + " >8 " + "-" * 24
        msg = self.repo / "MSG"
        text = (f"Remove it\n{cut}\n# Do not modify or remove the line above.\n"
                "diff --git a/a.txt b/a.txt\n@@ -2 +1,0 @@\n-Zanzibar Widgets\n")
        msg.write_bytes(text.encode("utf-8"))
        self.stage("x\n")
        self.git("-c", "core.hooksPath=/dev/null", "-c", "commit.gpgsign=false",
                 "commit", "-q", "--cleanup=whitespace", "-F", str(msg))
        stored = subprocess.run(["git", "log", "-1", "--format=%B"], cwd=self.repo,
                                env=self.env, capture_output=True, text=True).stdout
        self.assertIn("-Zanzibar Widgets", stored)
        self.assertEqual(self.gate("message", str(msg))[0], 1)

    def test_message_text_after_a_cut_line_is_still_scanned(self) -> None:
        # `git commit -m` or -F keeps a cut line and everything after it.
        cut = "# " + "-" * 24 + " >8 " + "-" * 24
        msg = self.repo / "MSG"
        msg.write_text(f"Fix the gate\n{cut}\nZanzibar Widgets\n", encoding="utf-8")
        self.assertEqual(self.gate("message", str(msg))[0], 1)

    def test_message_checks_the_author_address(self) -> None:
        msg = self.repo / "MSG"
        msg.write_text("Fix the gate\n", encoding="utf-8")
        self.env["GIT_AUTHOR_EMAIL"] = "someone@example.com"
        code, err = self.gate("message", str(msg))
        self.assertEqual(code, 1)
        self.assertIn("GIT_AUTHOR_IDENT", err)

    def test_added_line_that_looks_like_a_file_header_is_scanned(self) -> None:
        self.stage("++ Zanzibar Widgets\n")
        code, err = self.gate("staged")
        self.assertEqual(code, 1)
        self.assertIn("term at notes.md:1", err)

    def test_finding_names_the_line_of_a_later_hunk(self) -> None:
        self.stage("one\ntwo\nthree\nfour\n")
        self.commit()
        self.stage("one\ntwo\nthree\nZanzibar Widgets\n")
        code, err = self.gate("staged")
        self.assertEqual(code, 1)
        self.assertIn("term at notes.md:4", err)

    def test_textconv_cannot_hide_added_text(self) -> None:
        (self.repo / ".gitattributes").write_text("*.md diff=hide\n", encoding="utf-8")
        self.git("config", "diff.hide.textconv", "git hash-object --stdin")
        self.stage("Built at Zanzibar Widgets.\n")
        self.assertEqual(self.gate("staged")[0], 1)

    def test_binary_content_is_reported_as_not_scanned(self) -> None:
        (self.repo / "blob.bin").write_bytes(b"\x00\x01nothing here\n")
        self.git("add", "blob.bin")
        self.assertEqual(self.gate("staged"), (1, (
            "commit gate: binary content not scanned at blob.bin\n"
            "commit gate: refused, 1 finding(s)\n")))

    def test_utf16_file_is_decoded_and_scanned(self) -> None:
        (self.repo / "notes.md").write_bytes("ok\nBuilt at Zanzibar Widgets\n".encode("utf-16"))
        self.git("add", "notes.md")
        code, err = self.gate("staged")
        self.assertEqual(code, 1)
        self.assertIn("term at notes.md:2", err)
        self.assertNotIn("not scanned", err)

    def test_utf32_file_is_not_passed(self) -> None:
        (self.repo / "notes.md").write_bytes("Zanzibar Widgets\n".encode("utf-32"))
        self.git("add", "notes.md")
        self.assertEqual(self.gate("staged")[0], 1)

    def test_misaligned_utf16_bom_is_not_passed(self) -> None:
        (self.repo / "notes.md").write_bytes(b"\xff\xfe\x00Zanzibar Widgets\n")
        self.git("add", "notes.md")
        self.assertEqual(self.gate("staged")[0], 1)

    def test_cp1252_content_is_scanned(self) -> None:
        self.terms.write_text("M\u00fcller\n", encoding="utf-8")
        (self.repo / "notes.md").write_bytes("Herr M\u00fcller\n".encode("cp1252"))
        self.git("add", "notes.md")
        code, err = self.gate("staged")
        self.assertEqual(code, 1)
        self.assertIn("term at notes.md:1", err)

    def test_cp1252_message_is_scanned(self) -> None:
        self.terms.write_text("M\u00fcller\n", encoding="utf-8")
        msg = self.repo / "MSG"
        msg.write_bytes("Thanks Herr M\u00fcller\n".encode("cp1252"))
        self.assertEqual(self.gate("message", str(msg))[0], 1)

    def stage_name(self, name: bytes, content: bytes) -> None:
        """Stage a file under a raw byte name, with no file on disk."""
        blob = subprocess.run(["git", "hash-object", "-w", "--stdin"], cwd=self.repo,
                              env=self.env, input=content, capture_output=True,
                              check=True).stdout.strip()
        entry = b"100644 " + blob + b"\t" + name + b"\n"
        # protectNTFS (on by default on Windows) would silently skip a name with
        # a quote or a control character, leaving nothing staged.
        subprocess.run(["git", "-c", "core.protectNTFS=false", "update-index", "--add",
                        "--index-info"], cwd=self.repo, env=self.env, input=entry,
                       capture_output=True, check=True)
        staged = subprocess.run(["git", "ls-files", "-z"], cwd=self.repo, env=self.env,
                                capture_output=True, check=True).stdout
        self.assertIn(name, staged.split(b"\0"))

    def test_cp1252_file_name_is_scanned(self) -> None:
        self.terms.write_text("M\u00fcller\n", encoding="utf-8")
        self.stage_name("M\u00fcller.md".encode("cp1252"), b"x\n")
        code, err = self.gate("staged")
        self.assertEqual(code, 1)
        self.assertIn("term in the name of file #1 (name withheld)", err)

    def test_quoted_file_name_is_never_printed_holding_a_term(self) -> None:
        # A quote or a tab in the name makes git C-quote it in the diff header.
        for name in (b'Zanzibar Widgets".md', b"Zanzibar Widgets\t.md"):
            with self.subTest(name=name):
                self.git("rm", "-q", "--cached", "-r", "--ignore-unmatch", ".")
                self.stage_name(name, b"QQX-4\n")
                code, err = self.gate("staged")
                self.assertEqual(code, 1)
                self.assertNotIn("anzibar", err)
                self.assertIn("term at file #1 (name withheld):1", err)

    def test_quoted_file_name_without_a_term_is_printed_unquoted(self) -> None:
        self.stage_name(b'say "hi".md', b"QQX-4\n")
        self.assertIn('term at say "hi".md:1', self.gate("staged")[1])

    def test_lfs_content_is_reported_as_not_scanned(self) -> None:
        (self.repo / ".gitattributes").write_text("*.bin filter=lfs\n", encoding="utf-8")
        (self.repo / "data.bin").write_text("nothing here\n", encoding="utf-8")
        self.git("add", ".")
        code, err = self.gate("staged")
        self.assertEqual(code, 1)
        self.assertIn("filtered content not scanned at data.bin", err)

    def test_color_config_cannot_hide_added_text(self) -> None:
        self.git("config", "color.diff", "always")
        self.git("config", "color.ui", "always")
        self.stage("Built at Zanzibar Widgets.\n")
        self.assertEqual(self.gate("staged")[0], 1)

    def test_external_diff_config_cannot_hide_added_text(self) -> None:
        self.git("config", "diff.external", "true")
        self.stage("Built at Zanzibar Widgets.\n")
        self.assertEqual(self.gate("staged")[0], 1)

    def test_clean_utf16_file_passes(self) -> None:
        (self.repo / "notes.md").write_bytes("Nothing private here.\n".encode("utf-16"))
        self.git("add", "notes.md")
        self.assertEqual(self.gate("staged"), (0, ""))

    def test_lone_carriage_return_does_not_hide_text(self) -> None:
        (self.repo / "notes.md").write_bytes(b"progress 10%\rZanzibar Widgets\n")
        self.git("add", "notes.md")
        self.assertEqual(self.gate("staged")[0], 1)

    def test_carriage_return_before_a_fake_header_does_not_hide_later_lines(self) -> None:
        (self.repo / "notes.md").write_bytes(b"ok\rdiff --git a/x b/x\nZanzibar Widgets\n")
        self.git("add", "notes.md")
        code, err = self.gate("staged")
        self.assertEqual(code, 1)
        self.assertIn("term at notes.md:2", err)

    def test_lowercase_windows_path_is_refused(self) -> None:
        self.stage("Saved in c:" + chr(92).join(["", "users", "someone", "notes.\n"]))
        self.assertEqual(self.gate("staged")[0], 1)

    def test_posix_home_without_a_trailing_slash_is_refused(self) -> None:
        for text in ("cd /home/" + "someone\n", 'cwd = "/Users/' + 'someone"\n'):
            with self.subTest(text=text):
                self.stage(text)
                self.assertEqual(self.gate("staged")[0], 1)

    def test_a_home_path_is_refused_however_it_is_written(self) -> None:
        self.stage("".join(f"see {path}\n" for path in HOMES))
        _, err = self.gate("staged")
        for number, path in enumerate(HOMES, 1):
            with self.subTest(ascii(path)):
                self.assertRegex(err, rf"path at notes\.md:{number}\b")

    def test_ci_runner_home_passes(self) -> None:
        for after in ("/work", "", ", then", "."):
            self.stage(f"Checked out at /home/runner{after}\n")
            self.assertEqual(self.gate("staged"), (0, ""))

    def test_every_file_and_hunk_is_scanned_with_its_own_name(self) -> None:
        (self.repo / "a.md").write_text("one\ntwo\nthree\nfour\n", encoding="utf-8")
        self.git("add", "a.md")
        self.commit()
        (self.repo / "a.md").write_text("QQX-1\ntwo\nthree\nQQX-2\n", encoding="utf-8")
        (self.repo / "b.md").write_text("fine\nZanzibar Widgets\n", encoding="utf-8")
        self.git("add", "a.md", "b.md")
        code, err = self.gate("staged")
        self.assertEqual(code, 1)
        for where in ("a.md:1", "a.md:4", "b.md:2"):
            self.assertIn(f"term at {where}\n", err)

    def test_private_file_name_is_refused_and_withheld(self) -> None:
        (self.repo / "zanzibar widgets.md").write_text("QQX-9\n", encoding="utf-8")
        self.git("add", ".")
        code, err = self.gate("staged")
        self.assertEqual(code, 1)
        self.assertIn("term in the name of file #1 (name withheld)", err)
        self.assertIn("term at file #1 (name withheld):1", err)
        self.assertNotIn("anzibar", err)

    def test_empty_private_file_name_is_refused(self) -> None:
        (self.repo / "QQX-3.md").write_bytes(b"")
        self.git("add", ".")
        self.assertEqual(self.gate("staged")[0], 1)

    def test_personal_committer_address_is_refused(self) -> None:
        self.stage("Nothing private here.\n")
        self.env["GIT_COMMITTER_EMAIL"] = "someone@example.com"
        code, err = self.gate("staged")
        self.assertEqual(code, 1)
        self.assertIn("GIT_COMMITTER_IDENT", err)

    def test_address_ending_in_a_noreply_address_is_refused(self) -> None:
        self.stage("Nothing private here.\n")
        self.env["GIT_AUTHOR_EMAIL"] = "me@example.com+1@users.noreply.github.com"
        self.assertEqual(self.gate("staged")[0], 1)

    def test_bot_noreply_address_passes(self) -> None:
        self.stage("Nothing private here.\n")
        self.env["GIT_AUTHOR_EMAIL"] = "41898282+github-actions[bot]@users.noreply.github.com"
        self.assertEqual(self.gate("staged"), (0, ""))

    def test_private_term_in_the_author_name_is_refused(self) -> None:
        self.stage("Nothing private here.\n")
        self.env["GIT_AUTHOR_NAME"] = "Zanzibar Widgets"
        code, err = self.gate("staged")
        self.assertEqual(code, 1)
        self.assertIn("term at GIT_AUTHOR_IDENT name", err)

    def test_inline_comment_after_a_term_stops_the_gate(self) -> None:
        self.terms.write_text("Zanzibar Widgets  # employer\n", encoding="utf-8")
        self.stage("Nothing private here.\n")
        code, err = self.gate("staged")
        self.assertEqual(code, 2)
        self.assertIn("line 1 of the terms file", err)
        self.assertNotIn("employer", err)

    def test_regex_that_matches_empty_text_stops_the_gate(self) -> None:
        for line in ("re:", "re:(QQX)?"):
            with self.subTest(line=line):
                self.terms.write_text(line + "\n", encoding="utf-8")
                self.stage("Nothing private here.\n")
                self.assertEqual(self.gate("staged")[0], 2)

    def test_bad_usage_stops_the_gate(self) -> None:
        for args in ((), ("staged", "x"), ("staged", "x", "y"), ("message",), ("message", "a", "b"), ("other",)):
            with self.subTest(args=args):
                self.assertEqual(self.gate(*args)[0], 2)

    def test_git_failure_stops_the_gate(self) -> None:
        self.env["GIT_DIR"] = str(Path(self.tmp.name) / "no-such-git-dir")
        code, err = self.gate("staged")
        self.assertEqual(code, 2)
        self.assertNotIn("Traceback", err)

    def test_user_diff_prefix_config_does_not_change_the_file_name(self) -> None:
        self.git("config", "diff.noprefix", "true")
        self.stage("Built at Zanzibar Widgets.\n")
        self.assertIn("term at notes.md:1", self.gate("staged")[1])


if __name__ == "__main__":
    unittest.main()
