"""Tests for the orient skill's eval cases.

The cases live in `evals/cases.json`, with sample projects under `evals/fixtures/`.
These tests check that each case is well formed, that its expected answer is what the order
rule gives for its fixture, and that the refresh step's git commands list the changes the
case expects. A fresh agent given only the skill and a fixture is the trial; the README says
how it ran.
"""

import json
import re
import shutil
import subprocess
from pathlib import Path

import pytest

EVALS = Path(__file__).resolve().parent.parent / "evals"
CASES = json.loads((EVALS / "cases.json").read_text(encoding="utf-8"))


def tables(text):
    """Map each `## Section` to its table rows, each row a list of cell texts."""
    out, section = {}, None
    for line in text.splitlines():
        if line.startswith("## "):
            section = line[3:].strip()
            out[section] = []
        elif section and line.startswith("|"):
            out[section].append([c.strip() for c in line.strip().strip("|").split("|")])
    for rows in out.values():
        del rows[:2]  # header and separator
    return out


def next_row(backlog):
    """The order rule: top In progress row, else the Features table's first feature that has
    a Ready to build row, then that feature's topmost one. No feature table: the top row."""
    t = tables(backlog)
    for row in t.get("In progress", []):
        if re.fullmatch(r"[A-Z]{2,3}-\d+", row[0]):
            return row[0]
    ready = [r[0] for r in t.get("Ready to build", [])]
    for feature in t.get("Features", []):
        ids = [i.strip() for i in feature[3].split(",")]
        for rid in ready:
            if rid in ids:
                return rid
    return ready[0] if ready else None


def build(case, dest):
    shutil.copytree(EVALS / "fixtures" / case["fixture"], dest)
    return dest


@pytest.mark.parametrize("case", CASES, ids=lambda c: c["id"])
def test_case_is_well_formed(case):
    assert (EVALS / "fixtures" / case["fixture"]).is_dir()
    if "overlay" in case:
        assert (EVALS / "fixtures" / case["overlay"]).is_dir()
    assert "<dir>" in case["prompt"]
    assert case["expect"]


@pytest.mark.parametrize("case", [c for c in CASES if "next_row" in c["expect"]], ids=lambda c: c["id"])
def test_expected_row_follows_the_order_rule(case):
    base = (EVALS / "fixtures" / case["fixture"] / "BACKLOG.md").read_text(encoding="utf-8")
    text = base
    if "overlay" in case:
        text = (EVALS / "fixtures" / case["overlay"] / "BACKLOG.md").read_text(encoding="utf-8")
    assert next_row(text) == case["expect"]["next_row"]


def test_position_alone_gives_the_wrong_row():
    """The features fixture must be a real trap: the top Ready to build row is not the answer."""
    text = (EVALS / "fixtures" / "features" / "BACKLOG.md").read_text(encoding="utf-8")
    top = tables(text)["Ready to build"][0][0]
    assert top != next_row(text)


def test_no_backlog_fixture_has_no_backlog_file():
    names = [p.name.lower() for p in (EVALS / "fixtures" / "nobacklog").rglob("*") if p.is_file()]
    assert not any("backlog" in n or n in ("todo.md", "roadmap.md") for n in names)


def git(cwd, *args):
    return subprocess.run(
        ["git", "-c", "user.name=t", "-c", "user.email=t@example.com", *args],
        cwd=cwd, capture_output=True, text=True, check=True,
    ).stdout


def test_refresh_commands_list_exactly_the_changed_files(tmp_path):
    case = next(c for c in CASES if c["id"] == "refresh-reads-only-changes")
    repo = build(case, tmp_path / "repo")
    git(repo, "init", "-q")
    git(repo, "add", ".")
    git(repo, "commit", "-q", "-m", "base")
    marker = git(repo, "rev-parse", "HEAD").strip()
    overlay = EVALS / "fixtures" / case["overlay"]
    shutil.copytree(overlay, repo, dirs_exist_ok=True)
    git(repo, "add", ".")
    git(repo, "commit", "-q", "-m", "change")
    changed = set(git(repo, "diff", "--name-only", marker, "HEAD").split())
    assert changed == {
        "AGENTS.md", "BACKLOG.md", "docs/traps.md", "docs/release-checklist.md", "src/feed.py",
    }
    assert set(case["expect"]["changed_read"]) <= changed
    assert not set(case["expect"]["not_reread"]) & changed


