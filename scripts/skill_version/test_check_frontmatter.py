"""Tests for check_frontmatter.py. The commit checks run the script itself on this repo.

Run: python -m pytest scripts/skill_version
"""

import os
import runpy
import subprocess
import sys

import check_frontmatter
import pytest
from check_frontmatter import check, main

GOOD = "name: kit\ndescription: Does a thing. Use when asked.\nlicense: MIT\n"


@pytest.fixture(autouse=True)
def no_folder_is_waiting(monkeypatch):
    monkeypatch.setattr(check_frontmatter, "NOT_YET", ())


@pytest.fixture
def skills(tmp_path):
    def build(front=GOOD, name="kit", file="SKILL.md"):
        folder = tmp_path / "skills" / name
        folder.mkdir(parents=True)
        if front is not None:
            (folder / file).write_text(f"---\n{front}---\n\nBody \u2014 text.\n", encoding="utf-8")
        return tmp_path / "skills"

    return build


@pytest.mark.parametrize(
    "extra",
    [
        "",
        'metadata:\n  version: "0.1.0"\n  author: someone\n',
        "compatibility: Requires git\n",
        "allowed-tools: Read Bash(git:*)\n",
        'compatibility: "Git --- any version."\n',
    ],
)
def test_what_the_spec_allows_passes(skills, extra):
    assert check(skills(GOOD + extra)) == []


@pytest.mark.parametrize(
    ("front", "says"),
    [
        ("description: x\n", "Missing required field in frontmatter: name"),
        ("name: kit\n", "Missing required field in frontmatter: description"),
        (GOOD + "version: x\n", "Unexpected fields in frontmatter: version."),
        (GOOD.replace("kit", "a--b"), "cannot contain consecutive hyphens"),
        (GOOD.replace("kit", "other"), "must match skill name 'other'"),
        (f"name: kit\ndescription: {'x' * 1025}\n", "exceeds 1024 character limit"),
        (GOOD + f"compatibility: {'x' * 501}\n", "exceeds 500 character limit"),
    ],
)
def test_the_reference_library_finds_what_breaks_the_spec(skills, front, says):
    findings = check(skills(front))
    assert all(finding.startswith("kit: SKILL.md: ") for finding in findings)
    assert says in findings[0]


@pytest.mark.parametrize(
    ("extra", "says"),
    [
        ("metadata: text\n", "metadata must be a set of keys that is not empty, found 'text'"),
        ("metadata: {}\n", "metadata must be a set of keys that is not empty, found {}"),
        ("metadata:\n", "metadata must be a set of keys that is not empty, found None"),
        ('metadata:\n  author: ""\n', "metadata.author must not be empty"),
        ('metadata:\n  author: " "\n', "metadata.author must not be empty"),
        ("metadata:\n  version: 1.0\n", "metadata.version must be text, so put it in quotes: 1.0"),
        ("metadata:\n  1: x\n", "metadata.1 must be text, so put it in quotes: 'x'"),
        (
            "allowed-tools:\n  - Read\n",
            "allowed-tools must be text that is not empty, found ['Read']",
        ),
        ('compatibility: ""\n', "compatibility must be text that is not empty, found ''"),
        ('compatibility: " "\n', "compatibility must be text that is not empty, found ' '"),
    ],
)
def test_the_types_the_reference_library_lets_through_are_findings(skills, extra, says):
    assert check(skills(GOOD + extra)) == [f"kit: SKILL.md: {says}"]


@pytest.mark.parametrize(
    ("after", "says"),
    [
        ("Use --- when asked.\nversion: x\n", "Unexpected fields in frontmatter: version."),
        (f"Use --- it.\ncompatibility: {'x' * 501}\n", "exceeds 500 character limit"),
        (f"Use --- {'x' * 1024}\n", "exceeds 1024 character limit"),
    ],
)
def test_dashes_inside_a_value_hide_nothing_after_them(skills, after, says):
    (finding,) = check(skills(f"name: kit\ndescription: {after}"))
    assert says in finding


@pytest.mark.parametrize("name", [" kit ", "\uff4bit"])
def test_a_name_that_only_looks_like_the_folders_is_a_finding(skills, name):
    assert check(skills(GOOD.replace("kit", f'"{name}"'))) == [
        f"kit: SKILL.md: name must be exactly the folder's name, found {name!r}"
    ]


def test_a_field_whose_name_is_not_text_is_a_finding(skills):
    assert check(skills(GOOD + "1: x\n")) == ["kit: SKILL.md: a field's name must be text, found 1"]


def test_every_wrong_value_is_named(skills):
    findings = check(skills(GOOD + "allowed-tools: 3\nmetadata:\n  a: 1\n  b: 2\n"))
    assert [f.split(" must")[0] for f in findings] == [
        "kit: SKILL.md: allowed-tools",
        "kit: SKILL.md: metadata.a",
        "kit: SKILL.md: metadata.b",
    ]


