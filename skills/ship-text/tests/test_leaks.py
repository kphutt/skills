"""Tests for scripts/leaks.py. The commit gate refuses home paths, so they are built here."""

import importlib.util
import inspect
import subprocess
from pathlib import Path

import leaks
import pytest

HOME = "/" + "home/ana/notes"
MAC = "/" + "Users/ana"
WINDOWS = "C:" + r"\Users\ana"
GIT_BASH = "/" + "c/users/ana"
RUNNER = "/" + "home/runner/work"


@pytest.mark.parametrize(
    ("text", "kind"),
    [
        (f"see {HOME}.", "a home folder path"),
        (f"see {MAC}", "a home folder path"),
        (f"see {WINDOWS}", "a home folder path"),
        (f"see {GIT_BASH}", "a home folder path"),
        (f"see /mnt{GIT_BASH}", "a home folder path"),
        (f"see /cygdrive{GIT_BASH}", "a home folder path"),
        ("mail ana.b+x@mail.zorb now", "an email address"),
        ("<ana@a.mail-host.zorb>", "an email address"),
        ("mailto:ana@mail.zorb.", "an email address"),
        ("git@mail.zorb, or ask", "an email address"),
        ("ana@mail.zorb:owner", "an email address"),
        ("x@users.noreply.github.com and ana@mail.zorb", "an email address"),
        ("_ana@mail.zorb_ and *more*", "an email address"),
        ("see a@2xl.zorb", "an email address"),
        ("mail ana@2x.zorb", "an email address"),
        ("mail ana@mail.zorb--or call", "an email address"),
        ("mail ana@m\u00fcller.zorb", "an email address"),
        (f"see _{GIT_BASH}_", "a home folder path"),
        ("X7+ana@users.noreply.github.com", "an email address"),
    ],
)
def test_each_kind_is_found_with_its_line(text, kind):
    assert leaks.find(f"first\n{text}\nlast") == [(2, kind)]


@pytest.mark.parametrize(
    "text",
    [
        f"see {RUNNER}",
        "you@example.com, you@example.org, you@example.net and you@mail.example",
        "a@b.test, a@b.invalid and A@EXAMPLE.COM",
        "7+ana@users.noreply.github.com and noreply@github.com",
        "git clone git@github.com:owner/repo.git",
        "ssh://git@github.com/owner/repo",
        "uses actions/checkout@v4 and pytest@9.2.0 and @types/node",
        "on 2026-12-24 at 10:30:00+0200, build 5043838829",
        "_7+ana@users.noreply.github.com_ and _git@github.com:owner/repo_",
        "a@mail.zorb-1 and a@mail.zorb1 are no addresses",
        "see ~/work, GET /users/octocat, logo@2x.png and icon@3x.webp",
        f"see docs{GIT_BASH}",
        "",
    ],
)
def test_what_is_not_private_is_left_alone(text):
    assert leaks.find(text) == []


def test_a_code_block_is_read_and_each_kind_counts_once_a_line():
    text = f"```\n{HOME} {MAC} a@mail.zorb b@mail.zorb\n```\nc@mail.zorb"
    assert leaks.find(text) == [
        (2, "a home folder path"),
        (2, "an email address"),
        (4, "an email address"),
    ]


@pytest.mark.parametrize(
    ("text", "lines"),
    [
        ("Ask Zed Quill.\n\nThen zed quill", [1, 3]),
        ("see QZ-12", [1]),
        ("see qz-12, Zed Quills and Zed", []),
        ("ask Zed\nQuill", []),
    ],
)
def test_a_name_from_the_list_is_found_with_its_line(text, lines):
    assert leaks.listed(text, leaks.load_terms()) == lines
    assert leaks.listed(text, ()) == []


def test_an_accent_stored_on_its_own_is_the_same_letter(private_list):
    private_list.write_text("Zo\u00eb", encoding="utf-8")
    assert leaks.listed("ask Zoe\u0308 now", leaks.load_terms()) == [1]


