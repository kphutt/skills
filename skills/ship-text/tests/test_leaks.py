"""Tests for scripts/leaks.py. The commit gate refuses home paths, so they are built here."""

import importlib.util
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


def test_the_shared_patterns_are_the_commit_gates():
    path = Path(__file__).parents[2] / "make-public" / "scripts" / "commit_gate.py"
    spec = importlib.util.spec_from_file_location("commit_gate", path)
    gate = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(gate)
    assert gate.PATHS == leaks.PATHS
    assert gate.NOREPLY == leaks.NOREPLY
