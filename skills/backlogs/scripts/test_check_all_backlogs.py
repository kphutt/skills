"""Tests for check_all_backlogs.py. Run: python -m pytest scripts/test_check_all_backlogs.py

Each test builds its repo in a temporary folder, so no fixture file in this repo is ever found
by the gate itself.
"""

import os
import subprocess
import sys
from pathlib import Path

import pytest
from test_check_backlog import RULE, checker_digest, rules_block

SCRIPT = Path(__file__).with_name("check_all_backlogs.py")
# Every fixture declares the checker's hash worked out here, so the kit hash is never pinned.
CHECKER = checker_digest(SCRIPT.with_name("check_backlog.py"))
MARKER = "<!-- backlog-format: 4 -->\n"
HEAD = "| # | Item | Who | Description | Next step | Done when |\n|---|---|---|---|---|---|\n"
BLOCKED = (
    "| # | Item | Who | Description | Next step | Done when | Since |\n"
    "|---|---|---|---|---|---|---|\n"
)
ARCHIVE = MARKER + "| # | Closed | Item | What wrapped up | Shipped in |\n|---|---|---|---|---|\n"
REGISTRY_HEAD = "## Prefix registry\n\n| Project | Prefix | Backlog |\n|---|---|---|\n"


def backlog(prefix: str, next_id: str = "") -> str:
    return (
        MARKER + f"Next ID: {next_id or prefix + '-1'}\n\n## In progress\n\n{HEAD}\n"
        f"## Blocked\n\n{BLOCKED}\n## Ready to build\n\n{HEAD}\n## Needs definition\n\n{HEAD}\n"
        + rules_block(RULE.replace("XY-", f"{prefix}-"), checker=CHECKER)
    )


def project(folder: Path, name: str, prefix: str, next_id: str = "", notes: str = "") -> None:
    folder.mkdir(parents=True, exist_ok=True)
    (folder / f"{name}-backlog.md").write_text(backlog(prefix, next_id), encoding="utf-8")
    (folder / f"{name}-archive.md").write_text(ARCHIVE, encoding="utf-8")
    (folder / f"{name}-notes.md").write_text(notes or MARKER + "# notes\n", encoding="utf-8")


def link(path: str) -> str:
    return f"[{path}]({path})"


def registry(*rows: tuple[str, str, str], templates: tuple[str, ...] = (), extra: str = "") -> str:
    text = MARKER + "# r notes\n\n" + REGISTRY_HEAD
    text += "".join(f"| {n} | {p} | {link(b)} |\n" for n, p, b in rows)
    if templates:
        text += "\n## Backlog templates\n\n| Template |\n|---|\n"
        text += "".join(f"| {link(t)} |\n" for t in templates)
    return text + extra


ROOT_ROW = ("r", "RR", "r-backlog.md")
SKILL_ROW = ("one", "ON", "skills/one/one-backlog.md")
TEMPLATE = "kit/assets/project-backlog.md"


def clean_repo(tmp_path: Path, notes: str = "") -> Path:
    """A root project `r` and one skill `one`, both registered, and the template if listed."""
    project(tmp_path / "skills" / "one", "one", "ON")
    text = notes or registry(ROOT_ROW, SKILL_ROW, templates=(TEMPLATE,))
    if TEMPLATE in text:
        (tmp_path / "kit" / "assets").mkdir(parents=True)
        (tmp_path / TEMPLATE).write_text("template", encoding="utf-8")
    project(tmp_path, "r", "RR", notes=text)
    return tmp_path


def run(*args, env=None, cwd=None):
    base = {k: v for k, v in os.environ.items() if k != "CHECK_BACKLOG_PRIVATE_FILE"}
    r = subprocess.run(
        [sys.executable, str(SCRIPT), *map(str, args)],
        check=False,
        capture_output=True,
        text=True,
        encoding="utf-8",
        env={**base, **(env or {})},
        cwd=cwd,
    )
    return r.returncode, r.stdout


def findings(out: str) -> list[str]:
    """The gate's own lines: everything before the first per-project run."""
    lines = out.splitlines()
    cut = next((i for i, line in enumerate(lines) if line.startswith("== ")), len(lines) - 1)
    return lines[:cut]


def test_clean_repo_passes(tmp_path):
    code, out = run("r", clean_repo(tmp_path))
    assert code == 0, out
    assert findings(out) == []
    assert "== r (RR): r-backlog.md" in out
    assert "== one (ON): skills/one/one-backlog.md" in out
    assert out.splitlines()[-1] == "all clean"


def test_unregistered_backlog_fails(tmp_path):
    clean_repo(tmp_path)
    project(tmp_path / "skills" / "two", "two", "TW")
    code, out = run("r", tmp_path)
    assert code == 1
    assert findings(out) == [
        "skills/two/two-backlog.md is not in the registry or the templates list"
    ]


def test_backlog_name_in_any_case_is_found(tmp_path):
    clean_repo(tmp_path)
    (tmp_path / "skills" / "one" / "Old-BACKLOG.md").write_text("x", encoding="utf-8")
    code, out = run("r", tmp_path)
    assert code == 1
    assert findings(out) == [
        "skills/one/Old-BACKLOG.md is not in the registry or the templates list"
    ]


def test_git_folder_is_skipped(tmp_path):
    clean_repo(tmp_path)
    (tmp_path / ".git").mkdir()
    (tmp_path / ".git" / "x-backlog.md").write_text("x", encoding="utf-8")
    code, out = run("r", tmp_path)
    assert code == 0, out


@pytest.mark.parametrize(
    "folder",
    [
        ".claude/skills/tool",
        ".agents/skills/tool",
        "app/.claude/skills/tool",
        ".claude/worktrees/x",
    ],
)
def test_a_copy_in_an_ai_tools_folder_is_a_note_not_a_finding(tmp_path, folder):
    clean_repo(tmp_path)
    (tmp_path / folder).mkdir(parents=True)
    (tmp_path / folder / "tool-backlog.md").write_text("x", encoding="utf-8")
    code, out = run("r", tmp_path)
    assert code == 0, out
    assert findings(out) == [
        f"note: {folder}/tool-backlog.md is not registered, so not checked; "
        "add a row if it is yours"
    ]


def test_a_registered_backlog_in_an_ai_tools_folder_is_still_checked(tmp_path):
    path = ".claude/skills/two/two-backlog.md"
    clean_repo(tmp_path, notes=registry(ROOT_ROW, SKILL_ROW, ("two", "TW", path)))
    project(tmp_path / ".claude" / "skills" / "two", "two", "TW")
    (tmp_path / ".claude" / "skills" / "two" / "two-notes.md").unlink()
    code, out = run("r", tmp_path)
    assert code != 0
    assert findings(out) == []
    assert f"== two (TW): {path}" in out


@pytest.mark.parametrize("folder", [".claude-old", "claude", "docs/x.agents"])
def test_a_folder_named_almost_like_an_ai_tools_folder_is_not_left_out(tmp_path, folder):
    clean_repo(tmp_path)
    (tmp_path / folder).mkdir(parents=True)
    (tmp_path / folder / "tool-backlog.md").write_text("x", encoding="utf-8")
    code, out = run("r", tmp_path)
    assert code == 1
    assert findings(out) == [
        f"{folder}/tool-backlog.md is not in the registry or the templates list"
    ]