def test_a_pattern_for_the_end_of_a_line_is_found_on_any_line(private_list):
    private_list.write_text("re:zorb$", encoding="utf-8")
    assert leaks.listed("a zorb\nzorb b\nzorb", leaks.load_terms()) == [1, 3]


def test_no_list_is_none_and_a_bad_one_never_shows_its_text(private_list, monkeypatch):
    private_list.write_text("fine\nre:zorb(", encoding="utf-8")
    with pytest.raises(leaks.GateError) as stop:
        leaks.load_terms()
    assert str(stop.value) == "line 2 of the terms file is not a valid regex"
    monkeypatch.delenv(leaks.ENV)
    assert leaks.load_terms() is None


def test_the_tracker_line_the_readme_shows_finds_a_tracker_id(private_list):
    line = r"re:(?i)(?<![^\W_])ABC-\d+"
    readme = Path(__file__).parent.parent / "README.md"
    assert f"`{line}`" in readme.read_text(encoding="utf-8")
    private_list.write_text(line, encoding="utf-8")
    text = "see ABC-12\nsee abc-7.\nfix_abc-12\n_ABC-12_fix\nABC-X\nXABC-12\nABC alone\nUTF-8"
    assert leaks.listed(text, leaks.load_terms()) == [1, 2, 3, 4]


@pytest.mark.parametrize(
    "text", ["zorb\n", "# only a comment", "\u0416\u0443\u043a", "\u0e44\u0e17\u0e22"]
)
@pytest.mark.parametrize("code", ["utf-16", "utf-16-le", "utf-16-be"])
def test_a_list_in_utf_16_is_refused(private_list, text, code):
    private_list.write_bytes(text.encode(code))
    with pytest.raises(leaks.GateError, match="is not UTF-8. Save it as UTF-8$"):
        leaks.load_terms()


def test_a_list_inside_the_repository_is_refused(tmp_path, monkeypatch):
    subprocess.run(["git", "init", "-q", str(tmp_path)], check=True)
    (tmp_path / "terms.txt").write_text("zorb", encoding="utf-8")
    monkeypatch.setenv(leaks.ENV, str(tmp_path / "terms.txt"))
    monkeypatch.chdir(tmp_path)
    with pytest.raises(leaks.GateError, match="inside the repository"):
        leaks.load_terms()


def test_the_list_is_read_where_git_is_missing(monkeypatch, private_list):
    monkeypatch.chdir(private_list.parent)

    monkeypatch.setenv("PATH", "")
    assert leaks.git("--version") == (1, "")
    assert len(leaks.load_terms()) == 2


def test_a_folder_name_git_prints_in_another_encoding_does_not_stop_the_check(monkeypatch):
    done = subprocess.CompletedProcess([], 0, b"/caf\xe9\n")
    monkeypatch.setattr(subprocess, "run", lambda *args, **kwargs: done)
    assert len(leaks.load_terms()) == 2


# `.parent` stops at the root folder, where `.parents[3]` would fail and stop the whole file.
ROOT = Path(__file__).parent.parent.parent.parent


@pytest.mark.skipif(
    not (ROOT / "skills-backlog.md").exists(),
    reason="a copied ship-text folder has no commit gate beside it",
)
def test_the_shared_code_is_the_commit_gates():
    path = ROOT / "skills" / "make-public" / "scripts" / "commit_gate.py"
    spec = importlib.util.spec_from_file_location("commit_gate", path)
    gate = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(gate)
    assert gate.PATHS == leaks.PATHS
    assert gate.NOREPLY == leaks.NOREPLY
    assert (gate.START, gate.ENV) == (leaks.START, leaks.ENV)
    for name in ("term_pattern", "load_terms"):
        copy, original = getattr(leaks, name), getattr(gate, name)
        assert inspect.getsource(copy) == inspect.getsource(original)


def test_a_folder_is_known_to_hold_the_list(private_list, tmp_path, monkeypatch):
    assert leaks.list_is_in(private_list.parent)
    assert not leaks.list_is_in(tmp_path)
    monkeypatch.delenv(leaks.ENV)
    assert not leaks.list_is_in(Path.cwd())
