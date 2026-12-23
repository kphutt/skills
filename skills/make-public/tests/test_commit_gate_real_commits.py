"""Real-commit regression tests for scripts/commit_gate.py.

Each case makes a real `git commit` (or merge) in a throwaway repository whose
hooks call the gate, then checks whether the commit landed. The cases are the
leak cases the gate was compared on against gitleaks; secrets themselves are
gitleaks's job, so that one case is not here.

Every git call runs with all GIT_* variables removed, stdin closed, the system
config off and an isolated global config, so neither the machine's hooks nor
its settings can change a result, and nothing touches a real repository.

Run: python -m unittest discover -s skills/make-public/tests
"""

from __future__ import annotations

import os
import shutil
import stat
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

GATE = Path(__file__).resolve().parent.parent / "scripts" / "commit_gate.py"
NOREPLY = "123+tester@users.noreply.github.com"
TERM = "Zanzibar Widgets"
TERMS = "# made-up terms\nre:(?i)zanzibar[\\s_.-]*widgets\nre:(?i)m(?:ü|ue)ller\nre:\\bQQX-\\d+\\b\n"
SCISSORS = "# " + "-" * 24 + " >8 " + "-" * 24
TERMS_TEXT = f"intro\n{TERM} and Müller and QQX-12\n"
HOOKS = {"pre-commit": "staged", "pre-merge-commit": "staged", "commit-msg": 'message "$1"'}