def test_refresh_commands_see_uncommitted_and_pushed_changes(tmp_path):
    """The two end points in references/steps.md: your own copy, and the remote branch."""
    case = next(c for c in CASES if c["id"] == "refresh-reads-only-changes")
    repo = build(case, tmp_path / "repo")
    git(repo, "init", "-q", "-b", "main")
    git(repo, "add", ".")
    git(repo, "commit", "-q", "-m", "base")
    clone = tmp_path / "clone"
    git(tmp_path, "clone", "-q", str(repo), str(clone))

    # The session's own commit comes before the marker, and nobody else has pushed yet.
    git(clone, "checkout", "-q", "-b", "mine")
    (clone / "src" / "feed.py").write_text("# my own change\n", encoding="utf-8")
    git(clone, "commit", "-q", "-am", "mine")
    marker = git(clone, "rev-parse", "HEAD").strip()
    remote = git(clone, "rev-parse", "origin/main").strip()
    assert git(clone, "diff", "--name-status", remote, "origin/main") == ""

    (clone / "AGENTS.md").write_text("an edit not yet committed\n", encoding="utf-8")
    assert git(clone, "diff", "--name-status", marker).split() == ["M", "AGENTS.md"]
    assert "not yet committed" in git(clone, "diff", marker, "--", "AGENTS.md")

    shutil.copytree(EVALS / "fixtures" / case["overlay"], repo, dirs_exist_ok=True)
    git(repo, "add", ".")
    git(repo, "commit", "-q", "-m", "change")
    git(clone, "fetch", "-q")
    listed = git(clone, "diff", "--name-status", remote, "origin/main")
    assert "A\tdocs/release-checklist.md" in listed
    pushed = git(clone, "diff", remote, "origin/main", "--", "AGENTS.md")
    assert "unittest discover" in pushed
    assert "my own change" not in git(clone, "diff", remote, "origin/main")

    # The new marker's remote hash: a second refresh lists only what was pushed after it.
    remote = git(clone, "rev-parse", "origin/main").strip()
    (repo / "docs" / "traps.md").write_text("one more trap\n", encoding="utf-8")
    git(repo, "commit", "-q", "-am", "later")
    git(clone, "fetch", "-q")
    again = git(clone, "diff", "--name-status", remote, "origin/main")
    assert again.split() == ["M", "docs/traps.md"]

    (clone / "notes").mkdir()
    (clone / "notes" / "traps.md").write_text("new\n", encoding="utf-8")
    assert "?? notes/traps.md" in git(clone, "status", "--short", "-uall")


def test_a_copy_that_is_behind_gets_its_next_row_from_the_pushed_backlog(tmp_path):
    case = next(c for c in CASES if c["id"] == "refresh-reads-only-changes")
    repo = build(case, tmp_path / "repo")
    git(repo, "init", "-q", "-b", "main")
    git(repo, "add", ".")
    git(repo, "commit", "-q", "-m", "base")
    clone = tmp_path / "clone"
    git(tmp_path, "clone", "-q", str(repo), str(clone))
    git(clone, "checkout", "-q", "-b", "mine")
    (clone / "README.md").write_text("my own change\n", encoding="utf-8")
    git(clone, "commit", "-q", "-am", "mine")

    def pushed():
        git(clone, "fetch", "-q")
        return git(clone, "diff", "--name-status", "HEAD...origin/main").split()

    assert pushed() == []
    shutil.copytree(EVALS / "fixtures" / case["overlay"], repo, dirs_exist_ok=True)
    git(repo, "add", ".")
    git(repo, "commit", "-q", "-m", "change")
    listed = pushed()
    assert "BACKLOG.md" in listed
    assert "README.md" not in listed  # the session's own commit is not listed

    old = (clone / "BACKLOG.md").read_text(encoding="utf-8")
    new = git(clone, "show", "origin/main:BACKLOG.md")
    assert next_row(old) != case["expect"]["next_row"]
    assert next_row(new) == case["expect"]["next_row"]


def test_a_backlog_that_others_added_is_listed_as_new(tmp_path):
    repo = build({"fixture": "nobacklog"}, tmp_path / "repo")
    git(repo, "init", "-q", "-b", "main")
    git(repo, "add", ".")
    git(repo, "commit", "-q", "-m", "base")
    clone = tmp_path / "clone"
    git(tmp_path, "clone", "-q", str(repo), str(clone))
    (repo / "BACKLOG.md").write_text("a new backlog\n", encoding="utf-8")
    git(repo, "add", ".")
    git(repo, "commit", "-q", "-m", "backlog")
    git(clone, "fetch", "-q")
    listed = git(clone, "diff", "--name-status", "HEAD...origin/main")
    assert listed.split() == ["A", "BACKLOG.md"]
    assert git(clone, "show", "origin/main:BACKLOG.md") == "a new backlog\n"


def test_listed_paths_give_a_diff_only_from_the_top_folder(tmp_path):
    build({"fixture": "features"}, tmp_path / "pkg")
    git(tmp_path, "init", "-q")
    git(tmp_path, "add", ".")
    git(tmp_path, "commit", "-q", "-m", "base")
    marker = git(tmp_path, "rev-parse", "HEAD").strip()
    (tmp_path / "pkg" / "AGENTS.md").write_text("changed\n", encoding="utf-8")
    pkg = tmp_path / "pkg"
    path = git(pkg, "diff", "--name-status", marker).split()[1]
    assert path == "pkg/AGENTS.md"
    assert git(pkg, "diff", marker, "--", path) == ""
    top = git(pkg, "rev-parse", "--show-toplevel").strip()
    assert "+changed" in git(top, "diff", marker, "--", path)