def test_registered_backlog_that_is_missing_fails(tmp_path):
    notes = registry(ROOT_ROW, SKILL_ROW, ("gone", "GO", "skills/gone/gone-backlog.md"))
    clean_repo(tmp_path, notes=notes)
    code, out = run("r", tmp_path)
    assert code == 1
    assert findings(out) == ["skills/gone/gone-backlog.md is registered but does not exist"]
    assert "== gone" not in out


def test_missing_template_fails(tmp_path):
    clean_repo(tmp_path)
    (tmp_path / TEMPLATE).unlink()
    code, out = run("r", tmp_path)
    assert code == 1
    assert findings(out) == [f"{TEMPLATE} is registered but does not exist"]


def test_duplicate_prefix_fails(tmp_path):
    notes = registry(ROOT_ROW, ("one", "RR", "skills/one/one-backlog.md"))
    clean_repo(tmp_path, notes=notes)
    code, out = run("r", tmp_path)
    assert code == 1
    assert findings(out) == ["the registry names prefix 'RR' more than once"]


def test_duplicate_project_and_path_fail(tmp_path):
    notes = registry(ROOT_ROW, SKILL_ROW, ("one", "OX", "skills/one/one-backlog.md"))
    clean_repo(tmp_path, notes=notes)
    code, out = run("r", tmp_path)
    assert code == 1
    assert findings(out) == [
        "the registry names project 'one' more than once",
        "the registry names backlog 'skills/one/one-backlog.md' more than once",
    ]


def test_path_both_backlog_and_template_fails(tmp_path):
    path = "skills/one/assets/one-backlog.md"
    notes = registry(ROOT_ROW, ("one", "ON", path), templates=(path,))
    clean_repo(tmp_path, notes=notes)
    project(tmp_path / "skills" / "one" / "assets", "one", "ON")
    (tmp_path / "skills" / "one" / "one-backlog.md").unlink()
    code, out = run("r", tmp_path)
    assert code == 1
    assert findings(out) == [f"{path!r} is listed both as a backlog and as a template"]


def test_root_project_must_be_registered(tmp_path):
    notes = registry(SKILL_ROW, templates=(TEMPLATE,))
    clean_repo(tmp_path, notes=notes)
    code, out = run("r", tmp_path)
    assert code == 1
    assert findings(out) == [
        "the registry has no row for the root project 'r'",
        "r-backlog.md is not in the registry or the templates list",
    ]


def test_no_registry_section_fails(tmp_path):
    clean_repo(tmp_path, notes=MARKER + "# r notes\n")
    code, out = run("r", tmp_path)
    assert code == 1
    assert findings(out) == [
        "r-notes.md has no '## Prefix registry' section",
        "the registry has no row for the root project 'r'",
        "r-backlog.md is not in the registry or the templates list",
        "skills/one/one-backlog.md is not in the registry or the templates list",
    ]


def test_second_registry_section_fails(tmp_path):
    notes = registry(ROOT_ROW, SKILL_ROW, templates=(TEMPLATE,))
    clean_repo(tmp_path, notes=notes + "\n## Prefix registry\n\nagain\n")
    code, out = run("r", tmp_path)
    assert code == 1
    assert findings(out) == ["r-notes.md: section 'Prefix registry' appears 2 times"]


def test_renamed_registry_column_fails(tmp_path):
    notes = registry(ROOT_ROW, SKILL_ROW, templates=(TEMPLATE,))
    clean_repo(tmp_path, notes=notes.replace("| Prefix |", "| Code |"))
    code, out = run("r", tmp_path)
    assert code == 1
    assert findings(out)[0] == (
        "r-notes.md 'Prefix registry' has columns ['Project', 'Code', 'Backlog'], "
        "expected ['Project', 'Prefix', 'Backlog']"
    )


def test_registry_without_separator_fails(tmp_path):
    notes = registry(ROOT_ROW, SKILL_ROW, templates=(TEMPLATE,))
    clean_repo(tmp_path, notes=notes.replace("|---|---|---|\n", ""))
    code, out = run("r", tmp_path)
    assert code == 1
    assert findings(out)[0] == (
        "r-notes.md 'Prefix registry': the table has no separator row under its header"
    )


def test_registry_with_two_tables_fails(tmp_path):
    notes = registry(ROOT_ROW, SKILL_ROW, templates=(TEMPLATE,))
    split = notes.replace("| one |", "\n| one |", 1)
    clean_repo(tmp_path, notes=split)
    code, out = run("r", tmp_path)
    assert code == 1
    assert findings(out)[0] == "r-notes.md 'Prefix registry' has 2 tables, expected 1"


def test_empty_registry_table_fails(tmp_path):
    clean_repo(tmp_path, notes=MARKER + REGISTRY_HEAD)
    code, out = run("r", tmp_path)
    assert code == 1
    assert findings(out)[0] == "r-notes.md 'Prefix registry': the table has no rows"


def test_short_registry_row_fails(tmp_path):
    notes = registry(ROOT_ROW, SKILL_ROW, templates=(TEMPLATE,))
    clean_repo(tmp_path, notes=notes.replace("| one | ON |", "| one |"))
    code, out = run("r", tmp_path)
    assert code == 1
    assert "has 2 cells, expected 3" in findings(out)[0]


def test_indented_table_line_fails(tmp_path):
    notes = registry(ROOT_ROW, SKILL_ROW, templates=(TEMPLATE,))
    clean_repo(tmp_path, notes=notes.replace("| one |", "  | one |"))
    code, out = run("r", tmp_path)
    assert code == 1
    assert "is an indented table line" in findings(out)[0]


def test_bad_prefix_fails(tmp_path):
    notes = registry(ROOT_ROW, ("one", "On", "skills/one/one-backlog.md"))
    clean_repo(tmp_path, notes=notes)
    code, out = run("r", tmp_path)
    assert code == 1
    assert findings(out) == [
        "r-notes.md line 9: prefix 'On' is not two or three capital letters",
        "skills/one/one-backlog.md is not in the registry or the templates list",
    ]


def test_bad_project_name_fails(tmp_path):
    notes = registry(ROOT_ROW, ("-one", "ON", "skills/one/-one-backlog.md"))
    clean_repo(tmp_path, notes=notes)
    code, out = run("r", tmp_path)
    assert code == 1
    assert findings(out)[0] == "r-notes.md line 9: project '-one' is not a project name"


def test_backlog_named_for_another_project_fails(tmp_path):
    notes = registry(ROOT_ROW, ("uno", "ON", "skills/one/one-backlog.md"))
    clean_repo(tmp_path, notes=notes)
    code, out = run("r", tmp_path)
    assert code == 1
    assert findings(out) == [
        "r-notes.md line 9: 'skills/one/one-backlog.md' is not named uno-backlog.md",
        "skills/one/one-backlog.md is not in the registry or the templates list",
    ]


def test_link_text_must_match_target(tmp_path):
    notes = registry(ROOT_ROW, SKILL_ROW, templates=(TEMPLATE,))
    bad = notes.replace("[skills/one/one-backlog.md]", "[one]")
    clean_repo(tmp_path, notes=bad)
    code, out = run("r", tmp_path)
    assert code == 1
    assert findings(out)[0] == (
        "r-notes.md line 9: '[one](skills/one/one-backlog.md)' is not one link whose text "
        "and target are its path"
    )


def test_path_that_leaves_the_repo_fails(tmp_path):
    bad = (
        "../one-backlog.md",
        "skills\\one\\one-backlog.md",
        "/one-backlog.md",
        "c:one-backlog.md",
    )
    for i, path in enumerate(bad):
        notes = registry(ROOT_ROW, ("one", "ON", path))
        repo = tmp_path / str(i)
        repo.mkdir()
        clean_repo(repo, notes=notes)
        code, out = run("r", repo)
        assert code == 1
        assert findings(out)[0] == (
            f"r-notes.md line 9: {path!r} is not a plain repo-relative path with '/' separators"
        )