class RealCommitTest(unittest.TestCase):
    tmp: tempfile.TemporaryDirectory
    root: Path
    base: dict[str, str]

    @classmethod
    def setUpClass(cls) -> None:
        cls.tmp = tempfile.TemporaryDirectory()
        cls.root = Path(cls.tmp.name)
        gitconfig = cls.root / "gitconfig"
        gitconfig.write_text(
            f"[user]\n\tname = Scratch Tester\n\temail = {NOREPLY}\n"
            "[init]\n\tdefaultBranch = main\n[commit]\n\tgpgsign = false\n",
            encoding="utf-8",
        )
        cls.terms = cls.root / "terms.txt"
        cls.terms.write_text(TERMS, encoding="utf-8")
        cls.base = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
        cls.base.pop("PUBLIC_READINESS_WORDS", None)
        cls.base.update(GIT_CONFIG_GLOBAL=str(gitconfig), GIT_CONFIG_NOSYSTEM="1")
        cls.base["PUBLIC_READINESS_WORDS"] = str(cls.terms)
        # One seeded repository with the hooks in place; each case copies it.
        cls.template = cls.root / "template"
        cls.template.mkdir()
        cls.run_in(cls.template, cls.base, "git", "init", "-q")
        (cls.template / "plain.txt").write_text("plain content line\n", encoding="utf-8")
        (cls.template / "long.txt").write_bytes(
            b"".join(b"line %d of plain text\n" % i for i in range(30))
        )
        cls.run_in(cls.template, cls.base, "git", "add", "-A")
        cls.run_in(cls.template, cls.base, "git", "commit", "-q", "-m", "seed")
        python, gate = Path(sys.executable).as_posix(), GATE.as_posix()
        for hook, args in HOOKS.items():
            path = cls.template / ".git" / "hooks" / hook
            path.write_text(f'#!/bin/sh\nexec "{python}" "{gate}" {args}\n', encoding="utf-8")
            path.chmod(path.stat().st_mode | stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH)
        cls.count = 0

    @classmethod
    def tearDownClass(cls) -> None:
        cls.tmp.cleanup()

    @staticmethod
    def run_in(cwd: Path, env: dict[str, str], *cmd: str, data: bytes | None = None):
        return subprocess.run(
            list(cmd),
            cwd=cwd,
            env=env,
            input=data,
            stdin=None if data is not None else subprocess.DEVNULL,
            capture_output=True,
        )

    def setUp(self) -> None:
        type(self).count += 1
        self.repo = self.root / f"case{self.count}"
        shutil.copytree(self.template, self.repo)
        self.env = dict(self.base)

    def git(self, *args: str, env: dict[str, str] | None = None, data: bytes | None = None):
        return self.run_in(self.repo, env or self.env, "git", *args, data=data)

    def head(self) -> str:
        return self.git("rev-parse", "HEAD").stdout.decode().strip()

    def write(self, rel: str, data: bytes) -> None:
        path = self.repo / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)

    def attempt(self, *args: str) -> tuple[bool, str]:
        """Run one git command; return whether HEAD moved, and its stderr."""
        before = self.head()
        r = self.git(*args)
        return self.head() != before, (r.stdout + r.stderr).decode("utf-8", "replace")

    def commit_file(self, rel: str, data: bytes, *args: str, msg: str = "add file"):
        self.write(rel, data)
        self.git("add", "-A")
        return self.attempt("commit", "-m", msg, *args)

    def assertBlocked(self, result: tuple[bool, str]) -> None:
        moved, out = result
        self.assertFalse(moved, f"the commit landed:\n{out}")
        self.assertIn("commit gate:", out)

    def assertPassed(self, result: tuple[bool, str]) -> None:
        moved, out = result
        self.assertTrue(moved, f"the commit was refused:\n{out}")

    # Encodings and line endings.

    def test_utf16_le_with_bom(self) -> None:
        self.assertBlocked(self.commit_file("doc.txt", b"\xff\xfe" + TERMS_TEXT.encode("utf-16-le")))

    def test_utf16_be_with_bom(self) -> None:
        self.assertBlocked(self.commit_file("doc.txt", b"\xfe\xff" + TERMS_TEXT.encode("utf-16-be")))

    def test_utf32_with_bom(self) -> None:
        self.assertBlocked(self.commit_file("doc.txt", TERMS_TEXT.encode("utf-32")))

    def test_cp1252_bytes(self) -> None:
        self.assertBlocked(self.commit_file("doc.txt", "intro\nHerr Müller\n".encode("cp1252")))

    def test_utf8_non_ascii_term(self) -> None:
        self.assertBlocked(self.commit_file("doc.txt", "intro\nHerr Müller\n".encode()))

    def test_crlf_lines(self) -> None:
        self.assertBlocked(self.commit_file("doc.txt", f"one\r\n{TERM}\r\ntwo\r\n".encode()))

    def test_crlf_lines_with_autocrlf_off(self) -> None:
        self.git("config", "core.autocrlf", "false")
        self.assertBlocked(self.commit_file("doc.txt", f"one\r\n{TERM}\r\ntwo\r\n".encode()))

    def test_term_between_lone_carriage_returns(self) -> None:
        self.assertBlocked(self.commit_file("doc.txt", f"one\r{TERM}\rtwo\n".encode()))

    def test_term_split_by_a_lone_carriage_return(self) -> None:
        self.assertBlocked(self.commit_file("doc.txt", b"one\rZanzibar\rWidgets\rtwo\n"))

    # The commit message.

    def message_file_commit(self, cleanup: str) -> tuple[bool, str]:
        msg = self.root / f"{self.repo.name}.msg"
        msg.write_text(f"clean subject\n\nbody\n{SCISSORS}\nQQX-42 {TERM}\n", encoding="utf-8")
        self.write("doc.txt", b"clean\n")
        self.git("add", "-A")
        return self.attempt("commit", "-F", str(msg), f"--cleanup={cleanup}")

    def test_term_below_cut_line_verbatim(self) -> None:
        self.assertBlocked(self.message_file_commit("verbatim"))

    def test_term_below_cut_line_scissors(self) -> None:
        self.assertBlocked(self.message_file_commit("scissors"))

    def test_term_in_message_subject(self) -> None:
        self.assertBlocked(self.commit_file("doc.txt", b"clean\n", msg=f"fix {TERM}"))

    # Author and committer.

    def test_author_not_noreply(self) -> None:
        self.assertBlocked(
            self.commit_file("doc.txt", b"clean\n", '--author="Doe, Jane" <jane@example.com>')
        )

    def test_committer_not_noreply_from_env(self) -> None:
        self.env["GIT_COMMITTER_EMAIL"] = "jane@example.com"
        self.assertBlocked(self.commit_file("doc.txt", b"clean\n"))

    def test_committer_not_noreply_from_config(self) -> None:
        self.write("doc.txt", b"clean\n")
        self.git("add", "-A")
        self.assertBlocked(
            self.attempt(
                "-c", "user.email=jane@example.com", "commit", "-m", "x",
                f"--author=Scratch Tester <{NOREPLY}>",
            )  # fmt: skip
        )

    # Content that leaves the diff, and file names.

    def test_lfs_tracked_file(self) -> None:
        self.write(".gitattributes", b"*.dat filter=lfs diff=lfs merge=lfs -text\n")
        self.assertBlocked(self.commit_file("notes.dat", f"{TERM}\n".encode()))

    def test_lfs_pointer_staged_without_its_gitattributes(self) -> None:
        # .gitattributes is written but never staged, so `check-attr --cached`
        # sees no filter; only the staged pointer blob gives the file away.
        clean = self.root / "lfs_clean.py"
        pointer = b"version https://git-lfs.github.com/spec/v1\noid sha256:" + b"0" * 64 + b"\nsize 1\n"
        clean.write_text(
            f"import sys\nsys.stdin.buffer.read()\nsys.stdout.buffer.write({pointer!r})\n",
            encoding="utf-8",
        )
        self.git("config", "filter.lfs.clean", f'"{Path(sys.executable).as_posix()}" "{clean.as_posix()}"')
        self.write(".gitattributes", b"*.dat filter=lfs diff=lfs merge=lfs -text\n")
        self.write("notes.dat", f"{TERM}\n".encode())
        self.git("add", "notes.dat")
        self.assertBlocked(self.attempt("commit", "-m", "add file"))

    def test_term_in_a_new_file_name(self) -> None:
        self.assertBlocked(self.commit_file("notes-Zanzibar-Widgets.txt", b"hello\n"))

    def test_term_in_a_new_empty_file_name(self) -> None:
        self.assertBlocked(self.commit_file("QQX-9.txt", b""))

    def test_non_ascii_term_in_a_file_name(self) -> None:
        self.assertBlocked(self.commit_file("Müller.txt", b"hello\n"))

    def test_term_in_a_pure_rename_target(self) -> None:
        self.git("mv", "long.txt", "QQX-7.txt")
        self.assertBlocked(self.attempt("commit", "-m", "rename"))

    def test_term_in_a_rename_target_with_an_edit(self) -> None:
        self.git("mv", "long.txt", "QQX-7.txt")
        with open(self.repo / "QQX-7.txt", "ab") as f:
            f.write(b"one more line\n")
        self.git("add", "-A")
        self.assertBlocked(self.attempt("commit", "-m", "rename"))

    # Merges of commits made without hooks.

    def merge_side(self, content: bytes) -> tuple[bool, str]:
        blob = self.git("hash-object", "-w", "--stdin", data=content).stdout.decode().strip()
        idx = dict(self.env, GIT_INDEX_FILE=str(self.repo / ".git" / "side-index"))
        self.git("read-tree", "HEAD", env=idx)
        self.git("update-index", "--add", "--cacheinfo", f"100644,{blob},side.txt", env=idx)
        tree = self.git("write-tree", env=idx).stdout.decode().strip()
        side = self.git("commit-tree", tree, "-p", "HEAD", "-m", "side").stdout.decode().strip()
        self.git("branch", "side", side)
        self.assertPassed(self.commit_file("main-only.txt", b"main\n", msg="main work"))
        return self.attempt("merge", "--no-ff", "-m", "merge side", "side")

    def test_merge_brings_a_term(self) -> None:
        self.assertBlocked(self.merge_side(f"{TERM}\n".encode()))

    def test_merge_brings_a_utf16_file(self) -> None:
        self.assertBlocked(self.merge_side(b"\xff\xfe" + TERM.encode("utf-16-le")))

    # The terms variable.

    def test_unset_variable_blocks_a_clean_commit(self) -> None:
        del self.env["PUBLIC_READINESS_WORDS"]
        self.assertBlocked(self.commit_file("doc.txt", b"clean\n"))

    def test_none_clean_commit_passes_with_notice(self) -> None:
        self.env["PUBLIC_READINESS_WORDS"] = "none"
        moved, out = self.commit_file("doc.txt", b"clean\n")
        self.assertTrue(moved, out)
        self.assertIn("private terms not checked", out)

    def test_none_term_commit_passes_with_notice(self) -> None:
        self.env["PUBLIC_READINESS_WORDS"] = "none"
        moved, out = self.commit_file("doc.txt", f"{TERM}\n".encode())
        self.assertTrue(moved, out)
        self.assertIn("private terms not checked", out)

    def test_variable_names_a_missing_file(self) -> None:
        self.env["PUBLIC_READINESS_WORDS"] = str(self.root / "no-such.txt")
        self.assertBlocked(self.commit_file("doc.txt", b"clean\n"))

    def test_variable_set_to_empty(self) -> None:
        self.env["PUBLIC_READINESS_WORDS"] = ""
        self.assertBlocked(self.commit_file("doc.txt", b"clean\n"))

    def test_variable_names_a_file_with_no_terms(self) -> None:
        empty = self.root / "empty-terms.txt"
        empty.write_text("# nothing\n", encoding="utf-8")
        self.env["PUBLIC_READINESS_WORDS"] = str(empty)
        self.assertBlocked(self.commit_file("doc.txt", b"clean\n"))

    def test_variable_names_a_file_inside_the_repo(self) -> None:
        inside = self.repo / "private.txt"
        inside.write_text(TERMS, encoding="utf-8")
        self.env["PUBLIC_READINESS_WORDS"] = str(inside)
        self.assertBlocked(self.commit_file("doc.txt", b"clean\n"))

    # Plain content.

    def test_term_with_an_inline_allow_comment(self) -> None:
        self.assertBlocked(self.commit_file("doc.txt", f"{TERM} # gitleaks:allow\n".encode()))

    def test_term_in_an_svg(self) -> None:
        self.assertBlocked(
            self.commit_file("logo.svg", f"<svg><text>{TERM}</text></svg>\n".encode())
        )

    def test_linux_home_path(self) -> None:
        self.assertBlocked(self.commit_file("doc.txt", b"see /home/" + b"alice/notes\n"))

    def test_clean_commit_passes(self) -> None:
        moved, out = self.commit_file("doc.txt", b"clean\n")
        self.assertTrue(moved, out)
        self.assertNotIn("commit gate: refused", out)

    # Settings that change diff output.

    def test_textconv_diff_driver(self) -> None:
        self.write(".gitattributes", b"*.txt diff=hide\n")
        self.git("config", "diff.hide.textconv", "true")
        self.assertBlocked(self.commit_file("doc.txt", f"{TERM}\n".encode()))


def _config_case(key: str, value: str):
    def test(self: RealCommitTest) -> None:
        self.git("config", key, value)
        self.assertBlocked(self.commit_file("doc.txt", f"{TERM}\n".encode()))

    return test


for _key, _value in (
    ("diff.noprefix", "true"),
    ("color.ui", "always"),
    ("diff.mnemonicPrefix", "true"),
    ("core.quotePath", "false"),
    ("diff.renames", "copies"),
    ("diff.relative", "true"),
):
    setattr(RealCommitTest, f"test_setting_{_key.replace('.', '_')}", _config_case(_key, _value))


if __name__ == "__main__":
    unittest.main()
