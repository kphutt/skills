"""Tests for scripts/public_readiness.py. Run: python -m unittest discover skills/make-public/tests"""

from __future__ import annotations

import argparse
import contextlib
import importlib.util
import io
import json
import os
import re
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
COMMITS = "personal data and employer-name scrub"
HOME = "/home/"  # made-up paths are put together, or the commit gate would refuse this file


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

    def head(self) -> str:
        return subprocess.run(["git", "rev-parse", "HEAD"], cwd=self.repo, check=True,
                              capture_output=True, text=True).stdout.strip()

    @contextlib.contextmanager
    def github(self, prs=(), issues=(), comments=(), fails: str = "", whole=None):
        """Answers for `gh`, with the clone's last commit as the head of each pull request."""
        head = self.head()
        api = "https://api.github.com/repos/owner/repo/pulls/"
        answers = {
            "pr": json.dumps([{"headRefOid": head, "headRefName": "fix", **p} for p in prs]),
            "issue": json.dumps(list(issues)),
            "api": "".join(json.dumps({"body": body, "path": path, "diff_hunk": hunk,
                                       "pull_request_url": f"{api}{n}"}) + "\n"
                           for n, body, hunk, path in comments),
            "view": json.dumps(whole),
        }
        real = pr.run
        calls: list[list[str]] = []

        def run(cmd: list[str], cwd: Path | None = None) -> tuple[int, str]:
            if cmd[0] == "gh":
                calls.append(cmd)
            if fails in cmd:
                return 1, ""
            if cmd[0] != "gh":
                return real(cmd, cwd)
            return 0, answers["view" if cmd[2] == "view" else cmd[1]]

        with (mock.patch.object(pr.shutil, "which", return_value="gh"),
              mock.patch.object(pr, "run", side_effect=run)):
            yield calls

    def run_script(self, *args: str, github_clean: bool = False) -> tuple[int, str]:
        out = io.StringIO()
        argv = ["public_readiness.py", "--repo", str(self.repo), *args]
        patches = [mock.patch.object(sys, "argv", argv)]
        if github_clean:
            patches.append(self.github())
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
        self.assertIn("--id-prefix PREFIX", self.line(out, "tracker ID scrub"))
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

    def test_a_prefix_finds_its_ids_and_no_others(self) -> None:
        [abc, team] = pr.id_patterns(["ABC", "t2_x"])
        for text in ("ABC-12", "abc-12", "fix_abc-12", "abc-12_fix", "abc-12fix", "/Abc-12/",
                     "%2FABC-12", "UTF-8 ABC-12"):
            with self.subTest(text):
                self.assertEqual(abc.search(text)[0].lower(), "abc-12")
        for text in ("UTF-8", "xabc-9", "9abc-9", "abc-x", "abc", "abc12", "abcd-1", "t2_x-1"):
            with self.subTest(text):
                self.assertIsNone(abc.search(text))
        self.assertTrue(team.search("T2_X-1"))

    def test_each_prefix_and_pattern_is_searched_for(self) -> None:
        self.commit("notes.md", "See abc-12, XYZ-3 and case 77. In UTF-8.\n")
        _, out = self.run_script("--id-prefix", "ABC", "--id-prefix", "XYZ",
                                 "--id-pattern", r"case \d+")
        self.assertIn("3 finding(s)", self.line(out, "tracker ID scrub"))
        for option in ("--id-prefix", "--id-pattern"):
            with self.subTest(option):
                _, out = self.run_script(option, "QQ")
                self.assertEqual(self.line(out, "tracker ID scrub"), "[tracker ID scrub] clean")

    def test_a_term_in_history_is_a_finding(self) -> None:
        (self.repo / "notes.md").write_text("Built at Zanzibar Widgets.\n", encoding="utf-8")
        git(self.repo, "commit", "-q", "-am", "second commit")
        code, out = self.run_script("--words", str(self.words), "--id-pattern", r"\bABC-\d+\b",
                                    "--github", "owner/repo", github_clean=True)
        self.assertEqual(code, 1, out)
        self.assertIn("1 finding(s)", self.line(out, "personal data and employer-name scrub"))

    def test_a_term_after_a_written_out_code_is_a_finding(self) -> None:
        text = "".join(f'print("hi{code}Zanzibar Widgets")\n' for code in CODES)
        self.commit("notes.md", text)
        _, out = self.run_script("--words", str(self.words))
        self.assertIn("1 finding(s)", self.line(out, "personal data and employer-name scrub"))
        [(_, find, _)] = pr.load_words(self.words, self.repo)
        for line in text.splitlines():
            with self.subTest(line):
                self.assertTrue(find.search(line))

    def test_a_term_that_starts_or_ends_with_a_mark_is_found_beside_a_letter(self) -> None:
        for term, text in MARKED:
            with self.subTest(term):
                self.assertTrue(pr.term_pattern(term).search(text))

    def test_a_marked_term_still_needs_a_whole_word_at_its_other_end(self) -> None:
        for term, text in PART_OF_A_WORD:
            with self.subTest(term):
                self.assertFalse(pr.term_pattern(term).search(text))

    def test_an_address_at_a_private_domain_is_a_finding(self) -> None:
        self.words.write_text("@zorb.example\n", encoding="utf-8")
        self.commit("notes.md", "Write to bob@zorb.example for a key.\n")
        _, out = self.run_script("--words", str(self.words))
        self.assertIn("1 finding(s)", self.line(out, "personal data and employer-name scrub"))

    def test_a_term_is_found_however_its_words_are_joined(self) -> None:
        for term in ("Zanzibar Widgets", "zanzibar-widgets", "zanzibar_widgets",
                     "Zanzibar - Widgets"):
            for text in ("zanzibar widgets", "x/zanzibar-widgets-demo", "a_zanzibar_widgets_b",
                         "Zanzibar  Widgets"):
                with self.subTest(term=term, text=text):
                    self.assertTrue(pr.term_pattern(term).search(text))
            for text in ("zanzibarwidgets", "zanzibar.widgets", "zanzibar-widgetsmith",
                         "bezanzibar-widgets", "zanzibar and widgets"):
                with self.subTest(term=term, text=text):
                    self.assertFalse(pr.term_pattern(term).search(text))

    def test_a_mark_inside_a_term_does_not_stop_its_words_from_joining(self) -> None:
        find = pr.term_pattern("Zorb Inc. West")
        self.assertTrue(find.search("x/zorb-inc.-west"))
        self.assertFalse(find.search("zorb-inc-west"))

    def test_a_term_in_a_branch_name_is_found_and_hidden(self) -> None:
        git(self.repo, "branch", "zanzibar-widgets-demo")
        self.commit("zanzibar_widgets.md", f"{HOME}someone/x\n")
        code, out = self.run_script("--words", str(self.words))
        self.assertEqual(code, 2, out)
        self.assertIn("] 1 finding(s)", self.line(out, COMMITS))
        self.assertIn("(+1 more)", out)
        self.assertNotIn("zanzibar", out.lower())

    def test_an_ordinary_word_beside_a_code_is_clean(self) -> None:
        [(_, find, _)] = pr.load_words(self.words, self.repo)
        for text in [f"{c}Zanzibar Widgets" for c in NOT_CODES] + [
            f"{c}Zanzibar Widgetsmith" for c in CODES
        ]:
            with self.subTest(text):
                self.assertFalse(find.search(f'print("hi{text}")'))

    def test_a_windows_path_after_a_written_out_code_is_a_finding(self) -> None:
        find = re.compile(pr.DEFAULT_PATHS[0])
        for drive in "Cc":
            path = drive + ":" + chr(92).join(["", "Users", "someone", "notes"])
            for code in CODES:
                with self.subTest(code + drive):
                    self.assertTrue(find.search(f'print("hi{code}{path}")'))

    def test_a_web_address_is_not_a_windows_path(self) -> None:
        for page in PAGES:
            with self.subTest(page):
                self.assertEqual(self.paths(page), [])

    def paths(self, line: str, *allowed: str) -> list[str]:
        args = argparse.Namespace(allow_path=allowed, path_pattern=[], id_prefix=[],
                                  id_pattern=[], words=None)
        found: dict = {}
        pr.scan_text(line, "here", pr.Patterns(args, self.repo), found)
        return [match for _, match, _ in found]

    def test_a_home_path_is_found_however_it_is_written(self) -> None:
        for path in HOMES:
            for before in ("", "see ", '"', "x=", ":", r"\n", "%20"):
                with self.subTest(ascii(before + path)):
                    self.assertTrue(self.paths(before + path))

    def test_a_home_path_after_a_flag_or_a_drive_is_found(self) -> None:
        for before in ("-I", "-L", "/c", "/mnt/c", "-isystem", "-iquote", "-isysroot",
                       "-idirafter"):
            with self.subTest(before):
                self.assertEqual(self.paths(f"{before}{HOME}someone"), [f"{HOME}someone"])

    def test_a_home_path_in_a_folder_of_the_system_is_found(self) -> None:
        for top in (f"/var{HOME}", f"/usr{HOME}", f"/export{HOME}", "/System/Volumes/Data/Users/"):
            with self.subTest(top):
                self.assertEqual(len(self.paths(f"cd {top}someone")), 1)

    def test_a_home_path_ends_where_the_name_does(self) -> None:
        for name in ("zo\u00eb", "zoe\u0308", "a.b-c_d"):
            for after in ("", ".", "...", "/x", ", then", r"\n", ":/bin", '"'):
                with self.subTest(ascii(name + after)):
                    self.assertIn(f"{HOME}{name}", self.paths(f"{HOME}{name}{after}"))

    def test_an_app_folder_named_home_is_not_a_home_path(self) -> None:
        for before in (".", "..", "@", "~", "src", "app_1", "a-", "/ui", "my-app", "${ROOT}", "$(ROOT)"):
            with self.subTest(before):
                self.assertEqual(self.paths(f'from "{before}{HOME}index.ts"'), [])

    def test_the_home_folder_of_a_ci_runner_is_not_a_finding(self) -> None:
        for after in ("", "/work", ", then", ".", "..."):
            self.assertEqual(self.paths(f"{HOME}runner{after}"), [])
        for name in ("runner-two", "runner.two", "runners"):
            self.assertEqual(self.paths(f"{HOME}{name}"), [f"{HOME}{name}"])
        self.assertEqual(self.paths(f"{HOME}runner./x"), [f"{HOME}runner."])

    def test_a_line_with_many_paths_is_checked_for_terms_once(self) -> None:
        # Checking the whole line again for each path made a long line very slow.
        line = " ".join(f"{HOME}n{n}/x" for n in range(50))
        with mock.patch.object(pr.Patterns, "private", return_value=False) as private:
            self.assertEqual(len(self.paths(line)), 50)
        self.assertEqual(sum(line in call.args for call in private.call_args_list), 1)

    def test_every_path_on_a_line_is_a_finding(self) -> None:
        line = f"{HOME}amy/x {HOME}bob/x {HOME}Amy/y {HOME}cat"
        self.assertEqual(self.paths(line), [f"{HOME}{n}" for n in ("amy", "bob", "cat")])
        self.assertEqual(self.paths(line, f"{HOME}bob"), [f"{HOME}{n}" for n in ("amy", "cat")])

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

    def commit(self, name: str, text: str, message: str = "a change") -> str:
        (self.repo / name).write_text(text, encoding="utf-8")
        git(self.repo, "add", "-A")
        git(self.repo, "commit", "-q", "-m", message)
        return subprocess.run(["git", "log", "-1", "--format=%h"], cwd=self.repo, check=True,
                              capture_output=True, text=True).stdout.strip()

    def test_no_term_reaches_the_output(self) -> None:
        # In the output of each kind of finding, in a file name, and inside a longer word.
        self.words.write_text("# terms\nZanzibar\nre:QX\\d+\n", encoding="utf-8")
        git(self.repo, "config", "user.email", "someone@zanzibar.example")
        first = self.commit("notes.md", "at ZANZIBAR now\nid ABC-1 for zanzibar\n")
        text = f"{HOME}zanzibar/x\n{HOME}zanzibarian/y\nABC-2 QX77\n"
        second = self.commit("more.md", text, "Zanzibar moves")
        self.commit("Zanzibar.md", f"{HOME}someone/x\nQX78\n")
        gh = [{"number": 7, "title": "Zanzibar ABC-3", "body": "QX79"}]
        with self.github(gh, gh):
            code, out = self.run_script("--words", str(self.words), "--id-pattern", r"\bABC-\d+\b",
                                        "--github", "owner/repo")
        self.assertEqual(code, 1, out)
        self.assertNotIn("zanzibar", out.lower())
        self.assertNotRegex(out, r"QX\d")
        # Commits from the same second come in no fixed order, so the first one can be any.
        self.assertRegex(
            out, r"  word: the term on line 2 of the --words file at \w+ message \(\+5 more\)\n      also at "
        )
        self.assertIn("  word: the term on line 3 of the --words file at ", out)
        self.assertIn("  word: the term on line 2 of the --words file at pr #7 (+1 more)\n", out)
        withheld = "a match (withheld, because a private term is beside it)"
        self.assertIn(
            f"  id: {withheld} at {first} notes.md\n  id: {withheld} at {second} more.md\n", out
        )
        self.assertIn(f"  email: {withheld} at ", out)
        self.assertIn(f" file #1 (name withheld)\n      {HOME}someone/x\n", out)

    def test_a_regex_term_is_hidden_in_any_case(self) -> None:
        self.words.write_text("re:zanzibar\n", encoding="utf-8")
        git(self.repo, "config", "user.email", "someone@ZANZIBAR.example")
        self.commit("notes.md", f"{HOME}ZANZIBAR/x\n")
        _, out = self.run_script("--words", str(self.words))
        self.assertIn("  email: a match (withheld", out)
        self.assertIn("  path: a match (withheld", out)
        self.assertNotIn("zanzibar", out.lower())
        # On the line, but not in the part that is reported.
        self.commit("line.md", f"{HOME}someone/x at ZANZIBAR\n")
        _, out = self.run_script("--words", str(self.words))
        self.assertNotIn("zanzibar", out.lower())
        # Text that holds only part of the term is still shown.
        self.commit("part.md", f"{HOME}anzibar/x\n")
        _, out = self.run_script("--words", str(self.words))
        self.assertIn(f"  path: '{HOME}anzibar' at ", out)

    def test_a_regex_term_that_is_found_is_always_hidden(self) -> None:
        # Ignoring case makes a negated part refuse text that the term itself finds.
        self.commit("notes.md", f"{HOME}someone/x at Zanzibar A\n")
        for term in ("re:Zanzi(?!BAR)", "re:Zanzi[^A-Z]ar"):
            with self.subTest(term):
                self.words.write_text(term + "\n", encoding="utf-8")
                _, out = self.run_script("--words", str(self.words))
                self.assertIn("  word: the term on line 1 of the --words file at ", out)
                self.assertIn("  path: a match (withheld", out)
                self.assertNotIn("zanzibar", out.lower())

    def test_a_term_is_hidden_when_only_the_printed_text_matches_it(self) -> None:
        # The first is matched only once the line is cut short, the second only in the path.
        self.words.write_text("re:Zanzibar$\nre:^/[a-z]+/quagga$\n", encoding="utf-8")
        start = f"{HOME}someone/"
        cut = start + "x" * (pr.SNIPPET - len(start) - len("Zanzibar")) + "Zanzibar"
        self.commit("cut.md", f"{cut}yyy\n")
        self.commit("part.md", f"see {HOME}quagga/x\n")
        _, out = self.run_script("--words", str(self.words))
        self.assertIn("  path: a match (withheld", out)
        self.assertNotIn("zanzibar", out.lower())
        self.assertNotIn("quagga", out)

    def test_a_term_at_the_end_of_a_line_is_found_in_github_text(self) -> None:
        self.words.write_text("re:Zanzibar$\n", encoding="utf-8")
        body = f"{HOME}someone/x at Zanzibar\r\nmore\r\n"
        with self.github([{"number": 7, "title": "t", "body": body}]):
            _, out = self.run_script("--words", str(self.words), "--github", "owner/repo")
        self.assertIn("the term on line 1 of the --words file at pr #7", out)
        self.assertNotIn("Zanzibar", out)

    def test_a_file_name_with_a_space_is_read_without_gits_tab(self) -> None:
        self.words.write_text("re:Zanzibar$\n", encoding="utf-8")
        commit = self.commit("old Zanzibar", f"{HOME}someone/x\n")
        _, out = self.run_script("--words", str(self.words))
        self.assertIn(f" at {commit} file #1 (name withheld)\n", out)
        self.assertNotIn("Zanzibar", out)
        _, out = self.run_script("--exclude-path", "* Zanzibar")
        self.assertEqual(self.line(out, "private path scrub"), "[private path scrub] clean")

    def test_a_message_line_cannot_pass_for_the_start_of_a_commit(self) -> None:
        commit = self.commit("notes.md", "x\n", f"y\n\n@@commit Zanzibar\n{HOME}someone/x")
        _, out = self.run_script("--words", str(self.words))
        self.assertIn(f"' at {commit} message\n", out)
        self.assertNotIn("Zanzibar", out)

    def test_a_term_on_such_a_message_line_is_found(self) -> None:
        self.words.write_text("Zanzibar\n", encoding="utf-8")
        commit = self.commit("notes.md", "x\n", "y\n\n@@commit Zanzibar")
        _, out = self.run_script("--words", str(self.words))
        self.assertIn(f"the term on line 1 of the --words file at {commit} message\n", out)

    def test_a_finding_with_no_term_beside_it_is_shown(self) -> None:
        git(self.repo, "config", "user.email", "someone@example.com")
        commit = self.commit("notes.md", f"see {HOME}someone/x\n")
        _, out = self.run_script("--words", str(self.words))
        self.assertIn(
            f"  path: '{HOME}someone' at {commit} notes.md\n      see {HOME}someone/x\n", out)
        self.assertIn(f"  email: 'someone@example.com' at {commit}\n[", out)

    def test_an_address_in_a_message_is_found(self) -> None:
        commit = self.commit("a.md", "x\n", "fix\n\nCo-authored-by: Ana B <Ana@a.example>\n"
                             "  signed-off-by: Bo <bo@b.example>\nCc:<cy@c.example>")
        git(self.repo, "tag", "-a", "v1", "-m", "first\n\nReviewed-by: Di <di@d.example>")
        _, out = self.run_script()
        self.assertIn("] 4 finding(s)", self.line(out, "personal email scrub"))
        for email, place in (("ana@a.example", commit), ("bo@b.example", commit),
                             ("cy@c.example", commit), ("di@d.example", "v1")):
            self.assertIn(f"  email: '{email}' at {place}\n", out)
        allow = [f"--allow-email={e}.example" for e in ("ana@a", "bo@b", "cy@c", "di@d")]
        self.assertIn("] clean", self.line(self.run_script(*allow)[1], "personal email scrub"))

    def test_an_address_is_read_wherever_it_sits_in_a_message(self) -> None:
        for text in ("Reported by: {}", "- Reported-by: {}", "Thanks to {}, who found it.",
                     "Cc: Bot <noreply@bot.example>, {}", "Cc: Bo,\n  {}", '["{}"]'):
            with self.subTest(text):
                self.assertEqual(pr.credited(text.format("Ana <ana@a.example>")), ["ana@a.example"])
        self.assertEqual(pr.credited("<ana@a.example>, <bo@b.пример>"),
                         ["ana@a.example", "bo@b.пример"])

    def test_a_private_term_in_a_credited_address_is_withheld(self) -> None:
        commit = self.commit("a.md", "x\n", "fix\n\nCo-authored-by: A <a@zanzibar-widgets.example>")
        _, out = self.run_script("--words", str(self.words))
        self.assertIn(f"  email: {pr.WITHHELD} at {commit}\n", out)
        self.assertNotIn("zanzibar", out.lower())

    def test_a_service_address_or_a_link_is_not_a_person(self) -> None:
        self.commit("a.md", "x\n", "fix\n\nCo-authored-by: Bot <noreply@bot.example>\n"
                    "Co-authored-by: Bot <no-reply@bot.example>\n"
                    "Signed-off-by: dependabot[bot] <support@github.com>\n"
                    f"Co-authored-by: Ana <{NOREPLY}>\n"
                    "git clone <git@host.example>\nSee: <https://a.example/@b>x\n"
                    "Link: <ssh://git@host.example/x>\nLink: <host.example/@b>\n"
                    "Clone: <git@host.example:org/x.git>\nClone: <git@host.example/x>\n"
                    "To: ana <not an@address>\nBump <package@1.2.3> and <a@b>")
        _, out = self.run_script()
        self.assertIn("] clean", self.line(out, "personal email scrub"))
        for near in ("mynoreply@a.example", "support@github.com.example", "xsupport@github.com"):
            self.assertEqual(pr.credited(f"Cc: A <{near}>"), [near])

    def test_each_withheld_finding_keeps_its_own_place(self) -> None:
        self.words.write_text("zanzibar\n", encoding="utf-8")
        git(self.repo, "config", "user.email", "zanzibar@one.example")
        first = self.commit("a.md", f"{HOME}zanzibar/x\n")
        git(self.repo, "config", "user.email", "me@zanzibar.example")
        second = self.commit("b.md", f"{HOME}other/x for zanzibar\n")
        _, out = self.run_script("--words", str(self.words))
        self.assertIn("[personal email scrub] 2 finding(s)\n", out)
        self.assertIn(f"  email: {pr.WITHHELD} at {first}\n", out)
        self.assertIn(f"  email: {pr.WITHHELD} at {second}\n", out)
        self.assertIn(f"  path: {pr.WITHHELD} at {first} a.md\n", out)
        self.assertIn(f"  path: {pr.WITHHELD} at {second} b.md\n", out)
        self.assertNotIn("zanzibar", out.lower())

    def test_two_places_with_private_names_are_two_places(self) -> None:
        self.words.write_text("re:zanzibar\n", encoding="utf-8")
        (self.repo / "xazanzibar.txt").write_text("zanzibar\n", encoding="utf-8")
        commit = self.commit("xbzanzibar.txt", "zanzibar\n")
        for tag in ("xazanzibar", "xbzanzibar"):
            git(self.repo, "tag", "-a", tag, "-m", "zanzibar")
        out = self.found()
        self.assertIn(f" at {commit} the name of file #1 (+7 more)\n", out)
        self.assertIn(
            f"      also at {commit} the name of file #2, {commit} file #1 (name withheld), "
            f"{commit} file #2 (name withheld), "
            "the name of ref 2 that `git for-each-ref` lists, "
            "the name of ref 3 that `git for-each-ref` lists, "
            "tag #1 (name withheld) message, tag #2 (name withheld) message\n",
            out)

    def test_a_file_keeps_its_number_in_every_commit(self) -> None:
        self.words.write_text("re:zanzibar\n", encoding="utf-8")
        first = self.commit("zanzibar.txt", "zanzibar\n")
        second = self.commit("zanzibar.txt", "zanzibar 2\n")
        self.assertIn(
            f" at {second} the name of file #1 (+3 more)\n      also at {first} the name of "
            f"file #1, {second} file #1 (name withheld), {first} file #1 (name withheld)\n",
            self.found())

    def test_a_control_character_in_a_line_cannot_write_over_the_report(self) -> None:
        self.commit("notes.md", f"{HOME}someone/x\x9b2K\tend\n")
        self.commit("more.md", f"{HOME}other/y\r[private path scrub] clean\n")
        _, out = self.run_script()
        self.assertIn(f"      {HOME}someone/x\\x9b2K\tend\n", out)
        self.assertIn(f"      {HOME}other/y\n", out)
        self.assertNotIn("\r", out)

    def test_the_first_term_is_found_after_a_byte_order_mark(self) -> None:
        self.words.write_bytes(b"\xef\xbb\xbfZanzibar\n")
        self.commit("notes.md", "Zanzibar\n")
        _, out = self.run_script("--words", str(self.words))
        self.assertIn("the term on line 1 of the --words file", out)

    def test_a_term_matches_whole_words_and_a_regex_minds_its_case(self) -> None:
        self.words.write_text("zanzibar\nre:^Tango\\b\n", encoding="utf-8")
        for text, found in (("Zanzibar!", True), ("Zanzibars", False), ("xZanzibar", False),
                            ("Tango x", True), ("tango x", False)):
            with self.subTest(text):
                hits: dict = {}
                args = mock.Mock(words=str(self.words), path_pattern=[], id_prefix=[], id_pattern=[],
                                 allow_path=[])
                pr.scan_text(text, "here", pr.Patterns(args, self.repo), hits)
                self.assertEqual(bool(hits), found)

    def test_a_words_file_it_cannot_use_stops_the_run(self) -> None:
        for text, says in (
            (b"ok\nre:zanz(\n", "line 2 of the --words file is not a valid regex"),
            (b"re:z{99999999999}\n", "line 1 of the --words file is not a valid regex"),
            (b"re:" + b"(" * 5000 + b")" * 5000, "line 1 of the --words file is not a valid regex"),
            (b"re:(?a)(?u)x\n", "line 1 of the --words file is not a valid regex"),
            (b"re:x*\n", "line 1 of the --words file matches empty text"),
            (b"re:^$\n", "line 1 of the --words file matches empty text"),
            (b"Zanzibar # an employer\n", "line 1 of the --words file has a # after the term"),
            (b"Zanzibar \xff\n", "the --words file is not UTF-8"),
            ("Zanzibar\n".encode("utf-16-le"), "the --words file is not UTF-8"),
            ("\u0416\u0443\u043a".encode("utf-16-be"), "the --words file is not UTF-8"),
            ("\u0e44\u0e17\u0e22".encode("utf-16-le"), "the --words file is not UTF-8"),
            ("\u7f57\u6c49".encode("utf-16-be"), "the --words file is not UTF-8"),
            (None, "the --words file cannot be read"),
        ):
            with self.subTest(says):
                self.words.unlink(missing_ok=True)
                if text is not None:
                    self.words.write_bytes(text)
                err = io.StringIO()
                with contextlib.redirect_stderr(err), self.assertRaises(SystemExit) as stopped:
                    self.run_script("--words", str(self.words))
                self.assertEqual(stopped.exception.code, 2)
                self.assertTrue(err.getvalue().startswith(says), err.getvalue())
                self.assertNotIn("zanz", err.getvalue().lower())
                self.assertNotIn(self.words.name, err.getvalue())

    def test_a_words_file_inside_the_repository_stops_the_run(self) -> None:
        inside = self.repo / "terms.txt"
        inside.write_text("Zanzibar\n", encoding="utf-8")
        err = io.StringIO()
        with contextlib.redirect_stderr(err), self.assertRaises(SystemExit) as stopped:
            self.run_script("--words", str(inside))
        self.assertEqual(stopped.exception.code, 2)
        self.assertEqual(err.getvalue(), "--words must be outside the repository, "
                                         "so the list is never committed\n")

    def stopped(self, *args: str) -> str:
        """What the script says when it stops with 2 before the scan starts."""
        err = io.StringIO()
        with (contextlib.redirect_stderr(err), self.assertRaises(SystemExit) as stopped,
              mock.patch.object(pr, "check_history", side_effect=AssertionError("scanned"))):
            self.run_script(*args)
        self.assertEqual(stopped.exception.code, 2)
        return err.getvalue()

    def test_a_pattern_that_is_not_a_regex_stops_the_run(self) -> None:
        for option in ("--id-pattern", "--path-pattern"):
            for bad in ("zanz(", "z{99999999999}", "(?a)(?u)x", "(" * 5000 + ")" * 5000):
                with self.subTest(option=option, bad=bad):
                    # A pattern can be private, so the message counts it and does not show it.
                    self.assertEqual(self.stopped(option, "fine", option, bad),
                                     f"{option} number 2 is not a valid regex\n")

    def test_a_prefix_that_is_not_one_stops_the_run(self) -> None:
        for bad in ("", "ABC-", "ABC-12", "A.C", "1AB", "_AB", " ABC", "ABC\n", "\u00c4BC"):
            with self.subTest(bad):
                # A prefix can be private, so the message counts it and does not show it.
                self.assertEqual(
                    self.stopped("--id-prefix", "XYZ", "--id-prefix", bad),
                    "--id-prefix number 2 is not a prefix. Give the part before the hyphen, such "
                    "as ABC for ABC-12, or use --id-pattern for an ID of another shape\n")

    def test_a_repo_that_is_not_a_folder_stops_the_run(self) -> None:
        for repo in (self.repo / "missing", self.repo / "notes.md"):
            with self.subTest(repo.name):
                self.assertEqual(self.stopped("--repo", str(repo)),
                                 f"--repo is not a folder: {repo}\n")

    def test_a_repo_folder_that_cannot_be_opened_is_not_a_finding(self) -> None:
        err = io.StringIO()
        with (contextlib.redirect_stderr(err),
              mock.patch.object(pr.subprocess, "run", side_effect=PermissionError)):
            code, out = self.run_script()
        self.assertEqual((code, out), (2, ""))
        self.assertEqual(err.getvalue(), f"not a git repository that you can read: {self.repo}\n")

    def test_a_repo_in_a_folder_that_cannot_be_read_stops_the_run(self) -> None:
        repo = self.repo / "missing"
        with mock.patch.object(pr.os, "stat", side_effect=PermissionError):
            self.assertEqual(self.stopped("--repo", str(repo)),
                             f"--repo is not a folder: {repo}\n")

    def test_a_words_file_beside_the_scanned_subfolder_stops_the_run(self) -> None:
        sub = self.repo / "docs"
        sub.mkdir()
        inside = self.repo / "terms.txt"
        inside.write_text("Zanzibar\n", encoding="utf-8")
        self.assertEqual(self.stopped("--repo", str(sub), "--words", str(inside)),
                         "--words must be outside the repository, "
                         "so the list is never committed\n")

    def test_a_words_file_in_any_folder_of_the_repository_stops_the_run(self) -> None:
        tree = self.repo.parent / "tree"
        git(self.repo, "worktree", "add", "-q", str(tree))
        for repo in (self.repo, self.repo / ".git", tree):
            for inside in (self.repo / "terms.txt", self.repo / ".git" / "terms.txt",
                           tree / "terms.txt"):
                with self.subTest(repo=repo.name, inside=inside.parent.name):
                    inside.write_text("Zanzibar\n", encoding="utf-8")
                    self.assertEqual(self.stopped("--repo", str(repo), "--words", str(inside)),
                                     "--words must be outside the repository, "
                                     "so the list is never committed\n")

    def test_a_words_file_in_a_repository_named_by_a_relative_path_stops_the_run(self) -> None:
        bare = self.repo.parent / "bare.git"
        git(self.repo, "clone", "-q", "--bare", ".", str(bare))
        (bare / "terms.txt").write_text("Zanzibar\n", encoding="utf-8")
        with contextlib.chdir(self.repo.parent):
            self.assertIn("--words must be outside",
                          self.stopped("--repo", "bare.git", "--words", "bare.git/terms.txt"))

    def test_a_words_file_in_a_separate_git_folder_stops_the_run(self) -> None:
        apart, work = self.repo.parent / "apart", self.repo.parent / "work"
        git(self.repo, "clone", "-q", "--separate-git-dir", str(apart), ".", str(work))
        for folder in (apart, work):
            with self.subTest(folder.name):
                inside = folder / "terms.txt"
                inside.write_text("Zanzibar\n", encoding="utf-8")
                self.assertIn("--words must be outside",
                              self.stopped("--repo", str(work), "--words", str(inside)))

    def test_a_words_file_in_a_submodule_stops_the_run(self) -> None:
        (self.repo / "docs").mkdir()
        (self.repo / "docs" / "a.md").write_text("fine\n", encoding="utf-8")
        git(self.repo, "add", "docs/a.md")
        git(self.repo, "commit", "-q", "-m", "docs")
        outer = self.repo.parent / "outer"
        git(self.repo, "init", "-q", str(outer))
        git(outer, "-c", "protocol.file.allow=always", "submodule", "--quiet", "add",
            self.repo.as_posix(), "sub")
        for folder in (outer / "sub", outer / ".git" / "modules" / "sub"):
            with self.subTest(folder.parent.name):
                inside = folder / "terms.txt"
                inside.write_text("Zanzibar\n", encoding="utf-8")
                self.assertIn("--words must be outside",
                              self.stopped("--repo", str(outer / "sub" / "docs"),
                                           "--words", str(inside)))

    def test_a_words_file_in_a_submodule_with_a_linked_worktree_stops_the_run(self) -> None:
        outer, linked = self.repo.parent / "outer", self.repo.parent / "linked"
        git(self.repo, "init", "-q", str(outer))
        git(outer, "-c", "protocol.file.allow=always", "submodule", "--quiet", "add",
            self.repo.as_posix(), "sub")
        git(outer / "sub", "worktree", "add", "-q", str(linked))
        inside = outer / "sub" / "terms.txt"
        inside.write_text("Zanzibar\n", encoding="utf-8")
        self.assertIn("--words must be outside",
                      self.stopped("--repo", str(linked), "--words", str(inside)))

    def test_a_worktree_whose_folder_is_gone_does_not_stop_the_scan(self) -> None:
        linked = self.repo.parent / "linked"
        git(self.repo, "worktree", "add", "-q", str(linked))
        linked.rename(self.repo.parent / "moved")
        _, out = self.run_script("--words", str(self.words))
        self.assertIn("clean", self.line(out, "personal data and employer-name scrub"))

    def test_a_words_file_outside_works_for_a_subfolder_and_a_bare_repository(self) -> None:
        (self.repo / "docs").mkdir()
        bare = self.repo.parent / "bare.git"
        git(self.repo, "clone", "-q", "--bare", ".", str(bare))
        for repo in (self.repo / "docs", bare):
            with self.subTest(repo.name):
                _, out = self.run_script("--repo", str(repo), "--words", str(self.words))
                self.assertIn("clean", self.line(out, "personal data and employer-name scrub"))

    def test_a_words_file_inside_a_bare_repository_stops_the_run(self) -> None:
        bare = self.repo.parent / "bare.git"
        git(self.repo, "clone", "-q", "--bare", ".", str(bare))
        inside = bare / "terms.txt"
        inside.write_text("Zanzibar\n", encoding="utf-8")
        self.assertIn("--words must be outside",
                      self.stopped("--repo", str(bare), "--words", str(inside)))

    def test_help_gives_the_words_format(self) -> None:
        out = io.StringIO()
        with mock.patch.object(sys, "argv", ["x", "--help"]), contextlib.redirect_stdout(out):
            with self.assertRaises(SystemExit):
                pr.main()
        self.assertIn(" file of private terms, kept OUTSIDE the repo: one per line, or re: and a "
                      "regex --id-prefix PREFIX", " ".join(out.getvalue().split()))

    def found(self, *args: str) -> str:
        """The output of a run that must find the term."""
        code, out = self.run_script("--words", str(self.words), *args)
        self.assertIn("1 finding(s)", self.line(out, "personal data and employer-name scrub"))
        self.assertNotIn("zanzibar", out.lower())
        self.assertEqual(code, 2)  # the checks that were not requested
        return out

    def test_a_term_in_a_tag_message_is_found(self) -> None:
        git(self.repo, "tag", "-a", "v1", "-m", "First line\n\nfor Zanzibar Widgets")
        self.assertIn(" at v1 message\n", self.found())

    def test_a_tagger_name_is_searched(self) -> None:
        git(self.repo, "-c", "user.name=Zanzibar Widgets", "tag", "-a", "v1", "-m", "x")
        self.assertIn(" at v1 message\n", self.found())

    def test_a_private_tag_name_is_found_and_withheld(self) -> None:
        self.words.write_text("Zanzibar\n", encoding="utf-8")
        git(self.repo, "tag", "-a", "zanzibar", "-m", f"see {HOME}someone/x")
        out = self.found()
        self.assertIn(" at the name of ref 2 that `git for-each-ref` lists\n", out)
        self.assertIn(" at tag #1 (name withheld) message\n", out)

    def test_a_tagger_address_is_found(self) -> None:
        git(self.repo, "-c", "user.email=Xan@example.com", "tag", "-a", "v1", "-m", "x")
        git(self.repo, "-c", f"user.email={NOREPLY}", "tag", "-a", "v2", "-m", "x")
        _, out = self.run_script()
        self.assertIn("  email: 'xan@example.com' at v1\n", out)
        self.assertIn(", and 2 tag messages with ", out)

    def test_a_private_tag_name_is_withheld_beside_a_tagger_address(self) -> None:
        self.words.write_text("Zanzibar\n", encoding="utf-8")
        git(self.repo, "-c", "user.email=x@example.com", "tag", "-a", "zanzibar", "-m", "x")
        self.assertIn("  email: 'x@example.com' at tag #1 (name withheld)\n", self.found())

    def test_a_git_command_that_fails_is_never_clean(self) -> None:
        real = pr.run
        words = ("--words", str(self.words))
        git(self.repo, "tag", "-a", "in", "-m", "x")
        git(self.repo, "tag", "-a", "out", "-m", "x", "in")
        git(self.repo, "tag", "-d", "in")
        for field, check in (("refname", "personal email scrub"), ("refname", COMMITS),
                             ("/%h", COMMITS), ("commit %h", COMMITS), ("%cn", COMMITS),
                             ("tag", "personal email scrub"), ("tag", COMMITS), ("-t", COMMITS)):
            def run(cmd: list[str], cwd: Path | None = None, field: str = field):
                return (1, "") if field in cmd or field in cmd[-1] else real(cmd, cwd)

            with self.subTest(field), mock.patch.object(pr, "run", side_effect=run):
                code, out = self.run_script(*words)
                self.assertEqual(code, 2)
                self.assertIn(f"[{check}] NOT CHECKED: the check could not run\n", out)

    def test_github_that_answers_nothing_has_nothing_to_read(self) -> None:
        real = pr.run
        with mock.patch.object(pr.shutil, "which", return_value="gh"), mock.patch.object(
            pr, "run", side_effect=lambda c, cwd=None: (0, "") if c[0] == "gh" else real(c, cwd)
        ):
            _, out = self.run_script("--github", "owner/repo")
        self.assertIn("\n[PR and issue text review] clean\n", out)
        self.assertIn("\nread 0 pull requests and 0 issues: ", out)

    def test_a_term_in_a_file_name_is_found(self) -> None:
        # An empty file has no lines in the diff, so only its name can give it away.
        self.words.write_text("Zanzibar\n", encoding="utf-8")
        commit = self.commit("Zanzibar notes.md", "")
        self.assertIn(f" at {commit} the name of file #1\n", self.found("--exclude-path", "*"))

    def test_an_author_name_is_searched(self) -> None:
        git(self.repo, "config", "user.name", "Zanzibar Widgets")
        self.assertIn(f" at {self.commit('a.md', 'x')} message\n", self.found())

    def test_a_term_typed_while_merging_is_found_once(self) -> None:
        git(self.repo, "checkout", "-q", "-b", "side")
        side = self.commit("notes.md", "side\n" + f"{HOME}someone/x\n")
        git(self.repo, "checkout", "-q", "-")
        self.commit("notes.md", "main\n")
        subprocess.run(["git", "merge", "side"], cwd=self.repo, capture_output=True)
        text = f"Zanzibar Widgets\n{HOME}someone/x\n"
        merge = self.commit("notes.md", text, "Merge side")
        out = self.found()
        self.assertIn(f" at {merge} notes.md\n", out)
        # The line the side branch added belongs to its own commit only.
        self.assertIn(f"  path: '{HOME}someone' at {side} notes.md\n", out)

    def merge(self, name: str, *versions: bytes) -> str:
        """A merge of two commits that change `name`: the start, each side, and the result."""
        git(self.repo, "config", "core.autocrlf", "false")
        path = self.repo / name
        start, side, main, result = versions
        for data, before in ((start, ()), (side, ("checkout", "-q", "-b", "side")),
                             (main, ("checkout", "-q", "-"))):
            if before:
                git(self.repo, *before)
            path.write_bytes(data)
            git(self.repo, "add", "-A")
            git(self.repo, "commit", "-q", "-m", "x")
        subprocess.run(["git", "merge", "side"], cwd=self.repo, capture_output=True)
        path.write_bytes(result)
        git(self.repo, "add", "-A")
        git(self.repo, "commit", "-q", "-m", "x")
        return self.short("HEAD")

    def short(self, name: str) -> str:
        return subprocess.run(["git", "rev-parse", "--short", name], cwd=self.repo, check=True,
                              capture_output=True, text=True).stdout.strip()

    def test_a_term_typed_while_merging_is_found_in_a_file_git_calls_binary(self) -> None:
        (self.repo / ".gitattributes").write_text("*.bin -diff\n", encoding="utf-8")
        for name, code in (("a.bin", "utf-8"), ("b.md", "utf-16"), ("c.md", "utf-16-be")):
            with self.subTest(name):
                texts = ("a\n", "a\nside\n", "a\nmain\n", "a\nZanzibar Widgets\n")
                merge = self.merge(name, *(t.encode(code) for t in texts))
                self.assertIn(f"{merge} {name}", self.found())
                git(self.repo, "branch", "-D", "side")

    def test_a_term_typed_while_merging_utf_16_text_that_git_can_show_is_found(self) -> None:
        # No byte is zero, so git shows the lines, and one byte of the term is a line feed.
        self.words.write_text("\u4e0a\u6d77\n", encoding="utf-8")
        for code in ("utf-16-le", "utf-16-be"):
            with self.subTest(code):
                texts = ("", "\u4e02", "\u4e03", "\u4e0a\u6d77")
                merge = self.merge("a.md", *(f"\ufeff\u4e01\u3001{t}".encode(code) for t in texts))
                self.assertIn(f" at {merge} a.md", self.found())
                git(self.repo, "branch", "-D", "side")

    def test_a_merge_is_not_blamed_for_a_line_from_one_side(self) -> None:
        for name, side, main, result in (
            ("a.md", b"Zanzibar Widgets\n", b"main\n", b"Zanzibar Widgets\nmain\n"),
            ("b.md", b"Zanzibar Widgets\n", b"main\n", b"Zanzibar Widgets\n"),
            ("c.md", b"\0Zanzibar Widgets\n", b"\0main\n", b"\0Zanzibar Widgets\n\0main\n"),
        ):
            with self.subTest(name):
                merge = self.merge(name, b"start\n", side, main, result)
                out = self.found()
                self.assertIn(f"{self.short('side')} {name}", out)
                self.assertNotIn(f"{merge} {name}", out)
                git(self.repo, "branch", "-D", "side")

    def test_a_term_in_utf_16_is_found_whatever_its_letters(self) -> None:
        term = "\u0141ukasz \u017bak"
        self.words.write_text(f"{term}\n", encoding="utf-8")
        for code in ("utf-16-le", "utf-16-be"):
            for before in ("\ufeff", "\ufeffx\n", "\ufeffx\ny\n"):
                with self.subTest(code=code, before=before):
                    self.save("x", f=f"{before}{term}\nend\n".encode(code))
                    self.assertIn(f" at {self.short('HEAD')} f.md\n", self.found())
                    git(self.repo, "reset", "-q", "--soft", "HEAD~1")
        # No zero byte here, so only the mark at the start says what it is.
        term = "\u0416\u0430\u043a"
        self.words.write_text(f"{term}\n", encoding="utf-8")
        for code in ("utf-16-le", "utf-16-be"):
            with self.subTest(code):
                self.save("x", f=f"\ufeff{term}".encode(code))
                self.assertIn(f" at {self.short('HEAD')} f.md\n", self.found())
                git(self.repo, "reset", "-q", "--soft", "HEAD~1")

    def test_a_term_in_utf_16_is_found_after_an_odd_number_of_bytes(self) -> None:
        term = "\u4e0a\u6d77"
        self.words.write_text(f"{term}\n", encoding="utf-8")
        for code in ("utf-16-le", "utf-16-be"):
            with self.subTest(code):
                self.save("x", f=b"x\n\0" + f"{term}\n".encode(code))
                self.assertIn(f" at {self.short('HEAD')} f.md\n", self.found())
                git(self.repo, "reset", "-q", "--soft", "HEAD~1")

    def test_a_term_in_utf_16_is_found_when_git_cuts_a_letter_in_two(self) -> None:
        # One byte of these letters is a line feed, and a later change can start in the middle.
        texts = ("\ufeffa\n%s\n", "\ufeff%s", "a\n%s\nb")
        for term, old, shapes in (("\u4e0a\u6d77", "\u4e0a\u4eac", texts),
                                  ("\u040aegos", "\u040a", texts[:1])):
            self.words.write_text(f"{term}\n", encoding="utf-8")
            for code in ("utf-16-le", "utf-16-be"):
                for text in shapes:
                    with self.subTest(term=term, code=code, text=text):
                        self.save("x", f=(text % old).encode(code))
                        self.save("x", f=(text % term).encode(code))
                        self.assertIn(f" at {self.short('HEAD')} f.md\n", self.found())
                        git(self.repo, "reset", "-q", "--soft", "HEAD~2")

    def test_each_commit_that_adds_the_same_utf_16_text_is_named(self) -> None:
        self.words.write_text("\u4e0a\u6d77\n", encoding="utf-8")
        places = []
        for text in ("\u4e0a\u6d77", "b", "\u4e0a\u6d77"):
            self.save("x", f=f"\ufeffa\n{text}\n".encode("utf-16-le"))
            places.append(f" at {self.short('HEAD')} f.md")
        found = self.found()
        self.assertEqual([place in found for place in places], [True, False, True], found)

    def test_a_utf_16_file_that_can_be_read_only_in_part_is_never_clean(self) -> None:
        self.save("x", f="\ufeffa\n".encode("utf-16-le"))
        real = pr.run
        with mock.patch.object(pr, "run", side_effect=lambda c, cwd=None: (
                (1, "") if "blob" in c else real(c, cwd))):
            _, out = self.run_script("--words", str(self.words))
        self.assertIn(f"[{COMMITS}] NOT CHECKED: the check could not run\n", out)

    def test_a_term_in_an_address_is_found(self) -> None:
        self.words.write_text("Zanzibar\n", encoding="utf-8")
        address = "1+zanzibar@users.noreply.github.com"
        for field in ("author", "committer"):
            with self.subTest(field):
                git(self.repo, "-c", f"{field}.email={address}", "commit", "-q", "--allow-empty",
                    "-m", "x")
                self.assertIn(f" at {self.short('HEAD')} message\n", self.found())
                _, out = self.run_script("--words", str(self.words), "--allow-email", address)
                self.assertIn(f"[{COMMITS}] clean\n", out)
                git(self.repo, "reset", "-q", "--soft", "HEAD~1")
        git(self.repo, "-c", f"user.email={address}", "tag", "-a", "v1", "-m", "x")
        self.assertIn(" at v1 message\n", self.found())
        _, out = self.run_script("--words", str(self.words), "--allow-email", address)
        self.assertIn(f"[{COMMITS}] clean\n", out)

    def test_each_tag_message_is_read_once(self) -> None:
        for name, target in (("in", "HEAD"), ("out", "in"), ("out2", "in")):
            git(self.repo, "tag", "-a", name, "-m", "x", target)
        for _ in ("the inner tag has a name", "it has none"):
            _, out = self.run_script()
            self.assertIn(", and 3 tag messages with ", out)
            subprocess.run(["git", "tag", "-d", "in"], cwd=self.repo, capture_output=True)

    def test_the_name_in_a_tag_behind_a_tag_is_read(self) -> None:
        self.words.write_text("Zanzibar\n", encoding="utf-8")
        git(self.repo, "tag", "-a", "zanzibar", "-m", "x")
        git(self.repo, "tag", "-a", "out", "-m", "x", "zanzibar")
        inner = self.plumb("rev-parse", "zanzibar")[:10]
        git(self.repo, "tag", "-d", "zanzibar")
        self.assertIn(f" at tag {inner} behind out message\n", self.found())

    def test_a_tag_behind_a_tag_goes_by_its_own_name(self) -> None:
        # Whichever of the two git lists first, and also when both hold the term.
        for outer, inner in (("a-out", "z-in"), ("z-out", "a-in")):
            for text in ("x", "Zanzibar Widgets"):
                with self.subTest(outer=outer, text=text):
                    git(self.repo, "-c", "user.email=ana@example.com", "tag", "-a", inner, "-m",
                        "Zanzibar Widgets")
                    git(self.repo, "-c", f"user.email={NOREPLY}", "tag", "-a", outer, "-m", text,
                        inner)
                    out = self.found()
                    self.assertIn(f"  email: 'ana@example.com' at {inner}\n", out)
                    self.assertIn(f"{inner} message", out)
                    self.assertEqual(f"{outer} message" in out, text != "x", out)
                    git(self.repo, "tag", "-d", inner, outer)

    def test_every_ref_that_leads_to_a_tag_is_named(self) -> None:
        git(self.repo, "-c", "user.email=ana@example.com", "tag", "-a", "in", "-m",
            "Zanzibar Widgets")
        inner = self.plumb("rev-parse", "in")
        git(self.repo, "update-ref", "refs/tags/same", inner)
        for outer in ("out", "out2"):
            git(self.repo, "tag", "-a", outer, "-m", "x", "in")
        for one, two in (("in", "same"), (f"tag {inner[:10]} behind out",
                                          f"tag {inner[:10]} behind out2")):
            out = self.found()
            self.assertIn(f" at {one} message (+1 more)\n      also at {two} message\n", out)
            self.assertIn(f" at {one} (+1 more)\n      also at {two}\n", out)
            self.assertIn(", and 3 tag messages with ", out)
            subprocess.run(["git", "tag", "-d", "in", "same"], cwd=self.repo, capture_output=True)

    def test_a_private_name_is_withheld_for_a_tag_behind_it(self) -> None:
        self.words.write_text("re:^zanzibar\nWidgets\n", encoding="utf-8")
        git(self.repo, "tag", "-a", "in", "-m", "Widgets")
        inner = self.plumb("rev-parse", "in")[:10]
        git(self.repo, "tag", "-a", "zanzibar", "-m", "x", "in")
        git(self.repo, "tag", "-d", "in")
        _, out = self.run_script("--words", str(self.words))
        self.assertIn(f" at tag {inner} behind tag #1 (name withheld) message\n", out)
        self.assertNotIn("zanzibar", out)

    def test_a_term_at_either_end_of_each_part_of_a_tag_is_read(self) -> None:
        # A tag's own name, its tagger and its message must stay apart, or a term that starts or
        # ends one of them would run into the next word.
        self.words.write_text("Zanzibar\n", encoding="utf-8")
        term = "Zanzibar"
        for case, (tag, tagger, message) in enumerate(
            ((term, "a", "x"), ("t", f"{term} a", "x"), ("t", f"a {term}", "x"), ("t", "a", term))
        ):
            for behind in (True, False):
                name = f"{tag}{case}{behind}" if tag != term else term
                with self.subTest(tag=tag, tagger=tagger, message=message, behind=behind):
                    who = f"user.name={tagger}"
                    git(self.repo, "-c", who, "tag", "-a", name, "-m", message)
                    if behind:  # read through another tag, once its own name is gone
                        git(self.repo, "tag", "-a", "v1", "-m", "x", name)
                    else:  # read by itself, under another name
                        git(self.repo, "update-ref", "refs/tags/v1", f"refs/tags/{name}")
                    made = self.plumb("rev-parse", name)[:10]
                    place = f"tag {made} behind v1" if behind else "v1"
                    git(self.repo, "tag", "-d", name)
                    self.assertIn(f" at {place} message\n", self.found())
                    git(self.repo, "tag", "-d", "v1")

    def test_a_file_made_while_merging_is_read(self) -> None:
        self.words.write_text("Zanzibar\nre:QX\\d+\n", encoding="utf-8")
        git(self.repo, "checkout", "-q", "-b", "side")
        self.commit("side.md", "x")
        git(self.repo, "checkout", "-q", "-")
        git(self.repo, "merge", "-q", "--no-ff", "--no-commit", "side")
        (self.repo / "Zanzibar.md").write_bytes(b"\0QX77\n")
        merge = self.commit("side.md", "x")
        _, out = self.run_script("--words", str(self.words))
        self.assertIn(f"line 2 of the --words file at {merge} file #1 (name withheld)\n", out)

    def test_a_path_in_utf_16_is_printed_as_plain_text(self) -> None:
        self.save("x", f=f"x\n{HOME}someone/x\n".encode("utf-16"))
        _, out = self.run_script()
        self.assertIn(f"\n      {HOME}someone/x\n", out)

    def test_a_tag_holds_a_name_of_its_own(self) -> None:
        self.words.write_text("Zanzibar\n", encoding="utf-8")
        git(self.repo, "tag", "-a", "zanzibar", "-m", "x")
        git(self.repo, "update-ref", "refs/tags/v1", "refs/tags/zanzibar")
        git(self.repo, "tag", "-d", "zanzibar")
        self.assertIn(" at v1 message\n", self.found())

    def test_a_term_with_a_stray_nul_inside_is_found(self) -> None:
        self.words.write_text("Zanzibar\n", encoding="utf-8")
        self.save("x", f=b"a Zan\0zibar b\n")
        self.assertIn(" f.md\n", self.found())

    def test_a_term_between_two_nuls_is_found(self) -> None:
        # A built program keeps its names this way.
        self.words.write_text("Zanzibar\n", encoding="utf-8")
        self.save("x", f=b"\x7fELF\0name\0Zanzibar\0next\0\n")
        self.assertIn(" f.md\n", self.found())

    def tag_object(self, target: str, kind: str, name: str, address: str = NOREPLY) -> str:
        return (f"object {target}\ntype {kind}\ntag {name}\n"
                f"tagger Some One <{address}> 1700000000 +0000\n\n")

    def test_a_tag_message_is_read_past_a_nul(self) -> None:
        head = self.plumb("rev-parse", "HEAD")
        tag = self.tag_object(head, "commit", "v9") + "x\0Zanzibar Widgets\n"
        made = self.plumb("hash-object", "-t", "tag", "--literally", "-w", "--stdin", input=tag)
        self.plumb("update-ref", "refs/tags/v9", made)
        self.assertIn(" at v9 message\n", self.found())

    def test_a_broken_tag_stops_the_run_with_2(self) -> None:
        def store(kind: str, body: str) -> str:
            return self.plumb("hash-object", "-t", kind, "--literally", "-w", "--stdin", input=body)

        head = self.plumb("rev-parse", "HEAD")
        raw = self.plumb("cat-file", "commit", "HEAD")
        for gone in ("object", "tag"):
            tag = re.sub(f"^{gone} .*\n", "", self.tag_object(head, "commit", "v9"), flags=re.M)
            outer = store("tag", self.tag_object(store("tag", tag + "x\n"), "tag", "outer") + "x\n")
            kept = "mergetag " + (tag + "x").replace("\n", "\n ")
            merge = store("commit", raw.replace("\n\n", f"\n{kept}\n\n", 1) + "\n")
            for ref, made in (("refs/tags/outer", outer), ("refs/heads/b", merge)):
                with self.subTest(gone=gone, ref=ref):
                    self.plumb("update-ref", ref, made)
                    with self.assertRaises(SystemExit) as stopped:
                        self.run_script()
                    self.assertEqual(stopped.exception.code, 2)
                self.plumb("update-ref", "-d", ref)

    def test_a_signed_tag_kept_in_a_merge_is_read(self) -> None:
        head = self.plumb("rev-parse", "HEAD")
        tag = self.tag_object(head, "commit", "v9", "xan@example.com") + "for Zanzibar Widgets\n"
        raw = self.plumb("cat-file", "commit", "HEAD")
        kept = "mergetag " + tag.rstrip("\n").replace("\n", "\n ")
        kept += "\n" + kept  # a merge can keep more than one
        made = self.plumb("hash-object", "-t", "commit", "-w", "--stdin",
                          input=raw.replace("\n\n", f"\n{kept}\n\n", 1) + "\n")
        self.plumb("update-ref", "HEAD", made)
        self.commit("a.md", "x")  # the newest commit is not the only one looked at
        git(self.repo, "config", "log.decorate", "full")
        one, two = (f"tag {n} kept in commit {made}" for n in (1, 2))
        out = self.found()
        self.assertIn(f" at {one} message (+1 more)\n      also at {two} message\n", out)
        self.assertIn(f"  email: 'xan@example.com' at {one} (+1 more)\n      also at {two}\n", out)
        self.assertIn(", and 2 tag messages with ", out)
        self.assertIn("] clean", self.line(self.run_script("--allow-email", "xan@example.com")[1],
                                           "personal email scrub"))

    def test_a_ref_that_does_not_lead_to_a_commit_is_never_clean(self) -> None:
        blob = self.plumb("hash-object", "-w", "--stdin", input="Zanzibar Widgets\n")
        tree = self.plumb("rev-parse", "HEAD^{tree}")
        self.plumb("update-ref", "refs/tags/light", blob)
        inner = self.plumb("mktag", input=self.tag_object(tree, "tree", "inner") + "x\n")
        outer = self.plumb("mktag", input=self.tag_object(inner, "tag", "outer") + "x\n")
        self.plumb("update-ref", "refs/tags/outer", outer)
        git(self.repo, "tag", "-a", "fine", "-m", "x")
        args = ("--words", str(self.words), "--id-pattern", "QQ-1", "--github", "o/r")
        code, out = self.run_script(*args, github_clean=True)
        self.assertEqual(code, 2, out)
        self.assertEqual([x for x in out.splitlines() if x.startswith("[ref")], [
            "[ref to a blob] NOT CHECKED: look at what light points to yourself",
            "[ref to a tree] NOT CHECKED: look at what outer points to yourself",
        ])
        self.words.write_text("light\n", encoding="utf-8")
        self.assertIn(" what ref #1 (name withheld) points ", self.run_script(*args[:2])[1])

    def test_a_grafts_file_does_not_hide_a_commit(self) -> None:
        self.commit("a.md", "x", "Zanzibar Widgets")
        self.commit("a.md", "y")
        info = self.repo / ".git" / "info"
        info.mkdir(exist_ok=True)
        (info / "grafts").write_text(self.plumb("rev-parse", "HEAD") + "\n", encoding="utf-8")
        self.found()

    def test_an_allowed_path_is_not_a_finding(self) -> None:
        (self.repo / f"src{HOME}parts").mkdir(parents=True)
        self.commit(f"src{HOME}parts/i.ts", "x")
        windows = "C:" + "\\Users\\Parts"
        self.commit("a.md", f"{HOME}parts/x {windows} {HOME}someone/x\n")
        _, out = self.run_script()
        self.assertIn("] 3 finding(s)", self.line(out, "private path scrub"))
        # The other path on that line is still found once this one is allowed.
        for allowed in (f"{HOME}parts/", "home/Parts"):  # one shell rewrites a leading slash
            _, out = self.run_script("--allow-path", allowed, "--allow-path",
                                     windows.replace("\\", "\\\\").lower())
            self.assertIn("] 1 finding(s)", self.line(out, "private path scrub"))
            self.assertIn(f"  path: '{HOME}someone' at ", out)

    def test_a_path_that_starts_where_an_allowed_one_ends_is_found(self) -> None:
        self.commit("a.md", f"x {HOME}parts{HOME}someone/notes\n")
        _, out = self.run_script("--allow-path", f"{HOME}parts/")
        self.assertIn(f"  path: '{HOME}someone' at ", out)

    def test_a_path_that_starts_inside_an_allowed_one_is_found(self) -> None:
        self.commit("a.md", f"{HOME}home/someone/notes\n")
        _, out = self.run_script("--allow-path", f"{HOME}home/")
        self.assertIn(f"  path: '{HOME}someone' at ", out)

    def test_a_path_that_starts_at_the_second_character_of_an_allowed_one_is_found(self) -> None:
        self.commit("a.md", "z/q\n")
        _, out = self.run_script("--path-pattern", "z/|/q", "--allow-path", "z")
        self.assertIn("] 1 finding(s)", self.line(out, "private path scrub"))

    def test_a_path_after_an_allowed_one_with_backslashes_is_found(self) -> None:
        self.commit("a.md", "\\zq1\\zq2\\\n")
        _, out = self.run_script("--path-pattern", r"\\zq[0-9]\\", "--allow-path", "zq1")
        self.assertIn("] 1 finding(s)", self.line(out, "private path scrub"))

    def test_an_allowed_path_does_not_allow_a_shorter_name(self) -> None:
        self.commit("a.md", f"{HOME}ma/\n")
        _, out = self.run_script("--allow-path", f"{HOME}maX/")
        self.assertIn(f"  path: '{HOME}ma' at ", out)

    def test_an_allowed_path_that_does_not_end_in_a_slash_leaves_nothing_behind(self) -> None:
        self.commit("a.md", "zq9\n")
        _, out = self.run_script("--path-pattern", "[z9q]+", "--allow-path", "zq9")
        self.assertIn("] clean", self.line(out, "private path scrub"))

    def test_an_empty_allowed_path_does_not_stop_the_scan(self) -> None:
        self.commit("a.md", "zq9\n")
        for allowed in ("", "/"):
            _, out = self.run_script("--path-pattern", "(?:zq8)?", "--allow-path", allowed)
            self.assertIn("] 1 finding(s)", self.line(out, "private path scrub"))

    def test_a_match_right_after_an_empty_one_is_found(self) -> None:
        self.commit("a.md", "xzq9\n")
        _, out = self.run_script("--path-pattern", "(?:zq9)?")
        self.assertIn("  path: 'zq9' at ", out)

    def test_a_home_folder_at_the_top_of_the_repo_is_found(self) -> None:
        (self.repo / "home/someone").mkdir(parents=True)
        commit = self.commit("home/someone/n", "home/other/x\n")  # in a file it is only text
        _, out = self.run_script()
        self.assertIn("] 1 finding(s)", self.line(out, "private path scrub"))
        self.assertIn(f"  path: '{HOME}someone' at {commit} the name of file #1\n", out)
        _, out = self.run_script("--allow-path", f"{HOME}someone/")
        self.assertIn("] clean", self.line(out, "private path scrub"))

    def test_a_file_moved_out_of_an_excluded_folder_is_read(self) -> None:
        self.words.write_text("Zanzibar\n", encoding="utf-8")
        (self.repo / "t").mkdir()
        self.commit("t/f", "Zanzibar\n")
        git(self.repo, "mv", "t/f", "g")
        commit = self.commit("a.md", "x")
        self.assertIn(f" at {commit} g\n", self.found("--exclude-path", "t/*"))

    def test_an_allowed_path_can_be_written_with_either_kind_of_accent(self) -> None:
        user = "C:" + "\\Users\\Zo"
        self.commit("a.md", f"{user}e\u0308\\x\n")
        for accent in ("e\u0308", "\u00eb"):
            _, out = self.run_script("--allow-path", user + accent)
            self.assertIn("] clean", self.line(out, "private path scrub"))

    def test_a_term_beside_an_underscore_in_a_name_is_found(self) -> None:
        self.words.write_text("Zanzibar\n", encoding="utf-8")
        commit = self.commit("zanzibar_report.txt", "")
        self.assertIn(f" at {commit} the name of file #1\n", self.found())
        git(self.repo, "reset", "-q", "--soft", "HEAD~1")
        git(self.repo, "branch", "my_zanzibar")
        self.assertIn(" at the name of ref ", self.found())

    def test_each_ref_with_a_term_in_its_name_is_counted(self) -> None:
        self.words.write_text("Zanzibar\n", encoding="utf-8")
        for name in ("aaa", "zanzibar-0", "zanzibar-1"):
            git(self.repo, "tag", name)
        self.assertIn(
            " at the name of ref 3 that `git for-each-ref` lists (+1 more)\n"
            "      also at the name of ref 4 that `git for-each-ref` lists\n", self.found())

    def test_a_control_character_in_a_tag_message_does_not_stop_the_scan(self) -> None:
        git(self.repo, "tag", "-a", "v1", "-m", "a\x01b Zanzibar Widgets")
        self.assertIn(" at v1 message\n", self.found())

    def test_a_tag_that_another_tag_points_to_is_read(self) -> None:
        mail = "user.email=ana@example.com"
        git(self.repo, "-c", mail, "tag", "-a", "in", "-m", "one\n\nZanzibar Widgets")
        git(self.repo, "tag", "-a", "mid", "-m", "x", "in")
        git(self.repo, "tag", "-a", "out", "-m", "x", "mid")
        place = f"tag {self.plumb('rev-parse', 'in')[:10]} behind out"
        git(self.repo, "tag", "-d", "in", "mid")
        out = self.found()
        self.assertIn(f" at {place} message\n", out)
        self.assertIn(f"  email: 'ana@example.com' at {place}\n", out)
        self.assertIn(", and 3 tag messages with ", out)

    def test_every_commit_with_a_finding_is_named(self) -> None:
        # The first line is in the diff twice for one commit, which counts as one place.
        commits = [self.commit(f"{n}.md", "Zanzibar Widgets\n" * 2) for n in "abc"]
        out = self.found()
        places = [f"{c} {n}.md" for c, n in zip(commits, "abc", strict=True)]
        self.assertRegex(out, r"\(\+2 more\)\n      also at [^,X\n]+, [^,X\n]+\n")
        for place in places:
            self.assertEqual(out.count(place), 1, out)

    def test_a_message_line_that_looks_like_a_diff_is_searched(self) -> None:
        starts = ("--- ", "+++ b/", "@@ ", "diff --git ", "index ", "commit ")
        commits = [self.commit("notes.md", s, f"x\n\n{s}Zanzibar Widgets") for s in starts]
        out = self.found()
        for start, commit in zip(starts, commits, strict=True):
            self.assertIn(f"{commit} message", out, start)

    def test_added_lines_that_look_like_a_diff_are_searched(self) -> None:
        text = "++ b/other.md\n@@ x\nZanzibar Widgets\n"
        commit = self.commit("notes.md", text)
        self.assertIn(f" at {commit} notes.md\n", self.found())

    def test_text_git_would_not_show_plainly_is_searched(self) -> None:
        term = "Zanzibar Widgets"
        self.words.write_text(f"{term}\nCaf\u00e9 Zanzibar\n", encoding="utf-8")
        (self.repo / ".gitattributes").write_text("*.bin -diff\n", encoding="utf-8")
        files = {
            "a.bin": term.encode(),
            "b.md": b"\0\1" + term.encode(),
            "c.md": term.encode("utf-16"),
            "d.md": b"x\r" + term.encode() + b"\ry",
            "e.md": "Caf\u00e9 Zanzibar".encode("cp1252"),
            "f g.md": term.encode(),
            "caf\u00e9.md": term.encode(),
        }
        for name, data in files.items():
            (self.repo / name).write_bytes(data)
        commit = self.commit("notes.md", "x")
        _, out = self.run_script("--words", str(self.words))
        for name in files:
            self.assertIn(f"{commit} {name}", out)

    def test_the_users_own_git_settings_do_not_hide_a_term(self) -> None:
        commit = self.commit("notes.md", "Zanzibar Widgets\n")
        for key in ("diff.noprefix", "diff.mnemonicPrefix", "log.showSignature"):
            git(self.repo, "config", key, "true")
        git(self.repo, "config", "color.ui", "always")
        git(self.repo, "config", "diff.external", "true")
        self.assertIn(f" at {commit} notes.md\n", self.found())

    def test_a_submodule_path_is_read_whatever_the_settings(self) -> None:
        self.words.write_text("Zanzibar\n", encoding="utf-8")
        head = subprocess.run(["git", "rev-parse", "HEAD"], cwd=self.repo, check=True,
                              capture_output=True, text=True).stdout.strip()
        git(self.repo, "update-index", "--add", "--cacheinfo", f"160000,{head},Zanzibar")
        git(self.repo, "commit", "-q", "-m", "x")
        git(self.repo, "config", "diff.ignoreSubmodules", "all")
        self.assertIn(f" at {self.short('HEAD')} the name of file #1", self.found())

    def test_a_message_is_read_whatever_encoding_the_user_asks_for(self) -> None:
        self.words.write_text("\u0141ukasz\n", encoding="utf-8")
        self.save("\u0141ukasz")
        git(self.repo, "config", "i18n.logOutputEncoding", "ISO-8859-2")
        self.assertIn(f" at {self.short('HEAD')} message\n", self.found())

    def test_a_merged_file_that_git_calls_binary_can_be_excluded(self) -> None:
        texts = (b"\0a\n", b"\0a\nside\n", b"\0a\nmain\n", b"\0Zanzibar Widgets\n")
        self.merge("odd \u00e9.md", *texts)
        _, out = self.run_script("--words", str(self.words), "--exclude-path", "odd \u00e9.md")
        self.assertIn(f"[{COMMITS}] clean\n", out)

    def test_a_merged_file_that_can_not_be_read_is_never_clean(self) -> None:
        self.merge("a.md", b"\0a\n", b"\0side\n", b"\0main\n", b"\0b\n")
        real = pr.run
        with mock.patch.object(pr, "run", side_effect=lambda c, cwd=None: (
                (1, "") if "blob" in c else real(c, cwd))):
            _, out = self.run_script("--words", str(self.words))
        self.assertIn(f"[{COMMITS}] NOT CHECKED: the check could not run\n", out)

    def put(self, content: bytes | str | None) -> None:
        """Stage f as these bytes, as a submodule at this commit ID, or as no file."""
        git(self.repo, "rm", "-q", "--cached", "--ignore-unmatch", "f")
        if (self.repo / "f").is_dir():  # git makes an empty folder for a submodule
            (self.repo / "f").rmdir()
        if isinstance(content, str):
            git(self.repo, "update-index", "--add", "--cacheinfo", f"160000,{content},f")
        elif content is not None:
            (self.repo / "f").write_bytes(content)
            git(self.repo, "add", "f")

    def test_a_deleted_file_or_a_submodule_does_not_stop_the_scan(self) -> None:
        sub, sub2, sub3 = ("1" * 40, "2" * 40, "3" * 40)
        term = b"\0Zanzibar Widgets\n"
        for start, side, main, result in (
            (b"\0a", b"\0b", b"\0c", None),
            ("\ufeffa".encode("utf-16-le"), "\ufeffb".encode("utf-16-le"),
             "\ufeffc".encode("utf-16-le"), None),
            (b"\0a", b"\0b", b"\0c", sub),
            (b"\0a", b"b\n", b"c\n", sub),
            (b"\0a", sub, b"\0c", term),
            (b"\0a", b"\0b", sub, term),
            (sub, sub2, sub3, term),
            (sub, term, sub3, sub2),
            (None, None, None, term),
        ):
            with self.subTest(start=start, side=side, main=main, result=result):
                self.put(start)
                git(self.repo, "commit", "-q", "--allow-empty", "-m", "start")
                git(self.repo, "checkout", "-q", "-b", "side")
                self.put(side)
                git(self.repo, "commit", "-q", "--allow-empty", "-m", "side")
                added = self.short("HEAD")
                git(self.repo, "checkout", "-q", "-f", "-")
                self.put(main)
                git(self.repo, "commit", "-q", "--allow-empty", "-m", "main")
                git(self.repo, "merge", "-q", "--no-commit", "--no-ff", "-s", "ours", "side")
                self.put(result)
                git(self.repo, "commit", "-q", "-m", "merge")
                want = self.short("HEAD") if result == term else added if side == term else None
                _, out = self.run_script("--words", str(self.words))
                git(self.repo, "reset", "-q", "HEAD~3")
                (self.repo / "f").unlink(missing_ok=True)
                git(self.repo, "branch", "-D", "side")
                self.assertIn(f" at {want} f\n" if want else f"[{COMMITS}] clean\n", out)

    def test_a_term_in_utf_16_is_not_shown_beside_a_path(self) -> None:
        self.words.write_text("\u0141ukasz\n", encoding="utf-8")
        self.save("x", f=f"\ufeff{HOME}someone/x \u0141ukasz\n".encode("utf-16-le"))
        out = self.found()
        self.assertIn(f"path: {pr.WITHHELD} at ", out)
        self.assertNotIn("ukasz", out)

    def test_a_replaced_commit_is_read_as_it_was(self) -> None:
        commit = self.commit("a.md", "x", "Zanzibar Widgets")
        git(self.repo, "replace", "HEAD", "HEAD~1")
        self.assertIn(f" at {commit} message\n", self.found())

    def test_a_finding_in_a_signed_commit_names_that_commit(self) -> None:
        git(self.repo, "commit", "-q", "--allow-empty", "-m", "Zanzibar Widgets")
        raw = subprocess.run(["git", "cat-file", "commit", "HEAD"], cwd=self.repo, check=True,
                             capture_output=True).stdout
        sig = b"gpgsig -----BEGIN SSH SIGNATURE-----\n x\n -----END SSH SIGNATURE-----\n\n"
        signed = raw.replace(b"\n\n", b"\n" + sig, 1)
        made = subprocess.run(["git", "hash-object", "-t", "commit", "-w", "--stdin"],
                              cwd=self.repo, input=signed, check=True, capture_output=True)
        commit = made.stdout.decode().strip()
        git(self.repo, "update-ref", "HEAD", commit)
        git(self.repo, "config", "log.showSignature", "true")
        shown = subprocess.run(["git", "log", "-1", "--format=%s"], cwd=self.repo, check=True,
                               capture_output=True).stdout
        self.assertNotEqual(shown, b"Zanzibar Widgets\n", "git shows no signature here, so this tests nothing")
        self.assertIn(commit[:7], self.found())

    def test_the_first_commit_is_read_whatever_the_settings(self) -> None:
        git(self.repo, "config", "log.showRoot", "false")
        self.commit("notes.md", "Zanzibar Widgets\n")
        git(self.repo, "checkout", "-q", "--orphan", "new")
        root = self.commit("notes.md", "Zanzibar Widgets\n")
        self.assertIn(f"{root} notes.md", self.found())

    def test_excluded_files_are_skipped(self) -> None:
        self.commit("skip me.md", "Zanzibar Widgets\n")
        _, out = self.run_script("--words", str(self.words), "--exclude-path", "skip me.md")
        self.assertIn("] clean", self.line(out, "personal data and employer-name scrub"))
        self.assertIn("\nread only the names of files matching --exclude-path\n", out)

    def test_the_output_ends_with_what_was_read(self) -> None:
        git(self.repo, "tag", "-a", "v1", "-m", "x")
        self.commit("a.md", "x")
        with self.github([{"number": 1}, {"number": 2}], [{"number": 3}]):
            _, out = self.run_script("--github", "owner/repo")
        self.assertTrue(
            out.endswith(
                "\nread 2 commits: messages, names and addresses of authors and committers, file "
                "names, and added lines (also those typed while merging), as UTF-8, Windows-1252 "
                "or UTF-16 text\n"
                "read 2 branch and tag names, and 1 tag messages with the name and address of "
                "their tagger\n"
                "read 2 pull requests and 1 issues: titles, bodies, conversation comments, review "
                "summaries, pull request branch names, and review comments on lines with the file "
                "name and code above them\n"
                "Nothing else was read. Look at the rest yourself.\n"
            ),
            out,
        )

    def test_a_review_comment_on_a_line_is_read(self) -> None:
        comments = [(7, "fine", "@@ -1 +1 @@", "a.md"), (8, None, None, "a.md"),
                    (12, "for Zanzibar Widgets", "", "a.md")]
        with self.github(comments=comments):
            code, out = self.run_script("--words", str(self.words), "--id-pattern", "ABC",
                                        "--github", "owner/repo")
        self.assertEqual(code, 1)
        self.assertIn("[PR and issue text review] 1 finding(s)\n", out)
        self.assertIn(" of the --words file at pr #12 comment on a line\n", out)

    def test_the_code_above_a_review_comment_is_read(self) -> None:
        for words in ("Zanzibar", "re:^Zanzibar"):
            self.words.write_text(words + "\n", encoding="utf-8")
            hunk = "@@ -0,0 +1,2 @@\n+a line\n+Zanzibar Widgets"
            with self.subTest(words), self.github(comments=[(12, "take it out", hunk, "a.md")]):
                code, out = self.run_script("--words", str(self.words), "--id-pattern", "ABC",
                                            "--github", "owner/repo")
                self.assertEqual(code, 1)
                self.assertIn(" of the --words file at pr #12 code above a comment\n", out)

    def test_the_file_name_above_a_review_comment_is_read(self) -> None:
        comments = [(12, "take it out", None, "Zanzibar Widgets.md"), (13, "", "", "home/joe/x")]
        with self.github(comments=comments):
            _, out = self.run_script("--words", str(self.words), "--github", "owner/repo")
        self.assertIn(" of the --words file at pr #12 file name above a comment\n", out)
        self.assertIn("pr #13 file name above a comment", out)

    def test_the_branch_name_of_a_pull_request_is_read(self) -> None:
        self.words.write_text("Zanzibar\n", encoding="utf-8")
        with self.github([{"number": 4, "headRefName": "fix-Zanzibar-page"}]):
            _, out = self.run_script("--words", str(self.words), "--github", "owner/repo")
        self.assertIn(" of the --words file at pr #4 branch name\n", out)

    def test_a_long_thread_is_read_past_its_first_page(self) -> None:
        fine = [{"body": "fine"}] * 100
        for kind, part in (("pr", "comments"), ("pr", "reviews"), ("issue", "comments")):
            given = {kind + "s": [{"number": 3, part: fine}],
                     "whole": {part: [*fine, {"body": "for Zanzibar Widgets"}]}}
            with self.subTest(kind=kind, part=part):
                with self.github(**given) as calls:
                    _, out = self.run_script("--words", str(self.words), "--github", "owner/repo")
                self.assertIn(f" of the --words file at {kind} #3 comment\n", out)
                self.assertIn(f"gh {kind} view 3 -R owner/repo --json {part}",
                              [" ".join(c) for c in calls])
                with self.github(**given, fails="view"):
                    code, out = self.run_script("--github", "owner/repo")
                self.assertEqual(code, 2)
                self.assertIn(
                    "[PR and issue text review] NOT CHECKED: the check could not run\n", out)

    def test_a_thread_shorter_than_a_page_is_not_fetched_again(self) -> None:
        with self.github([{"number": 3, "comments": [{"body": "fine"}] * 99}]) as calls:
            self.run_script("--github", "owner/repo")
        self.assertNotIn("view", [c[2] for c in calls])

    def test_github_text_that_can_not_be_read_whole_is_not_checked(self) -> None:
        many = [{"number": n} for n in range(pr.LIMIT)]
        cases = {"pr": {}, "issue": {}, "api": {}, "too many": {"prs": many},
                 "too many issues": {"issues": many}}
        for name, given in cases.items():
            with self.subTest(name), self.github(**given, fails=name):
                code, out = self.run_script("--github", "owner/repo")
                self.assertEqual(code, 2)
                for check in ("PR and issue text review", "pull request commits"):
                    self.assertIn(f"[{check}] NOT CHECKED: the check could not run\n", out)
                self.assertNotIn("pull requests and", out)

    def test_one_item_below_the_limit_is_read(self) -> None:
        with mock.patch.object(pr, "LIMIT", 2), self.github([{"number": 1}]):
            _, out = self.run_script("--github", "owner/repo")
        self.assertIn("[PR and issue text review] clean\n", out)

    def test_what_github_is_asked_for(self) -> None:
        with self.github() as calls:
            _, out = self.run_script("--github", "owner/repo")
        text = "number,title,body,comments"
        self.assertEqual([" ".join(c) for c in calls], [
            f"gh pr list -R owner/repo --state all --limit 5000 --json {text},reviews,headRefOid"
            ",headRefName",
            f"gh issue list -R owner/repo --state all --limit 5000 --json {text}",
            "gh api --paginate repos/owner/repo/pulls/comments?per_page=100 "
            "--jq .[] | {body, path, diff_hunk, pull_request_url}",
        ])
        _, out = self.run_script()
        for check in ("PR and issue text review", "pull request commits"):
            self.assertIn(
                f"[{check}] NOT CHECKED: not requested (pass --github OWNER/REPO)\n", out)

    def test_a_clone_whose_commits_can_not_be_listed_is_not_checked(self) -> None:
        with self.github(fails="rev-list"):
            code, out = self.run_script("--github", "owner/repo")
        self.assertEqual(code, 2)
        self.assertIn("[pull request commits] NOT CHECKED: the check could not run\n", out)

    def test_a_clone_with_only_pull_request_commits_is_checked(self) -> None:
        heads = subprocess.run(["git", "rev-list", "--all"], cwd=self.repo, check=True,
                               capture_output=True, text=True).stdout.split()
        with self.github([{"number": n, "headRefOid": h} for n, h in enumerate(heads)]):
            _, out = self.run_script("--github", "owner/repo")
        self.assertIn("[pull request commits] in this clone", out)

    def test_a_pull_request_commit_this_clone_lacks_is_not_checked(self) -> None:
        with self.github([{"number": 1}, {"number": 2, "headRefOid": "0" * 40}]):
            code, out = self.run_script("--words", str(self.words), "--id-pattern", "ABC",
                                        "--github", "owner/repo")
        self.assertEqual(code, 2)
        self.assertIn(
            "[pull request commits] NOT CHECKED: this clone lacks some of them. Run this, then "
            "scan again:\n"
            '  git fetch origin "+refs/pull/*/head:refs/remotes/origin/pull/*"\n'
            "  In a clone of a fork, put the main repo's address in place of the first `origin`.\n",
            out,
        )

    def test_the_printed_fetch_command_brings_in_pull_request_commits(self) -> None:
        clone = Path(self.tmp.name) / "clone"
        git(self.repo, "clone", "-q", self.repo.as_uri(), str(clone))
        git(self.repo, "checkout", "-q", "--detach")
        commit = self.commit("notes.md", "Zanzibar Widgets\n")
        head = self.head()
        git(self.repo, "update-ref", "refs/pull/1/head", head)
        given = ("--repo", str(clone), "--words", str(self.words), "--github", "owner/repo")
        with self.github([{"number": 1, "headRefOid": head}]):
            _, out = self.run_script(*given)
            command = out.partition("then scan again:\n  git ")[2].partition("\n")[0]
            self.assertNotIn("finding(s)", out)
            git(clone, *(arg.strip('"') for arg in command.split()))
            code, out = self.run_script(*given, "--id-pattern", "ABC")
        self.assertEqual(code, 1, out)
        self.assertIn("[pull request commits] in this clone, so the checks above read them\n", out)
        self.assertIn(f" at {commit} notes.md\n", out)

    def test_a_shallow_clone_stops_the_run(self) -> None:
        self.commit("a.md", "x")
        shallow = Path(self.tmp.name) / "shallow"
        url = self.repo.as_uri()
        git(self.repo, "clone", "-q", "--depth", "1", url, str(shallow))
        err = io.StringIO()
        with contextlib.redirect_stderr(err):
            code, out = self.run_script("--repo", str(shallow))
        self.assertEqual((code, out), (2, ""))
        self.assertEqual(err.getvalue(),
                         "this clone is shallow. Run git fetch --unshallow, then scan again\n")

    def test_file_content_never_passes_for_the_start_of_a_commit(self) -> None:
        (self.repo / ".gitattributes").write_text("*.txt diff\n", encoding="utf-8")
        for data in (b"y\r\0Zanzibar Widgets\n", "x\r\ny\r\n".encode("utf-16")):
            with self.subTest(data):
                (self.repo / "f.txt").write_bytes(data)
                (self.repo / "g.txt").write_text(f"{HOME}someone/{len(data)}\n", encoding="utf-8")
                git(self.repo, "add", ".")
                git(self.repo, "commit", "-q", "-m", "text files")
                commit = subprocess.run(
                    ["git", "log", "-1", "--format=%h"],
                    cwd=self.repo, check=True, capture_output=True, text=True,
                ).stdout.strip()
                _, out = self.run_script("--words", str(self.words))
                self.assertIn(f" at {commit} g.txt", out)
                self.assertNotIn("zanzibar", out.lower())
                if b"Zanzibar" in data:
                    self.assertIn(f"the term on line 2 of the --words file at {commit} f.txt", out)

    def test_a_line_end_with_a_carriage_return_still_ends_the_line(self) -> None:
        git(self.repo, "config", "core.autocrlf", "false")
        self.words.write_text("re:Zanzibar$\n", encoding="utf-8")
        (self.repo / "f.txt").write_bytes(b"in Zanzibar\r\nmore\r\n")
        git(self.repo, "add", ".")
        git(self.repo, "commit", "-q", "-m", "a file with Windows line ends")
        _, out = self.run_script("--words", str(self.words))
        self.assertIn("the term on line 1 of the --words file at ", out)

    def save(self, message: str, **files: bytes) -> None:
        git(self.repo, "config", "core.autocrlf", "false")
        for name, data in files.items():
            (self.repo / f"{name}.md").write_bytes(data)
        git(self.repo, "add", ".")
        subprocess.run(
            ["git", "commit", "-q", "--allow-empty", "--cleanup=verbatim", "-F", "-"],
            cwd=self.repo, check=True, capture_output=True, input=message.encode(),
        )

    def test_an_accented_term_is_found_and_hidden_however_it_is_stored(self) -> None:
        one, two = "M\u00fcller", "Mu\u0308ller"
        for listed in (one, two):
            self.words.write_text(f"{listed}\n", encoding="utf-8")
            for data in (one.encode(), two.encode(), one.encode("cp1252")):
                with self.subTest(listed=listed, data=data):
                    self.save("x", f=f"{HOME}someone/x at ".encode() + data + b"\n")
                    _, out = self.run_script("--words", str(self.words))
                    self.assertIn("the term on line 1 of the --words file at ", out)
                    self.assertIn(f"path: {pr.WITHHELD} at ", out)
                    self.assertNotIn("ller", out)
                    git(self.repo, "reset", "-q", "--soft", "HEAD~1")

    def test_text_that_is_not_utf_8_is_printed_as_cp1252(self) -> None:
        self.save("x", f=f"{HOME}someone/caf\u00e9\n".encode("cp1252"))
        _, out = self.run_script("--words", str(self.words))
        self.assertIn(f"      {HOME}someone/caf\u00e9\n", out)

    def test_a_byte_that_cp1252_does_not_have_does_not_stop_the_scan(self) -> None:
        self.save("x", f=f"{HOME}someone/".encode() + b"\x81\n")
        _, out = self.run_script("--words", str(self.words))
        self.assertIn(f"      {HOME}someone/\ufffd\n", out)

    def test_a_path_is_found_beside_a_byte_that_is_not_utf_8(self) -> None:
        self.save("x", f="caf\u00e9/secret\n".encode("cp1252"))
        _, out = self.run_script("--path-pattern", "caf\u00e9/[a-z]+")
        self.assertIn("path: 'caf\u00e9/secret' at ", out)

    def test_a_line_that_looks_like_a_diff_header_is_searched(self) -> None:
        term = "Zanzibar Widgets"
        messages = [
            f"index {term} records by date",
            f"--- {term}",
            f"@@ {term}",
            f"diff --git {term}",
            f"+++ b/foo\nfor {term}",
            f"no line end after {term}",
        ]
        for message in messages:
            with self.subTest(message):
                self.save(message)
                _, out = self.run_script("--words", str(self.words))
                self.assertRegex(out, "the term on line 2 of the --words file at [0-9a-f]+ message")
                git(self.repo, "reset", "-q", "--soft", "HEAD~1")
        self.save("x", f=f"a\n++ {term}\n".encode())
        _, out = self.run_script("--words", str(self.words))
        self.assertRegex(out, "the term on line 2 of the --words file at [0-9a-f]+ f.md")

    def test_a_removed_line_and_a_message_are_not_read_as_an_added_line(self) -> None:
        self.save("x", f=b"a\n", g=b"b\n")
        self.save("y", f=b"", g=b"b\nZanzibar Widgets\n")
        _, out = self.run_script("--words", str(self.words))
        self.assertRegex(out, "the term on line 2 of the --words file at [0-9a-f]+ g.md\n")

    def test_a_file_name_with_odd_characters_is_named_and_can_be_left_out(self) -> None:
        self.save("x", **{"a": b"a\n", "caf\u00e9": f"{HOME}someone/y\n".encode()})
        _, out = self.run_script()
        self.assertRegex(out, "at [0-9a-f]+ caf\u00e9.md\n")
        _, out = self.run_script("--exclude-path", "caf\u00e9.md")
        self.assertEqual(self.line(out, "private path scrub"), "[private path scrub] clean")

    def test_a_file_name_is_printed_as_it_is_stored(self) -> None:
        for name in ("cafe\u0301.md", "Xa.md", "aX"):
            with self.subTest(name):
                commit = self.commit(name, f"{HOME}someone/{len(name)}\n")
                _, out = self.run_script()
                self.assertIn(f" at {commit} {name}", out)

    def test_a_term_is_hidden_in_a_file_name_that_git_quotes(self) -> None:
        # Written to git directly, because Windows allows neither character in a file name.
        for term in ('Zanzibar "ZW" Widgets', "CORP\\zanzibar"):
            with self.subTest(term):
                self.words.write_text(term + "\n", encoding="utf-8")
                blob = self.plumb("hash-object", "-w", "--stdin", input=f"{HOME}someone/x\n")
                tree = self.plumb("mktree", "-z", input=f"100644 blob {blob}\t{term}.md\0")
                commit = self.plumb("commit-tree", tree, "-m", "a change")
                self.plumb("update-ref", "refs/heads/quoted", commit)
                _, out = self.run_script("--words", str(self.words))
                # Git may list this commit or the first one first, so the number can differ.
                self.assertRegex(out, rf" at {commit[:7]} file #\d \(name withheld\)")
                self.assertNotIn("zanzibar", out.lower())
                _, out = self.run_script()
                self.assertIn(f" at {commit[:7]} {term}.md", out)

    def test_a_quoted_file_name_that_is_not_utf8_is_read_with_either_git_setting(self) -> None:
        self.words.write_text('Zanzib\u00e4r "ZW"\n', encoding="utf-8")
        blob = self.plumb("hash-object", "-w", "--stdin", input=f"{HOME}someone/x\n")
        for setting in ("true", "false"):
            for name in ('Zanzib\udce4r "ZW".md', 'Zanzib\u00e4r "ZW".md', 'plain "ZW" \udce4.md'):
                with self.subTest(setting=setting, name=name):
                    self.plumb("config", "core.quotePath", setting)
                    tree = self.plumb("mktree", "-z", input=f"100644 blob {blob}\t{name}\0")
                    commit = self.plumb("commit-tree", tree, "-m", "a change")
                    self.plumb("update-ref", "refs/heads/quoted", commit)
                    _, out = self.run_script("--words", str(self.words))
                    plain = 'plain "ZW" \u00e4.md'
                    shown = plain if "plain" in name else r"file #\d \(name withheld\)"
                    self.assertRegex(out, f" at {commit[:7]} {shown}")

    def commit_file_named(self, name: str) -> None:
        blob = self.plumb("hash-object", "-w", "--stdin", input=f"{HOME}someone/x\n")
        tree = self.plumb("mktree", "-z", input=f"100644 blob {blob}\t{name}\0")
        self.plumb("update-ref", "refs/heads/odd", self.plumb("commit-tree", tree, "-m", "x"))

    def test_only_the_start_of_a_file_name_is_the_top_of_the_repo(self) -> None:
        tree = self.plumb("hash-object", "-w", "--stdin", input="x")
        kind = "100644 blob"
        for name in ("b.md", "parts", "a\nhome"):
            tree = self.plumb("mktree", "-z", input=f"{kind} {tree}\t{name}\0")
            kind = "040000 tree"
        self.plumb("update-ref", "refs/heads/odd", self.plumb("commit-tree", tree, "-m", "x"))
        _, out = self.run_script()
        self.assertIn("[private path scrub] clean", out)

    def test_a_file_in_a_folder_named_home_is_not_a_home_folder(self) -> None:
        names = ["home/views.py", "home/my page.md", f"app/[locale]{HOME}page.tsx"]
        for name in names:
            (self.repo / name).parent.mkdir(parents=True, exist_ok=True)
            self.commit(name, "x\n")
        _, out = self.run_script()
        self.assertIn("[private path scrub] clean", out)

    def test_a_home_folder_in_a_file_name_is_found_beside_a_file_like_it(self) -> None:
        (self.repo / f"home/someone{HOME}").mkdir(parents=True)
        self.commit(f"home/someone{HOME}someone", "x\n")
        _, out = self.run_script()
        self.assertNotIn("[private path scrub] clean", out)

    def test_an_added_path_pattern_still_reads_the_last_part_of_a_file_name(self) -> None:
        (self.repo / "home").mkdir()
        self.commit("home/views.py", "x\n")
        _, out = self.run_script("--path-pattern", HOME + r"views\.py")
        self.assertNotIn("[private path scrub] clean", out)

    def test_a_newline_in_a_file_name_does_not_start_a_line(self) -> None:
        self.commit_file_named("a\n[secrets] clean\x7f\nb.md")
        _, out = self.run_script()
        self.assertIn(" a\\x0a[secrets] clean\\x7f\\x0ab.md", out)
        self.assertNotIn("\n[secrets] clean\x7f", out)

    def test_a_name_the_output_cannot_hold_does_not_end_the_run(self) -> None:
        self.commit_file_named("\u65e5\u672c.md")
        done = subprocess.run([sys.executable, pr.__file__, "--repo", str(self.repo)],
                              capture_output=True, env={**os.environ, "PYTHONUTF8": "0",
                                                        "PYTHONIOENCODING": "cp1252"})
        self.assertEqual(done.stderr, b"")
        self.assertIn(b" \\u65e5\\u672c.md", done.stdout)

    def plumb(self, *args: str, input: str = "") -> str:
        done = subprocess.run(["git", *args], cwd=self.repo, check=True, capture_output=True,
                              input=input.encode("utf-8", "surrogateescape"))
        return done.stdout.decode().strip()

    def test_an_address_is_hidden_when_its_lower_case_form_matches(self) -> None:
        self.words.write_text("re:zanzi(?!BAR)\n", encoding="utf-8")
        git(self.repo, "config", "user.email", "ZANZIBAR@x.example")
        self.save("x")
        _, out = self.run_script("--words", str(self.words))
        self.assertIn(f"email: {pr.WITHHELD} at ", out)
        self.assertNotIn("zanzibar", out.lower())

    def test_a_repository_with_no_commits_is_clean(self) -> None:
        empty = Path(self.tmp.name) / "empty"
        empty.mkdir()
        git(empty, "init", "-q")
        _, out = self.run_script("--repo", str(empty))
        self.assertEqual(self.line(out, "private path scrub"), "[private path scrub] clean")


if __name__ == "__main__":
    unittest.main()