def test_finding_in_one_backlog_fails_the_gate(tmp_path):
    clean_repo(tmp_path)
    project(tmp_path / "skills" / "one", "one", "ON", next_id="ON-5")
    code, out = run("r", tmp_path)
    assert code == 1
    assert findings(out) == []
    assert "Next ID 5 should be 1, one above the highest ID 0" in out
    assert out.splitlines()[-1] == "the backlogs have findings or errors"


def test_input_error_in_one_backlog_exits_2(tmp_path):
    clean_repo(tmp_path)
    (tmp_path / "skills" / "one" / "one-archive.md").unlink()
    code, out = run("r", tmp_path)
    assert code == 2
    assert "missing:" in out


def test_input_error_outranks_a_finding(tmp_path):
    clean_repo(tmp_path)
    (tmp_path / "skills" / "one" / "one-archive.md").unlink()
    project(tmp_path / "skills" / "two", "two", "TW")
    code, _ = run("r", tmp_path)
    assert code == 2


def test_options_after_separator_reach_every_run(tmp_path):
    clean_repo(tmp_path)
    notes = tmp_path / "skills" / "one" / "one-notes.md"
    notes.write_text(MARKER + "# notes\n\nSecret QQZ-9 here.\n", encoding="utf-8")
    code, out = run("r", tmp_path, "--", "--private-id", "QQZ-[0-9]+")
    assert code == 1
    assert "== one (ON)" in out
    code, _ = run("r", tmp_path)
    assert code == 0


def test_missing_notes_exits_2(tmp_path):
    clean_repo(tmp_path)
    (tmp_path / "r-notes.md").unlink()
    code, out = run("r", tmp_path)
    assert code == 2
    assert out.startswith("missing:")


def test_notes_not_utf8_exits_2(tmp_path):
    clean_repo(tmp_path)
    (tmp_path / "r-notes.md").write_bytes(b"\xff\xfe\x00bad")
    code, out = run("r", tmp_path)
    assert code == 2
    assert "is not valid UTF-8" in out


def test_bad_arguments_exit_2(tmp_path):
    clean_repo(tmp_path)
    assert run()[0] == 2
    assert run("r", tmp_path, "extra")[0] == 2
    assert run("r", "--bogus")[0] == 2
    assert run("r", tmp_path / "nowhere")[0] == 2


def test_empty_root_is_an_error_not_the_current_folder(tmp_path):
    clean_repo(tmp_path)
    code, out = run("r", "", cwd=tmp_path)
    assert code == 2
    assert out.startswith("root must be an existing directory")


def test_root_that_looks_like_an_option_is_an_error(tmp_path):
    clean_repo(tmp_path)
    (tmp_path / "-x").mkdir()
    clean_repo(tmp_path / "-x")
    code, out = run("r", "-x", cwd=tmp_path)
    assert code == 2
    assert out.startswith("usage:")


def test_project_that_is_a_path_is_an_error(tmp_path):
    clean_repo(tmp_path)
    code, out = run("../r", tmp_path / "skills")
    assert code == 2
    assert out.startswith("project must be")


def test_missing_check_backlog_exits_2(tmp_path):
    clean_repo(tmp_path)
    lone = tmp_path / "lone"
    lone.mkdir()
    (lone / SCRIPT.name).write_text(SCRIPT.read_text(encoding="utf-8"), encoding="utf-8")
    r = subprocess.run(
        [sys.executable, str(lone / SCRIPT.name), "r", str(tmp_path)],
        check=False,
        capture_output=True,
        text=True,
        encoding="utf-8",
    )
    assert r.returncode == 2
    assert r.stdout.startswith("check_backlog.py is missing")


def test_registry_section_with_no_table_fails(tmp_path):
    clean_repo(tmp_path, notes=MARKER + "## Prefix registry\n\nNo table yet.\n")
    code, out = run("r", tmp_path)
    assert code == 1
    assert findings(out)[0] == "r-notes.md 'Prefix registry' has 0 tables, expected 1"


def test_registry_with_only_a_header_fails(tmp_path):
    clean_repo(tmp_path, notes=MARKER + "## Prefix registry\n\n| Project | Prefix | Backlog |\n")
    code, out = run("r", tmp_path)
    assert code == 1
    assert findings(out)[0] == (
        "r-notes.md 'Prefix registry': the table has no separator row under its header"
    )


def test_separator_with_too_few_cells_fails(tmp_path):
    notes = registry(ROOT_ROW, SKILL_ROW, templates=(TEMPLATE,))
    clean_repo(tmp_path, notes=notes.replace("|---|---|---|", "|---|---|", 1))
    code, out = run("r", tmp_path)
    assert code == 1
    assert findings(out)[0] == (
        "r-notes.md 'Prefix registry': the table has no separator row under its header"
    )


def test_board_listed_as_template_fails(tmp_path):
    notes = registry(ROOT_ROW, templates=("skills/one/one-backlog.md",))
    clean_repo(tmp_path, notes=notes)
    code, out = run("r", tmp_path)
    assert code == 1
    assert findings(out) == [
        "r-notes.md line 14: template 'skills/one/one-backlog.md' is not under an assets/ folder",
        "skills/one/one-backlog.md is not in the registry or the templates list",
    ]


def test_duplicate_template_fails(tmp_path):
    clean_repo(tmp_path, notes=registry(ROOT_ROW, SKILL_ROW, templates=(TEMPLATE, TEMPLATE)))
    code, out = run("r", tmp_path)
    assert code == 1
    assert findings(out) == [f"the registry names template {TEMPLATE!r} more than once"]


def test_help_only_alone(tmp_path):
    code, out = run("--help")
    assert code == 0
    assert "Prefix registry" in out
    assert run("-h", tmp_path)[0] == 2


def test_root_defaults_to_current_folder(tmp_path):
    clean_repo(tmp_path)
    r = subprocess.run(
        [sys.executable, str(SCRIPT), "r"],
        check=False,
        capture_output=True,
        text=True,
        encoding="utf-8",
        cwd=tmp_path,
    )
    assert r.returncode == 0, r.stdout


# --merged: a commit on the main branch whose Closes: line names a row that is still open


def open_row(prefix: str, n: int) -> str:
    cells = "Item | agent | Does a thing. | Edit [a.py](scripts/a.py) | The check exits 0"
    return f"| {prefix}-{n} | {cells} |\n"


def git(repo: Path, *args: str, text: str | None = None) -> str:
    env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
    who = ["-c", "user.name=t", "-c", "user.email=t@example.com", "-c", "commit.gpgsign=false"]
    r = subprocess.run(
        ["git", *who, *args],
        check=True,
        capture_output=True,
        cwd=repo,
        env=env,
        input=text,
        encoding="utf-8",
    )
    return r.stdout.strip()


def commit(repo: Path, message: str, *parents: str) -> str:
    """Add a commit with this message to the checked-out branch, and return its hash."""
    tree = git(repo, "hash-object", "-t", "tree", "-w", "--stdin", text="")
    flags = [x for parent in parents for x in ("-p", parent)]
    new = git(repo, "commit-tree", tree, *flags, "-F", "-", text=message)
    git(repo, "update-ref", "HEAD", new)
    return new


