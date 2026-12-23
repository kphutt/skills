"""Tests for check_all_backlogs.py. Run: python -m pytest scripts/test_check_all_backlogs.py

Each test builds its repo in a temporary folder, so no fixture file in this repo is ever found
by the gate itself.
"""

import importlib.util
import json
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


# --merged-prs: a merged PR whose Closes: line names a row that is still open


def open_row(prefix: str, n: int) -> str:
    cells = "Item | agent | Does a thing. | Edit [a.py](scripts/a.py) | The check exits 0"
    return f"| {prefix}-{n} | {cells} |\n"


def repo_with_open_row(tmp_path: Path, n: int = 1) -> Path:
    """The clean repo, with row ON-<n> in Ready to build of the skill `one`."""
    clean_repo(tmp_path)
    path = tmp_path / "skills" / "one" / "one-backlog.md"
    text = path.read_text(encoding="utf-8")
    head = "## Ready to build\n\n" + HEAD
    text = text.replace(head, head + open_row("ON", n), 1)
    text = text.replace("Next ID: ON-1", f"Next ID: ON-{n + 1}", 1)
    path.write_text(text, encoding="utf-8")
    return tmp_path


def prs_file(tmp_path: Path, *bodies: str) -> Path:
    data = [{"number": 40 + i, "body": b} for i, b in enumerate(bodies)]
    path = tmp_path / "merged.json"
    path.write_text(json.dumps(data), encoding="utf-8")
    return path


def test_merged_pr_naming_an_open_row_fails(tmp_path):
    repo = repo_with_open_row(tmp_path / "repo")
    f = prs_file(tmp_path, "Did it.\n\nCloses: ON-1\n")
    code, out = run("r", repo, "--merged-prs", f)
    assert code == 1, out
    assert findings(out) == [
        "merged PRs read: 1",
        "PR #40 closes ON-1, which is still open in skills/one/one-backlog.md",
    ]


def test_archived_row_passes(tmp_path):
    repo = repo_with_open_row(tmp_path / "repo", 1)
    f = prs_file(tmp_path, "Closes: ON-2", "")  # ON-2 is not a row here
    code, out = run("r", repo, f"--merged-prs={f}")
    assert code == 0, out
    assert findings(out) == ["merged PRs read: 2"]


def test_row_leaving_the_backlog_clears_the_finding(tmp_path):
    repo = repo_with_open_row(tmp_path / "repo")
    f = prs_file(tmp_path, "Closes: ON-1")
    assert run("r", repo, "--merged-prs", f)[0] == 1
    clean_repo(tmp_path / "again")
    assert run("r", tmp_path / "again", "--merged-prs", f)[0] == 0


def test_whole_ids_only_and_several_backlogs(tmp_path):
    repo = repo_with_open_row(tmp_path / "repo", 16)
    f = prs_file(tmp_path, "Closes: ON-1", "x\nCloses: RR-5, ON-16, ZZ-16")
    code, out = run("r", repo, "--merged-prs", f)
    assert code == 1
    assert [x for x in findings(out) if x.startswith("PR")] == [
        "PR #41 closes ON-16, which is still open in skills/one/one-backlog.md"
    ]


@pytest.mark.parametrize(
    ("section", "text", "flagged"),
    [
        ("Ready to build", "[#40](https://example.com/40) did half.", False),
        ("Ready to build", "#400 and #4 did half.", True),
        ("In progress", "[#40](https://example.com/40)", True),
        ("In progress", "#40 did half, [#57](https://example.com/57) does the rest.", False),
        ("In progress", "#9 did half, [#40](https://example.com/40) does the rest.", True),
        ("In progress", "No link.", True),
    ],
)
def test_a_row_kept_open_on_purpose_names_the_pull_request(tmp_path, section, text, flagged):
    repo = repo_with_open_row(tmp_path / "repo")
    path = repo / "skills" / "one" / "one-backlog.md"
    old = path.read_text(encoding="utf-8").replace("Does a thing.", text)
    path.write_text(old.replace("## Ready to build", f"## {section}"), encoding="utf-8")
    _, out = run("r", repo, "--merged-prs", prs_file(tmp_path, "Closes: ON-1"))
    assert ("PR #40 closes ON-1" in out) == flagged


def test_none_missing_and_earlier_trailers_are_ignored(tmp_path):
    repo = repo_with_open_row(tmp_path / "repo")
    f = prs_file(
        tmp_path,
        "Closes: none, ON-1 was not this",
        "no trailer, mentions ON-1 in text",
        "",
        "Closes: ON-1\nCloses: none, replaced",
    )
    code, out = run("r", repo, "--merged-prs", f)
    assert code == 0, out


def test_bad_files_are_findings(tmp_path):
    repo = repo_with_open_row(tmp_path / "repo")
    bad = {
        "notjson": "{oops",
        "dict": '{"number": 1, "body": ""}',
        "nonumber": '[{"body": ""}]',
        "strnumber": '[{"number": "1", "body": ""}]',
        "boolnumber": '[{"number": true, "body": ""}]',
        "nobody": '[{"number": 1}]',
        "nullbody": '[{"number": 1, "body": null}]',
        "notobject": "[1]",
    }
    for name, text in bad.items():
        f = tmp_path / f"{name}.json"
        f.write_text(text, encoding="utf-8")
        code, out = run("r", repo, "--merged-prs", f)
        assert code == 1, name
        says = (
            "is not JSON"
            if name == "notjson"
            else "is not a JSON list of objects with an integer 'number' and a string 'body'"
        )
        assert findings(out) == [f"--merged-prs: {str(f)!r} {says}"], name
    code, out = run("r", repo, "--merged-prs", tmp_path / "missing.json")
    assert code == 1
    missing = str(tmp_path / "missing.json")
    assert findings(out) == [f"--merged-prs: cannot read {missing!r} as UTF-8 text"]
    f = tmp_path / "binary.json"
    f.write_bytes(b"\xff\xfe\x00")
    assert run("r", repo, "--merged-prs", f)[0] == 1