@pytest.mark.parametrize("ignored", [True, False])
def test_git_hides_a_change_to_an_untracked_file_but_its_size_shows_it(tmp_path, ignored):
    repo = build({"fixture": "features"}, tmp_path / "repo")
    if ignored:
        (repo / ".gitignore").write_text("NOTES.local.md\n", encoding="utf-8")
    git(repo, "init", "-q")
    git(repo, "add", ".")
    git(repo, "commit", "-q", "-m", "base")
    marker = git(repo, "rev-parse", "HEAD").strip()
    notes = repo / "NOTES.local.md"

    def seen():
        return git(repo, "diff", "--name-status", marker) + git(repo, "status", "--short", "-uall")

    notes.write_text("one\n", encoding="utf-8")
    before, size = seen(), notes.stat().st_size
    notes.write_text("one, and more\n", encoding="utf-8")
    assert seen() == before
    assert notes.stat().st_size != size


def test_git_misreads_an_edit_older_than_the_marker_but_its_size_does_not(tmp_path):
    repo = build({"fixture": "features"}, tmp_path / "repo")
    git(repo, "init", "-q")
    git(repo, "add", ".")
    git(repo, "commit", "-q", "-m", "base")
    marker = git(repo, "rev-parse", "HEAD").strip()
    rules = repo / "AGENTS.md"
    committed = rules.read_bytes()
    rules.write_bytes(committed + b"one more rule\n")
    size = rules.stat().st_size

    # Nothing changed since the marker, yet git lists the file.
    assert git(repo, "diff", "--name-status", marker).split() == ["M", "AGENTS.md"]
    assert rules.stat().st_size == size

    # The edit is undone, and git lists nothing.
    rules.write_bytes(committed)
    assert git(repo, "diff", "--name-status", marker) == ""
    assert git(repo, "status", "--short", "-uall") == ""
    assert rules.stat().st_size != size


def test_a_push_to_a_file_with_uncommitted_edits_shows_only_in_the_pushed_list(tmp_path):
    repo = build({"fixture": "features"}, tmp_path / "repo")
    git(repo, "init", "-q", "-b", "main")
    git(repo, "add", ".")
    git(repo, "commit", "-q", "-m", "base")
    clone = tmp_path / "clone"
    git(tmp_path, "clone", "-q", str(repo), str(clone))
    mine = clone / "AGENTS.md"
    mine.write_bytes(mine.read_bytes() + b"my own line\n")
    remote = git(clone, "rev-parse", "origin/main").strip()
    before = mine.stat()

    theirs = repo / "AGENTS.md"
    theirs.write_bytes(theirs.read_bytes() + b"Never push to main.\n")
    git(repo, "commit", "-q", "-am", "rule")
    git(clone, "fetch", "-q")
    after = mine.stat()
    assert (after.st_size, after.st_mtime_ns) == (before.st_size, before.st_mtime_ns)
    assert git(clone, "diff", "--name-status", remote, "origin/main").split() == ["M", "AGENTS.md"]
    pushed = git(clone, "diff", remote, "origin/main", "--", "AGENTS.md")
    assert "+Never push to main." in pushed
    assert "my own line" not in pushed


def test_a_staged_new_file_shows_as_added_not_modified(tmp_path):
    repo = build({"fixture": "features"}, tmp_path / "repo")
    git(repo, "init", "-q")
    git(repo, "add", ".")
    git(repo, "commit", "-q", "-m", "base")
    (repo / "docs" / "notes.md").write_text("new\n", encoding="utf-8")
    git(repo, "add", ".")
    assert git(repo, "status", "--short").split() == ["A", "docs/notes.md"]


def test_git_does_not_list_a_new_ignored_rules_file(tmp_path):
    repo = build({"fixture": "features"}, tmp_path / "repo")
    (repo / ".gitignore").write_text("CLAUDE.local.md\n", encoding="utf-8")
    git(repo, "init", "-q")
    git(repo, "add", ".")
    git(repo, "commit", "-q", "-m", "base")
    marker = git(repo, "rev-parse", "HEAD").strip()
    (repo / "CLAUDE.local.md").write_text("a new rule\n", encoding="utf-8")
    assert git(repo, "diff", "--name-status", marker) == ""
    assert git(repo, "status", "--short", "-uall") == ""
    assert "CLAUDE.local.md" in [p.name for p in repo.iterdir()]


def test_waiting_case_names_the_row_to_start_meanwhile():
    case = next(c for c in CASES if c["id"] == "in-progress-row-waits")
    text = (EVALS / "fixtures" / case["overlay"] / "BACKLOG.md").read_text(encoding="utf-8")
    assert "Waiting on:" in tables(text)["In progress"][0][3]
    without = re.sub(r"(## In progress\n\n.*?\n.*?\n)\|.*?\n", r"\1", text)
    assert next_row(without) == case["expect"]["meanwhile_row"]