def repo_with_open_row(tmp_path: Path, *messages: str, n: int = 1) -> Path:
    """The clean repo, with row ON-<n> in Ready to build, and one commit for each message."""
    clean_repo(tmp_path)
    path = tmp_path / "skills" / "one" / "one-backlog.md"
    text = path.read_text(encoding="utf-8")
    head = "## Ready to build\n\n" + HEAD
    text = text.replace(head, head + open_row("ON", n), 1)
    text = text.replace("Next ID: ON-1", f"Next ID: ON-{n + 1}", 1)
    path.write_text(text, encoding="utf-8")
    git(tmp_path, "init", "-q")
    last: list[str] = []
    for message in messages:
        last = [commit(tmp_path, message, *last)]
    return tmp_path


OPEN = "closes ON-1, which is still open in skills/one/one-backlog.md"


def test_a_commit_that_closes_an_open_row_fails(tmp_path):
    repo = repo_with_open_row(tmp_path, "start", "feat: do it (#40)\n\nText.\n\nCloses: ON-1\n")
    code, out = run("r", repo, "--merged")
    assert code == 1, out
    assert findings(out) == ["commits read: 2, with a Closes: line: 1", f"PR #40 {OPEN}"]


def test_newer_commits_that_close_nothing_do_not_end_the_search(tmp_path):
    newer = ["chore: tidy", "chore(backlog): sync (#41)\n\nCloses: none, backlog sync"]
    for i, order in enumerate((newer, newer[::-1])):
        root = tmp_path / str(i)
        root.mkdir()
        repo = repo_with_open_row(root, "feat: do it (#40)\n\nCloses: ON-1", *order)
        code, out = run("r", repo, "--merged")
        assert code == 1, out
        assert findings(out) == ["commits read: 3, with a Closes: line: 2", f"PR #40 {OPEN}"]


def test_a_row_that_left_its_backlog_passes(tmp_path):
    repo = repo_with_open_row(tmp_path, "feat: do it (#40)\n\nCloses: ON-2", n=1)
    code, out = run("r", repo, "--merged")
    assert code == 0, out
    assert findings(out) == ["commits read: 1, with a Closes: line: 1"]


@pytest.mark.parametrize(
    ("subject", "name"),
    [
        ("feat: do it (#40)", "PR #40"),
        ("Merge pull request #40 from a/b", "PR #40"),
        ('Revert "x (#39)" (#40)', "PR #40"),
        ("fix #40 by hand", None),
    ],
)
def test_the_pull_request_comes_from_the_subject(tmp_path, subject, name):
    repo = repo_with_open_row(tmp_path, f"{subject}\n\nCloses: ON-1")
    _, out = run("r", repo, "--merged")
    name = name or "commit " + git(repo, "rev-parse", "--short", "HEAD")
    assert findings(out)[1:] == [f"{name} {OPEN}"]


@pytest.mark.parametrize(
    "trailer",
    [
        "Closes: ON-1.",
        "Closes: ON-1 and ON-2",
        "Closes: ON-2 ON-1",
        "Closes: ON-2; ON-1",
        "Closes: `ON-1`",
        "Closes: ON-1 (part)",
        "Closes:ON-1",
        "closes: ON-1, ON-1",
        "Closes: none\nCloses: ON-1",
        "Closes: RR-5, ZZ-1, ON-1",
    ],
)
def test_every_row_id_in_the_last_trailer_counts_once(tmp_path, trailer):
    repo = repo_with_open_row(tmp_path, f"x (#40)\n\n{trailer}")
    code, out = run("r", repo, "--merged")
    assert (code, findings(out)[1:]) == (1, [f"PR #40 {OPEN}"])


@pytest.mark.parametrize(
    "text",
    [
        "Closes: none, follow-up to the review, ON-1, and docs",
        "Closes: None. ON-1 was not this",
        "Closes: ON-16, XON-1, a-ON-1, ON-1-b",
        "It mentions Closes: ON-1 in a line",
        "Closes ON-1",
    ],
)
def test_text_that_closes_nothing_here(tmp_path, text):
    repo = repo_with_open_row(tmp_path, f"x (#40)\n\n{text}")
    code, out = run("r", repo, "--merged")
    assert (code, len(findings(out))) == (0, 1), out


@pytest.mark.parametrize("last", ["Closes: ON-2", "Closes: none, replaced"])
def test_an_id_on_an_earlier_closes_line_is_printed_but_does_not_fail(tmp_path, last):
    text = f"Closes: none, not ON-3\nCloses: ON-1, ON-2\nA line.\n{last}"
    repo = repo_with_open_row(tmp_path, f"x (#40)\n\n{text}")
    code, out = run("r", repo, "--merged")
    assert code == 0, out
    dropped = ["ON-1"] if last.endswith("ON-2") else ["ON-1", "ON-2"]
    assert findings(out)[1:] == [f"note: an earlier Closes: line of PR #40 was not read: {dropped}"]


def test_the_note_on_a_trailer_with_no_id_is_about_the_last_line(tmp_path):
    repo = repo_with_open_row(tmp_path, "x (#40)\n\nCloses: none, a first try\nCloses: the row")
    code, out = run("r", repo, "--merged")
    assert code == 0, out
    assert findings(out)[1:] == ["note: the Closes: line of PR #40 names no row ID: 'the row'"]


def test_an_open_row_whose_id_has_an_anchor_is_found(tmp_path):
    repo = repo_with_open_row(tmp_path, "x (#40)\n\nCloses: ON-1")
    path = repo / "skills" / "one" / "one-backlog.md"
    text = path.read_text(encoding="utf-8")
    assert text.count("| ON-1 |") == 1
    path.write_text(text.replace("| ON-1 |", '| <a id="on-1"></a>ON-1 |'), encoding="utf-8")
    code, out = run("r", repo, "--merged")
    assert (code, findings(out)[1:]) == (1, [f"PR #40 {OPEN}"]), out


@pytest.mark.parametrize(
    ("line", "slips"),
    [
        ("ON-2, on-1", ["on-1"]),
        ("ON-2, ON1 and On-3", ["ON1", "On-3"]),
        ("ON-2, #40, v2, utf-8-1, XUTF-8, a ON-3", []),
        ("none, on-1 is not done", []),
    ],
)
def test_text_like_an_id_beside_a_good_one_is_noted(tmp_path, line, slips):
    repo = repo_with_open_row(tmp_path, f"x (#40)\n\nCloses: {line}")
    code, out = run("r", repo, "--merged")
    said = f"note: the Closes: line of PR #40 has text like a row ID: {slips}"
    assert code == 0, out
    assert [x for x in out.splitlines() if x.startswith("note:")] == ([said] if slips else [])


@pytest.mark.parametrize("ids", ["ON-1", "ON-2, ON-1", "ON-1 ON-2", "ON-1\n"])
def test_a_trailer_joined_to_the_last_paragraph_is_read(tmp_path, ids):
    repo = repo_with_open_row(tmp_path, f"x (#40)\n\nText. Closes: {ids}")
    _, out = run("r", repo, "--merged")
    assert findings(out) == ["commits read: 1, with a Closes: line: 1", f"PR #40 {OPEN}"]


@pytest.mark.parametrize(
    "text",
    [
        "Text. Closes: ON-1 and more",
        "Text. Closes: ON-1\n\nMore text.",
        "Text. Closes: none, not ON-1",
        "Text. Discloses: ON-1",
        "Closes: ON-2\n\nText. Closes: ON-1",
    ],
)
def test_a_closes_inside_a_paragraph_is_not_a_trailer(tmp_path, text):
    repo = repo_with_open_row(tmp_path, f"x (#40)\n\n{text}")
    code, out = run("r", repo, "--merged")
    assert (code, len(findings(out))) == (0, 1), out