def test_a_field_after_a_bad_metadata_is_still_checked(skills):
    findings = check(skills(GOOD + "metadata: text\nallowed-tools: 3\n"))
    assert [f.split(" must")[0] for f in findings] == [
        "kit: SKILL.md: metadata",
        "kit: SKILL.md: allowed-tools",
    ]


def test_an_unreadable_part_is_a_finding(skills):
    assert check(skills("name: [\n"))[0].startswith("kit: SKILL.md: the frontmatter is not valid")


@pytest.mark.parametrize("space", ["\u2028", "\u0085", "\x0c"])
def test_an_unusual_line_break_hides_nothing_after_it(skills, space):
    front = f"name: kit\ndescription: Use it.{space}---\nversion: x\n"
    assert check(skills(front))


def test_a_value_yaml_cannot_convert_is_a_finding_beside_the_others(skills):
    skills(GOOD.replace("MIT", "2026-13-45"))
    findings = check(skills("", name="other"))
    assert [f.split(": ")[0] for f in findings] == ["kit", "other"]


def test_a_name_in_another_case_is_a_finding(skills):
    assert "must be named SKILL.md" in check(skills(file="skill.md"))[0]


def test_a_folder_without_a_skill_is_a_finding(skills):
    assert check(skills(None)) == ["kit: SKILL.md is missing"]


def test_a_folder_on_the_list_may_lack_a_skill(skills, monkeypatch):
    monkeypatch.setattr(check_frontmatter, "NOT_YET", ("kit",))
    assert check(skills(None)) == []


def test_a_folder_on_the_list_that_has_a_skill_is_a_finding(skills, monkeypatch):
    monkeypatch.setattr(check_frontmatter, "NOT_YET", ("kit",))
    assert check(skills()) == [
        "kit: it has a SKILL.md now, so take it off NOT_YET in check_frontmatter.py"
    ]


def test_a_name_on_the_list_with_no_folder_is_a_finding(skills, monkeypatch):
    monkeypatch.setattr(check_frontmatter, "NOT_YET", ("gone",))
    assert check(skills()) == [
        "gone: it has no folder, so take it off NOT_YET in check_frontmatter.py"
    ]


def test_every_folder_is_checked_in_order(skills):
    skills(None, "b")
    root = skills(None, "a")
    (root / "notes.md").write_text("a file, not a skill\n", encoding="utf-8")
    assert check(root) == ["a: SKILL.md is missing", "b: SKILL.md is missing"]


def test_no_folders_is_a_finding(tmp_path):
    assert check(tmp_path) == [f"{tmp_path.name}: no skill folders found"]
    assert check(tmp_path / "gone") == ["gone: no skill folders found"]


def test_main_prints_the_findings_and_exits_1(skills, monkeypatch, capsys):
    skills(None, "b")
    monkeypatch.setattr(sys, "argv", ["check_frontmatter.py", str(skills(None, "a"))])
    assert main() == 1
    assert capsys.readouterr().out == "a: SKILL.md is missing\nb: SKILL.md is missing\n"


def test_main_exits_0_and_names_the_folders_without_a_skill(skills, monkeypatch, capsys):
    for name in ("one", "two"):
        skills(None, name)
    monkeypatch.setattr(sys, "argv", ["check_frontmatter.py", str(skills())])
    monkeypatch.setattr(check_frontmatter, "NOT_YET", ("one", "two"))
    assert main() == 0
    assert capsys.readouterr().out == "all clean; no skill yet in: one, two\n"


def test_the_script_says_only_all_clean_when_every_folder_has_a_skill(skills, monkeypatch, capsys):
    monkeypatch.setattr(sys, "argv", ["check_frontmatter.py", str(skills())])
    with pytest.raises(SystemExit) as stop:
        runpy.run_path(check_frontmatter.__file__, run_name="__main__")
    assert stop.value.code == 0
    assert capsys.readouterr().out == "all clean\n"


def test_help_says_what_it_does(monkeypatch, capsys):
    monkeypatch.setattr(sys, "argv", ["check_frontmatter.py", "--help"])
    with pytest.raises(SystemExit):
        main()
    out = " ".join(capsys.readouterr().out.split())
    assert " Check every SKILL.md's frontmatter. " in out
    assert " the folder that holds the skill folders " in out


@pytest.mark.parametrize(
    ("front", "says"),
    [
        ("name: kit\ndescription: Turns notes \u2192 a page: use when asked.\n", "\u2192"),
        ('name: "\\ud800"\ndescription: x\n', "\\ud800"),
    ],
)
def test_a_finding_the_console_cannot_encode_still_prints(skills, front, says):
    skills("name: other\ndescription: x\n", "alpha")
    run = subprocess.run(
        [sys.executable, check_frontmatter.__file__, str(skills(front))],
        capture_output=True,
        env={**os.environ, "PYTHONIOENCODING": "cp1252"},
    )
    lines = run.stdout.decode("utf-8")
    assert (run.returncode, run.stderr) == (1, b"")
    assert "alpha: " in lines
    assert says in lines.split("\nkit: ", 1)[1]