def test_no_file_and_no_gh_is_a_finding(tmp_path):
    repo = repo_with_open_row(tmp_path / "repo")
    empty = tmp_path / "empty"
    empty.mkdir()
    code, out = run("r", repo, "--merged-prs", env={"PATH": str(empty)})
    assert code == 1, out
    assert findings(out) == ["--merged-prs: no FILE given and `gh` could not run"]


def test_the_option_can_stand_before_the_root(tmp_path):
    repo = repo_with_open_row(tmp_path / "repo")
    f = prs_file(tmp_path, "Closes: ON-1")
    for args in (["--merged-prs", f, repo], [f"--merged-prs={f}", repo]):
        code, out = run("r", *args)
        assert code == 1
        assert findings(out)[1].startswith("PR #40 closes ON-1")


def test_the_option_twice_or_with_another_one_prints_the_usage(tmp_path):
    repo = repo_with_open_row(tmp_path / "repo")
    f = prs_file(tmp_path)
    for extra in (
        ["--merged-prs", f, "--merged-prs", f],
        [f"--merged-prs={f}", f"--merged-prs={f}"],
        ["--merged-prs", "--other"],
        ["--merged-prs", "-x"],
    ):
        code, out = run("r", repo, *extra)
        assert (code, out.startswith("usage:")) == (2, True), out
    code, out = run("r", "--merged-prs", "-x", repo)
    assert (code, out.startswith("usage:")) == (2, True), out


def test_a_backlog_that_is_not_utf8_still_has_its_rows_read(tmp_path):
    repo = repo_with_open_row(tmp_path / "repo")
    path = repo / "skills" / "one" / "one-backlog.md"
    path.write_bytes(path.read_bytes().replace(b"Does a thing.", b"Caf\xe9."))
    _, out = run("r", repo, "--merged-prs", prs_file(tmp_path, "Closes: ON-1"))
    assert "PR #40 closes ON-1" in out


def load_module():
    spec = importlib.util.spec_from_file_location("check_all_backlogs_under_test", SCRIPT)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def fake_run(real, calls, gh_result, root):
    def run_(cmd, *a, **kw):
        calls.append(list(cmd))
        if cmd[0] == "gh":
            assert kw == {
                "check": False,  # with True, a failing gh is reported as one that is missing
                "capture_output": True,
                "text": True,
                "encoding": "utf-8",
                "errors": "replace",
                "timeout": 120,
                "cwd": root,
            }
            if isinstance(gh_result, Exception):
                raise gh_result
            return subprocess.CompletedProcess(cmd, gh_result[0], gh_result[1], "")
        return real(cmd, *a, **kw)

    return run_


def run_in_process(monkeypatch, capsys, args, gh_result=(0, "[]")):
    module = load_module()
    calls: list[list[str]] = []
    monkeypatch.setattr(
        module.subprocess, "run", fake_run(subprocess.run, calls, gh_result, args[1])
    )
    code = module.main(["x", *map(str, args)])
    return code, capsys.readouterr().out, calls


def test_gh_fallback_reads_merged_prs(tmp_path, monkeypatch, capsys):
    repo = repo_with_open_row(tmp_path)
    body = json.dumps([{"number": 7, "body": "Closes: ON-1"}])
    code, out, calls = run_in_process(monkeypatch, capsys, ["r", repo, "--merged-prs"], (0, body))
    assert code == 1
    assert "PR #7 closes ON-1" in out
    gh = [c for c in calls if c[0] == "gh"]
    assert gh == [
        ["gh", "pr", "list", "--state", "merged", "--limit", "1000", "--json", "number,body"]
    ]


def test_gh_failure_and_full_list_are_findings(tmp_path, monkeypatch, capsys):
    repo = repo_with_open_row(tmp_path)
    for result, says in (
        ((1, ""), "`gh pr list` failed with exit 1"),
        ((0, "not json"), "`gh pr list` is not JSON"),
        (FileNotFoundError("gh"), "no FILE given and `gh` could not run"),
        (subprocess.TimeoutExpired("gh", 120), "no FILE given and `gh` could not run"),
    ):
        code, out, _ = run_in_process(monkeypatch, capsys, ["r", repo, "--merged-prs"], result)
        assert code == 1
        assert findings(out) == [f"--merged-prs: {says}"]
    full = json.dumps([{"number": n, "body": ""} for n in range(1000)])
    code, out, _ = run_in_process(monkeypatch, capsys, ["r", repo, "--merged-prs"], (0, full))
    assert code == 1
    assert findings(out) == ["--merged-prs: `gh` returned 1000 PRs, so the list may be cut short"]


def test_without_the_option_gh_is_never_called(tmp_path, monkeypatch, capsys):
    repo = repo_with_open_row(tmp_path)
    code, out, calls = run_in_process(
        monkeypatch, capsys, ["r", repo], FileNotFoundError("must not run")
    )
    assert code == 0, out
    assert calls
    assert all(c[0] != "gh" for c in calls)


def test_file_given_means_gh_is_not_called(tmp_path, monkeypatch, capsys):
    repo = repo_with_open_row(tmp_path / "repo")
    f = prs_file(tmp_path)
    code, out, calls = run_in_process(
        monkeypatch, capsys, ["r", repo, "--merged-prs", f], FileNotFoundError("no")
    )
    assert code == 0, out
    assert all(c[0] != "gh" for c in calls)