def test_an_id_two_closes_lines_name_is_read(tmp_path):
    repo = repo_with_open_row(tmp_path, "x (#40)\n\nCloses: ON-1\nCloses: ON-1")
    _, out = run("r", repo, "--merged")
    assert findings(out)[1:] == [f"PR #40 {OPEN}"]


def test_a_trailer_goes_on_in_the_indented_lines_under_it(tmp_path):
    repo = repo_with_open_row(tmp_path, "x (#40)\n\nCloses: ON-2,\n  ON-3,\n\tON-1")
    _, out = run("r", repo, "--merged")
    assert findings(out)[1:] == [f"PR #40 {OPEN}"]


def test_a_trailer_stops_at_a_line_that_is_not_indented(tmp_path):
    repo = repo_with_open_row(tmp_path, "x (#40)\n\nCloses: ON-2\nON-1 is next\n \n ON-1")
    code, out = run("r", repo, "--merged")
    assert (code, len(findings(out))) == (0, 1), out


def test_a_trailer_with_no_id_is_printed_but_does_not_fail(tmp_path):
    repo = repo_with_open_row(tmp_path, "x (#40)\n\nCloses: the row", "y (#41)\n\nCloses:")
    code, out = run("r", repo, "--merged")
    assert code == 0
    assert findings(out) == [
        "commits read: 2, with a Closes: line: 2",
        "note: the Closes: line of PR #41 names no row ID: ''",
        "note: the Closes: line of PR #40 names no row ID: 'the row'",
    ]


@pytest.mark.parametrize(
    ("section", "text", "flagged"),
    [
        ("Ready to build", "[#40](https://example.com/40) did half.", False),
        ("Ready to build", "Half.\u2028#40 did half.", False),
        ("Ready to build", "Half.\f#40 did half.", False),
        ("Ready to build", "#400, #4 and #40a did half.", True),
        ("Ready to build", "Copied from other/tool#40.", True),
        ("Ready to build", "See https://example.com/a/#40 and b.md#40.", True),
        ("In progress", "[#40](https://example.com/40)", True),
        ("In progress", "#40 did half, [#57](https://example.com/57) does the rest.", False),
        ("In progress", "#9 did half, [#40](https://example.com/40) does the rest.", True),
        ("In progress", "No link.", True),
    ],
)
def test_a_row_kept_open_on_purpose_names_the_pull_request(tmp_path, section, text, flagged):
    repo = repo_with_open_row(tmp_path, "x (#40)\n\nCloses: ON-1")
    path = repo / "skills" / "one" / "one-backlog.md"
    old = path.read_text(encoding="utf-8").replace("Does a thing.", text)
    path.write_text(old.replace("## Ready to build", f"## {section}"), encoding="utf-8")
    _, out = run("r", repo, "--merged")
    assert (f"PR #40 {OPEN}" in out) == flagged


def test_only_the_first_parent_of_a_merge_is_read(tmp_path):
    repo = repo_with_open_row(tmp_path, "start")
    start = git(repo, "rev-parse", "HEAD")
    side = commit(repo, "an imported commit\n\nCloses: ON-1", start)
    commit(repo, "Merge pull request #40 from a/b", start, side)
    code, out = run("r", repo, "--merged")
    assert (code, findings(out)) == (0, ["commits read: 2, with a Closes: line: 0"])


def test_a_shallow_clone_is_a_finding(tmp_path):
    source = repo_with_open_row(tmp_path / "source", "x (#40)\n\nCloses: ON-1", "y")
    repo = repo_with_open_row(tmp_path / "repo")
    git(repo, "fetch", "-q", "--depth=1", source.as_uri(), "HEAD:refs/heads/new")
    git(repo, "symbolic-ref", "HEAD", "refs/heads/new")
    code, out = run("r", repo, "--merged")
    assert code == 1
    assert findings(out) == ["--merged: this clone is shallow, so older commits are missing"]


def test_git_that_fails_or_is_missing_is_a_finding(tmp_path):
    repo = repo_with_open_row(tmp_path / "repo")  # no commit yet
    code, out = run("r", repo, "--merged")
    assert (code, findings(out)) == (1, ["--merged: `git log` failed with exit 128"])
    code, out = run("r", repo, "--merged", env={"GIT_DIR": str(tmp_path / "gone")})
    assert (code, findings(out)) == (1, ["--merged: `git rev-parse` failed with exit 128"])
    (tmp_path / "empty").mkdir()
    code, out = run("r", repo, "--merged", env={"PATH": str(tmp_path / "empty")})
    assert (code, findings(out)) == (1, ["--merged: `git` could not run"])


def test_the_option_can_stand_before_the_root(tmp_path):
    repo = repo_with_open_row(tmp_path, "x (#40)\n\nCloses: ON-1")
    code, out = run("r", "--merged", repo)
    assert (code, findings(out)[1:]) == (1, [f"PR #40 {OPEN}"])


def test_the_option_twice_or_with_another_one_prints_the_usage(tmp_path):
    repo = repo_with_open_row(tmp_path)
    for extra in (["--merged", "--merged"], ["--merged", "-x"], ["--merged=1"]):
        code, out = run("r", repo, *extra)
        assert (code, out.startswith("usage:")) == (2, True), out


def test_without_the_option_git_is_not_needed(tmp_path):
    (tmp_path / "empty").mkdir()
    repo = repo_with_open_row(tmp_path / "repo", "x (#40)\n\nCloses: ON-1")
    code, out = run("r", repo, env={"PATH": str(tmp_path / "empty")})
    assert (code, findings(out)) == (0, [])


def test_text_that_is_not_utf8_is_still_read(tmp_path):
    repo = repo_with_open_row(tmp_path, "start")
    path = repo / "skills" / "one" / "one-backlog.md"
    path.write_bytes(path.read_bytes().replace(b"Does a thing.", b"Caf\xe9."))
    tree = git(repo, "rev-parse", "HEAD^{tree}")
    raw = f"tree {tree}\nauthor t <t@example.com> 0 +0000\ncommitter t <t@example.com> 0 +0000\n\n"
    (tmp_path / "raw").write_bytes(raw.encode() + b"Caf\xe9 (#40)\n\nCloses: ON-1\n")
    git(repo, "update-ref", "HEAD", git(repo, "hash-object", "-t", "commit", "-w", "raw"))
    _, out = run("r", repo, "--merged")
    assert f"PR #40 {OPEN}" in out


# --due: a decision line whose Revisit or Reopens trigger has come due

NOTES = "skills/one/one-notes.md"


def decision(trigger: str) -> str:
    return f"- 2026-11-01. Decision: do it. Data: a run. Cost accepted: none. Revisit: {trigger}\n"


def deferred(trigger: str, collect: str = "counts") -> str:
    return f"- 2026-11-01. Deferred: a choice. Reopens: {trigger} Collect: {collect}.\n"


def repo_with_notes(tmp_path: Path, text: str) -> Path:
    """The clean repo, with ON-1 archived, ON-2 open, and `text` from line 4 of one's notes."""
    clean_repo(tmp_path)
    folder = tmp_path / "skills" / "one"
    board = backlog("ON", "ON-3")
    head = "## Ready to build\n\n" + HEAD
    board = board.replace(head, head + open_row("ON", 2), 1)
    (folder / "one-backlog.md").write_text(board, encoding="utf-8")
    shipped = "[#7](https://github.com/o/r/pull/7)"
    row = f'| <a id="on-1"></a>ON-1 | 2026-11-02 | Item | It works. | {shipped} |\n'
    sample = "\n<!-- sample\n| ON-9 | 2026-11-02 | Item | It works. | x |\n-->\n"
    (folder / "one-archive.md").write_text(ARCHIVE + row + sample, encoding="utf-8")
    (folder / "one-notes.md").write_text(f"{MARKER}# notes\n\n{text}", encoding="utf-8")
    return tmp_path


def due(tmp_path: Path, text: str, today: str = "2026-12-23") -> tuple[int, list[str]]:
    code, out = run("r", repo_with_notes(tmp_path, text), "--due", "--today", today)
    return code, findings(out)


@pytest.mark.parametrize("line, field", [(decision, "Revisit"), (deferred, "Reopens")])
@pytest.mark.parametrize(
    "trigger, why",
    [
        ("on 2026-12-22.", "2026-12-22 is here"),
        ("on 2026-12-23.", "2026-12-23 is here"),
        ("when ON-1 merges.", "ON-1 is in the archive"),
        ("when ON-2 merges, or ON-1 does.", "ON-1 is in the archive"),
        ("see Note: when ON-1 merges.", "ON-1 is in the archive"),
        ("closed-loop runs end with ON-1.", "ON-1 is in the archive"),
        ("when _ON-1_ merges.", "ON-1 is in the archive"),
        ("when ON-2/ON-1 merges.", "ON-1 is in the archive"),
        ("when [ON-1](one-backlog.md) merges.", "ON-1 is in the archive"),
        ("on _2026-12-01_.", "2026-12-01 is here"),
        ("in 2027-01-01/2026-12-01/2027-01-05.", "2026-12-01 is here"),
    ],
)
def test_a_trigger_that_has_come_due_fails(tmp_path, line, field, trigger, why):
    code, lines = due(tmp_path, line(trigger))
    assert code == 1
    assert lines == ["decision lines read: 1", f"{NOTES} line 4: {field} has come due: {why}"]


@pytest.mark.parametrize("line", [decision, deferred])
@pytest.mark.parametrize(
    "trigger",
    [
        "on 2026-12-24.",
        "when ON-2 merges.",
        "at the next sync.",
        "closed, ON-1 merged on 2026-12-01.",
        "Closed: ON-1 merged.",
        "closed",
        "`closed, kept on 2026-12-01`.",
        "**closed**, kept on 2026-12-01.",
        "when XON-1 or XON-1-x is there.",
        "on 1st May.",
        "when UTF-8 is gone.",
        "when icon-1 ships.",
    ],
)
def test_a_trigger_that_has_not_come_due_passes(tmp_path, line, trigger):
    assert due(tmp_path, line(trigger)) == (0, ["decision lines read: 1"])


def test_only_the_trigger_is_read_not_the_other_fields(tmp_path):
    text = deferred("at the next sync.", collect="what ON-1 did by 2026-12-01")
    text += "- 2026-11-01. Decision: ON-1 first. Data: ON-1. Revisit: later. Cost accepted: ON-1.\n"
    text += "- 2026-11-01. Dial (adaptive): ON-1 = 2. Moves on: ON-1.\n"
    assert due(tmp_path, text) == (0, ["decision lines read: 2"])


def test_a_decision_can_go_on_in_indented_lines(tmp_path):
    text = "2026-11-01. Decision: do it.\n  Data: a run. Revisit: when\n  ON-1 merges.\n\nON-1\n"
    want = f"{NOTES} line 4: Revisit has come due: ON-1 is in the archive"
    assert due(tmp_path, text) == (1, ["decision lines read: 1", want])


@pytest.mark.parametrize(
    "text, what",
    [
        ("2026-11-01. Decision: do it. Data: a run.\n", "Decision of 2026-11-01 has no Revisit:"),
        ("2026-11-01. Decision: do it. Revisit:\n", "Decision of 2026-11-01 has no Revisit:"),
        ("2026-11-01. Decision: x. Reopens: later.\n", "Decision of 2026-11-01 has no Revisit:"),
        ("2026-11-01. Deferred: x. Revisit: later.\n", "Deferred of 2026-11-01 has no Reopens:"),
    ],
)
def test_a_line_with_no_trigger_fails(tmp_path, text, what):
    want = [f"{NOTES} line 4: the {what} text"]
    assert due(tmp_path, text) == (1, ["decision lines read: 1", *want])


@pytest.mark.parametrize(
    ("line", "field"),
    [
        (
            "- 2026-11-01. Decision: the check reads `Revisit:` text. Data: a run. "
            "Cost accepted: none.",
            "Revisit",
        ),
        ("- 2026-11-01. Deferred: whether to rename `Reopens:`. Collect: counts.", "Reopens"),
        (
            "- 2026-11-01. Decision: write `Data: <x>. Revisit: <when>` once. Data: a run. "
            "Cost accepted: none.",
            "Revisit",
        ),
        ("- 2026-11-01. Decision: refuse `**Revisit:**`. Data: a run.", "Revisit"),
        ("- 2026-11-01. Decision: x. Data: a run. **Revisit:**", "Revisit"),
        ("- 2026-11-01. Decision: x. Data: a run. Revisit: <when>.", "Revisit"),
        ("- 2026-11-01. Deferred: x. Reopens: <trigger or date>. Collect: counts.", "Reopens"),
    ],
)
def test_a_field_name_in_code_is_not_a_trigger(tmp_path, line, field):
    kind = {"Revisit": "Decision", "Reopens": "Deferred"}[field]
    why = f"{NOTES} line 4: the {kind} of 2026-11-01 has no {field}: text"
    assert due(tmp_path, line) == (1, ["decision lines read: 1", why])


@pytest.mark.parametrize("text", ["`2026-11-01. Deferred: x. Reopens: y`", "`**Revisit:**`"])
def test_a_field_name_in_code_outside_a_decision_is_no_finding(tmp_path, text):
    assert due(tmp_path, f"The old form was {text}.") == (0, ["decision lines read: 0"])


def test_a_field_name_in_code_does_not_end_a_trigger(tmp_path):
    text = decision("when the `x. Collect: y` shape changes, or on 2026-12-01.")
    code, lines = due(tmp_path, text)
    assert code == 1
    assert lines[1:] == [f"{NOTES} line 4: Revisit has come due: 2026-12-01 is here"]


def test_a_wrapped_field_name_ends_a_trigger(tmp_path):
    text = decision("later. Cost\n  accepted: the time ON-1 took.")
    assert due(tmp_path, text) == (0, ["decision lines read: 1"])


def test_a_row_id_with_a_letter_after_it_is_reported(tmp_path):
    want = f"{NOTES} line 4: Revisit names ON-1a, not written like a row ID"
    assert due(tmp_path, decision("when ON-1a merges."))[1][1:] == [want]


def test_a_trigger_that_can_never_come_due_fails(tmp_path):
    # ON-9 is only in the archive's sample comment
    code, lines = due(tmp_path, decision("on 2026-02-30, or when ON-8 or ON-9 merges."))
    assert code == 1
    assert lines[1:] == [
        f"{NOTES} line 4: Revisit names 2026-02-30, which is not a day",
        f"{NOTES} line 4: Revisit names ON-8, which is not a row",
        f"{NOTES} line 4: Revisit names ON-9, which is not a row",
    ]


YEAR = "2026, but not in a YYYY-MM-DD date"


@pytest.mark.parametrize(
    "trigger, why",
    [
        ("on 2026-12-1.", YEAR),
        ("on 2026/12/01.", YEAR),
        ("on 2026\u201112\u201101.", YEAR),
        ("on 01.12.2026, or in _2026_.", YEAR),
        ("on 1 December 2026.", YEAR),
        ("in 2026-12.", YEAR),
        ("in early 2026.", YEAR),
        ("when 2026-12-01-b is there.", YEAR),
        ("on 20261201 or 12026 or in 2099.", "2099, but not in a YYYY-MM-DD date"),
        ("when ON\u20111 merges.", "ON\u20111, not written like a row ID"),
        ("when ON\u20131 merges.", "ON\u20131, not written like a row ID"),
        ("when ON_1 merges.", "ON_1, not written like a row ID"),
        ("when ON--1 merges.", "ON--1, not written like a row ID"),
        ("when ON - 1 merges.", "ON - 1, not written like a row ID"),
        ("when ON 1 merges.", "ON 1, not written like a row ID"),
        ("when _on-1_ merges.", "on-1, not written like a row ID"),
        ("when on--1 merges.", "on--1, not written like a row ID"),
        ("when on_1 merges.", "on_1, not written like a row ID"),
        ("when on:1 merges.", "on:1, not written like a row ID"),
        # The date is read first and taken out, so this ID is what is left.
        ("when ON 2027-01-01 5 ships.", "ON   5, not written like a row ID"),
        ("when ON1 merges, ON1 at last.", "ON1, not written like a row ID"),
        ("when ON-1-ON-2 merge.", "ON-1-ON-2, not written like a row ID"),
        ("after the ON-1-related work.", "ON-1-related, not written like a row ID"),
        ("in the post-ON-1 clean-up.", "post-ON-1, not written like a row ID"),
        ("when ON-1- merges.", "ON-1-, not written like a row ID"),
        ("when XX-8-ON-1a merges.", "XX-8-ON-1a, not written like a row ID"),
        ("when on1-on2 merge.", "on1-on2, not written like a row ID"),
        ("when ON-1st merges.", "ON-1st, not written like a row ID"),
        ("after ON-1and ON-2.", "ON-1and, not written like a row ID"),
        ("when ON_1st merges.", "ON_1st, not written like a row ID"),
        ("when ON 1st merges.", "ON 1st, not written like a row ID"),
        ("after the x-ON--1 work.", "x-ON--1, not written like a row ID"),
        ("after the x-ON_1 work.", "x-ON_1, not written like a row ID"),
        ("afterON-1 merges.", "afterON-1, not written like a row ID"),
        ("after the x-1ON_1 work.", "x-1ON_1, not written like a row ID"),
    ],
)
def test_a_mistyped_date_or_row_id_fails(tmp_path, trigger, why):
    want = f"{NOTES} line 4: Revisit names {why}"
    assert due(tmp_path, decision(trigger)) == (1, ["decision lines read: 1", want])


@pytest.mark.parametrize(
    "trigger",
    [
        "when utf-8 or UTF8 is gone.",
        "from 2027-12-01\u20132027-12-05, or on: 12 rows.",
        "when [the row](../one-backlog.md#on-1) is done.",
        "when https://example.com/2026/12/1/on-1 says so.",
        "when [it](https://example.com/2026-12-01/ON-1) says so.",
    ],
)
def test_a_word_or_an_address_is_not_a_mistyped_trigger(tmp_path, trigger):
    assert due(tmp_path, decision(trigger)) == (0, ["decision lines read: 1"])


STRAY = (
    "this trigger is not read, because its line does not start "
    "'- YYYY-MM-DD. Decision:' or '- YYYY-MM-DD. Deferred:'"
)


@pytest.mark.parametrize(
    "start",
    [
        "* 2026-11-01. Decision:",
        "+ 2026-11-01. Decision:",
        "-  2026-11-01. Decision:",
        "- **2026-11-01. Decision:**",
        "- 2026-11-01. **Decision**:",
        "- 2026-11-01 Decision:",
        "- 2026-1-1. Decision:",
        "- 2026/11/01. Decision:",
        "- 2026-11-01. decision:",
        "- 2026-11-01. DEFERRED:",
        "- Decision:",
        "DECISION:",
        "1. 2026-11-01. Decision:",
        "2) 2026-11-01. Decision:",
        "- 2026-11-01, Decision:",
        "- 2026-11-01 - Decision:",
        "- 2026-11-01 \u2013 Decision:",
        "- 2026-11-01 \u2014 Deferred:",
        "- 2026-11-01. Decision :",
        "- _2026-11-01. Decision:_",
        "- 2026-11-01. _Decision_ :",
        "- [ ] 2026-11-01. Decision:",
        "> 2026-11-01. Decision:",
        "## Decision:",
        "- 2026-11-01. Decision (final):",
        "- 2026-11-01. _Deferred_ by the maintainer:",
        "- 2026-11-01. Decision -",
        "- 2026-11-01. Decision;",
        "2026/11/01. Deferred,",
        "- [ ] _2026-11-01._ Decision.",
        "- [x] 2026-11-01. Decision:",
        "- 01/11/2026. Decision:",
        "- 2026-11-01. The decision is to",
        "- 2026-11-01. Dial (adaptive): x = 2.",
        "| Decision: |",
        "- We",
    ],
)
def test_a_decision_line_in_another_shape_fails(tmp_path, start):
    # the one before it is read, and does not swallow it
    text = decision("later.") + f"\n{start} do it. Revisit: when ON-1 merges.\n"
    assert due(tmp_path, text) == (1, ["decision lines read: 1", f"{NOTES} line 6: {STRAY}"])


@pytest.mark.parametrize("name", ["**Revisit:**", "_Revisit_:", "revisit:", "Reopen :", "Reopens:"])
def test_a_field_name_that_is_not_read_fails(tmp_path, name):
    text = f"Kept as it is. {name} when ON-1 merges.\n"
    assert due(tmp_path, text) == (1, ["decision lines read: 0", f"{NOTES} line 4: {STRAY}"])


def test_two_field_names_on_a_line_are_one_finding(tmp_path):
    text = "One. Revisit: later. Two. Reopens: later.\nThree. Revisit: later.\n"
    want = [f"{NOTES} line {n}: {STRAY}" for n in (4, 5)]
    assert due(tmp_path, text) == (1, ["decision lines read: 0", *want])


def test_a_decision_under_another_is_read(tmp_path):
    text = decision("later.") + "  - 2026-11-01. Deferred: x. Reopens: when ON-1 merges.\n"
    code, lines = due(tmp_path, text)
    assert code == 1
    assert f"{NOTES} line 4: Reopens has come due: ON-1 is in the archive" in lines


def test_a_decision_after_one_in_another_shape_is_still_read(tmp_path):
    text = "- Decision: do it. Revisit: later.\n" + decision("when ON-1 merges.")
    code, lines = due(tmp_path, text)
    assert code == 1
    assert "decision lines read: 1" in lines
    assert any("Revisit has come due: ON-1 is in the archive" in line for line in lines)


@pytest.mark.parametrize(
    "line",
    [
        "The Decision: and Deferred: lines are above.",
        "- 2026-11-01. Dial (adaptive): x = 2. Moves on: ON-1.",
        "`Revisit:` says when, as with ON-1.",
        "We revisit ON-1, and it reopens at 5:00.",
    ],
)
def test_a_line_that_is_no_decision_is_left_alone(tmp_path, line):
    assert due(tmp_path, f"{line}\n") == (0, ["decision lines read: 0"])


def test_a_decision_can_go_on_after_a_blank_line(tmp_path):
    text = "- 2026-11-01. Decision: do it. Revisit: later, or\n\n  \n  when ON-1 merges.\n\nON-2\n"
    want = f"{NOTES} line 4: Revisit has come due: ON-1 is in the archive"
    assert due(tmp_path, text) == (1, ["decision lines read: 1", want])


GOES_ON = "goes on without an indent, so its last lines are not read: indent them"


@pytest.mark.parametrize(
    "text, line",
    [
        ("- 2026-11-01. Decision: do it. Revisit: later, or when\nON-1 merges.\n", 5),
        ("2026-11-01. Deferred: x. Reopens: later, or when\nON-1 merges.\n", 5),
        ("- 2026-11-01. Decision: do it.\n  Revisit: later, or\n2. ON-1 merges.\n", 6),
        ("- 2026-11-01. Decision: do it. Revisit: later, or\n#12 or ON-1 merges.\n", 5),
    ],
)
def test_a_decision_that_goes_on_without_an_indent_fails(tmp_path, text, line):
    code, lines = due(tmp_path, text)
    assert (code, lines) == (1, ["decision lines read: 1", f"{NOTES} line {line}: {GOES_ON}"])


@pytest.mark.parametrize(
    "after",
    [
        "\nON-1\n",
        " \t\nON-1\n",
        "- ON-1\n",
        "* ON-1\n",
        "+ ON-1\n",
        "1. ON-1\n",
        "1) ON-1\n",
        "## ON-1\n",
        "> ON-1\n",
        "| ON-1 |\n",
        "</details>\n",
        "---\n",
        "```\nON-1\n```\n",
        "<!-- ON-1 -->\n",
    ],
)
def test_a_new_block_ends_a_decision(tmp_path, after):
    assert due(tmp_path, decision("later.") + after) == (0, ["decision lines read: 1"])


@pytest.mark.parametrize("fence", ["```", "~~~~", "```text"])
def test_a_code_fence_that_is_never_closed_fails(tmp_path, fence):
    text = f"```\nsample\n```\n\n{fence}\nsample\n\n" + decision("when ON-1 merges.")
    want = f"{NOTES} line 8: this code fence is never closed, so nothing below it is read"
    assert due(tmp_path, text) == (1, ["decision lines read: 0", want])


def test_a_code_fence_closed_on_the_last_line_is_closed(tmp_path):
    text = decision("later.") + "\n```\nsample\n```"  # no newline after it
    assert due(tmp_path, text) == (0, ["decision lines read: 1"])


def test_a_code_fence_never_closed_in_an_archive_fails(tmp_path):
    repo = repo_with_notes(tmp_path, decision("later."))
    archive = repo / "skills" / "one" / "one-archive.md"
    text = archive.read_text(encoding="utf-8")
    archive.write_text(text + "\n```\n", encoding="utf-8")
    code, out = run("r", repo, "--due")
    line = text.count("\n") + 2
    want = (
        f"skills/one/one-archive.md line {line}: "
        "this code fence is never closed, so nothing below it is read"
    )
    assert code == 1
    assert findings(out) == ["decision lines read: 1", want]


def test_samples_are_not_read_and_line_numbers_are_kept(tmp_path):
    fired = decision("when ON-1 merges, ON-1 at last.")
    text = f"<!-- sample\n{fired}-->\n\n```\n{fired}```\n\n{fired}"
    want = f"{NOTES} line 12: Revisit has come due: ON-1 is in the archive"
    assert due(tmp_path, text) == (1, ["decision lines read: 1", want])


def test_every_notes_file_is_read_against_every_archive(tmp_path):
    repo = repo_with_notes(tmp_path, decision("later."))
    notes = repo / "r-notes.md"
    text = notes.read_text(encoding="utf-8") + "\n" + decision("when ON-1 merges.")
    notes.write_text(text, encoding="utf-8")
    code, out = run("r", repo, "--due")
    line = text.count("\n")
    want = f"r-notes.md line {line}: Revisit has come due: ON-1 is in the archive"
    assert (code, findings(out)) == (1, ["decision lines read: 2", want])


def test_rows_of_every_backlog_are_known(tmp_path):
    repo = repo_with_notes(tmp_path, decision("when RR-1 or RR-2 merges."))
    head = "## Ready to build\n\n" + HEAD
    board = backlog("RR", "RR-3").replace(head, head + open_row("RR", 2), 1)
    (repo / "r-backlog.md").write_text(board, encoding="utf-8")
    row = '| <a id="rr-1"></a>RR-1 | 2026-11-02 | Item | It works. | x |\n'
    (repo / "r-archive.md").write_text(ARCHIVE + row, encoding="utf-8")
    _, out = run("r", repo, "--due")
    want = f"{NOTES} line 4: Revisit has come due: RR-1 is in the archive"
    assert findings(out) == ["decision lines read: 1", want]


def test_a_closed_trigger_does_not_hide_the_next_one(tmp_path):
    text = decision("closed, it worked. Revisit: when ON-1 merges.")
    want = f"{NOTES} line 4: Revisit has come due: ON-1 is in the archive"
    assert due(tmp_path, text) == (1, ["decision lines read: 1", want])


def test_a_bad_byte_does_not_stop_the_read(tmp_path):
    repo = repo_with_notes(tmp_path, "")
    text = decision("when ON-1 merges.").encode() + b"\n\xff\n"
    (repo / NOTES).write_bytes(text)
    _, out = run("r", repo, "--due")
    want = f"{NOTES} line 1: Revisit has come due: ON-1 is in the archive"
    assert findings(out) == ["decision lines read: 1", want]


def test_the_date_can_stand_before_the_root(tmp_path):
    repo = repo_with_notes(tmp_path, decision("on 2026-12-22."))
    code, out = run("r", "--today", "2026-12-21", repo, "--due")
    assert (code, findings(out)) == (0, ["decision lines read: 1"])


def test_today_is_the_real_date_without_the_option(tmp_path):
    repo = repo_with_notes(tmp_path, decision("on 2026-01-01.") + decision("on 9999-01-01."))
    code, out = run("r", repo, "--due")
    want = f"{NOTES} line 4: Revisit has come due: 2026-01-01 is here"
    assert (code, findings(out)) == (1, ["decision lines read: 2", want])


def test_a_lost_notes_file_is_still_an_error(tmp_path):
    repo = repo_with_notes(tmp_path, "")
    (repo / "skills" / "one" / "one-notes.md").unlink()
    code, out = run("r", repo, "--due")
    assert (code, findings(out)) == (2, ["decision lines read: 0"])


def test_without_the_option_no_trigger_is_read(tmp_path):
    code, out = run("r", repo_with_notes(tmp_path, decision("when ON-1 merges.")))
    assert (code, findings(out)) == (0, [])


@pytest.mark.parametrize(
    "extra",
    [
        ["--due", "--due"],
        ["--today", "2026-12-23"],
        ["--due", "--today"],
        ["--due", "--today", "20261223"],
        ["--due", "--today", "2026-02-30"],
        ["--due", "--today", "2026-12-23", "--today", "2026-12-23"],
    ],
)
def test_bad_due_options_print_the_usage(tmp_path, extra):
    code, out = run("r", clean_repo(tmp_path), *extra)
    assert (code, out.startswith("usage:")) == (2, True), out
