"""Tests for check_skill.py. The push checks run the script itself on this repo.

Run: python -m pytest scripts/skill_version
"""

import runpy
import sys

import pytest
from check_skill import check, main

README = """# demo

Status: v0.1.0, works on one file at a time.

## Before and after

```text
in
```

```text
out
```

## How it works

```text
more
```
"""
SAYS = ": v0.1.0, works on one file at a time."
NO_SECTION = "demo/README.md: no '## Before and after' section"
NO_STATUS = "demo/README.md: no 'Status:' line before the first '## ' heading"
WRONG_ORDER = "demo/README.md: '## Before and after' must come before '## How it works'"
TOO_FEW = (
    "demo/README.md: '## Before and after' needs two fenced code blocks, "
    "the input and the output, found"
)
ONLY_MIT = "demo/SKILL.md: license must be one of ['MIT'], found"
NO_TESTS = "demo: holds a .py file, but pytest collects no test from the folder"
PASSES = "def test_it():\n    pass\n"
FAILS = "def test_it():\n    assert False, 'a broken skill'\n"


def skill(version="0.1.0", license_line="license: MIT\n"):
    metadata = f'metadata:\n  version: "{version}"\n' if version else ""
    return f"---\nname: demo\n{license_line}{metadata}---\n\nBody.\n"


@pytest.fixture
def repo(tmp_path):
    """Write a repo that holds one complete skill, changed by `{path: text or None}`."""

    def build(changes=()):
        files = {
            "LICENSE": "MIT License\n\nCopyright\n",
            "skills/demo/SKILL.md": skill(),
            "skills/demo/README.md": README,
        } | dict(changes)
        for name, text in files.items():
            if text is not None:
                path = tmp_path / name
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(text, encoding="utf-8")
        return tmp_path / "skills"

    return build


def test_a_complete_skill_passes(repo):
    assert check(repo()) == ([], [])


def test_a_folder_with_no_version_has_not_opted_in(repo):
    skills = repo(
        {
            "skills/demo/SKILL.md": skill(version=None),
            "skills/demo/README.md": None,
            "skills/empty/notes.txt": "",
            "skills/zeta/SKILL.md": skill(),
        }
    )
    assert check(skills) == (["zeta/README.md: README.md is missing"], ["demo", "empty"])


@pytest.mark.parametrize(
    ("readme", "found"),
    [
        (None, ["demo/README.md: README.md is missing"]),
        ("", [NO_STATUS, NO_SECTION]),
        (README.replace("Status", "State"), [NO_STATUS]),
        (README.replace(SAYS, ":"), [NO_STATUS]),
        (
            README.replace(SAYS, ":\n\n```\nv0.1.0\n```\n\nInstall it."),
            [NO_STATUS],
        ),
        (README.replace(SAYS, ":\n\n---\n\nInstall it."), [NO_STATUS]),
        (README.replace(SAYS, ":\n\n### Install"), [NO_STATUS]),
        (README.replace(SAYS, ":\n\n`demo` works."), []),
        (README.replace(SAYS, ":\n\n<!-- later -->"), [NO_STATUS]),
        (README.replace(SAYS, ": #12 tracks the beta."), []),
        (README.replace(SAYS, ": <!-- later --> works. <!-- now -->"), []),
        (
            README.replace("Status", "<!--\nStatus").replace("## Before", "-->\n## Before"),
            [NO_STATUS],
        ),
        (README.replace("Status", "The `<!--` mark opens a comment.\n\nStatus"), []),
        (README.replace("## Before", "   <!-- draft\n\n## Before"), [NO_SECTION]),
        (README.replace(SAYS, f"{SAYS} No `<!--` here.") + "<!-- later -->\n", []),
        (README.replace(SAYS, f"{SAYS} No ``a\n` <!--`` here.") + "<!-- later -->\n", []),
        (
            README.replace("Status", "A ` mark.\n\n<!-- Status").replace("file", "` -->"),
            [NO_STATUS],
        ),
        (README.replace("Status", "```\n```\n<!-- Status").replace("file", "-->"), [NO_STATUS]),
        (
            README.replace("Status", "```\n```\n<!-- Status").replace(
                "file at a time.", "-->\n```\n```"
            ),
            [NO_STATUS],
        ),
        (README.replace("## How", "<!--\n## How") + "-->\n", []),
        (README.replace("Status", "## Use\n\nStatus"), [NO_STATUS]),
        (README.replace("Status: v0.1.0", "```\nStatus: v0.1.0\n```\n"), [NO_STATUS]),
        (README.replace("Before and after", "Example"), [NO_SECTION]),
        (README.replace("## Before and after", "##  BEFORE AND AFTER "), []),
        (README.replace("```text\nout\n```\n", ""), [f"{TOO_FEW} 1"]),
        (README.replace("```text\nout\n```\n", "    out\n"), [f"{TOO_FEW} 1"]),
        (README.replace("```text\nout\n```\n", "### fence\n\n\\# fence\n"), [f"{TOO_FEW} 1"]),
        (README.replace(SAYS, ":\n\n\\# 12 tracks the beta."), []),
        (README.replace(SAYS, ":\n\n\0 works."), []),
        (README.replace("```text\nin\n```\n\n```text\nout\n```\n", ""), [f"{TOO_FEW} 0"]),
        (README.replace("```text\nout", "### After\n\n```text\nout"), []),
        (README.replace("## Before", "## How it works\n\n## Before"), [WRONG_ORDER]),
        (README.replace("## How it works", "## Limits"), []),
        (README.replace("## Before", "See a <!-- b\n\n## Before") + "\nx -->\n", []),
        (README.replace("and after", "and after ##"), []),
        (README.replace("## Before and after", "Before and after\n---"), []),
        (README.replace("## Before and after", "## <b>Before</b> and `after`"), []),
        (README.replace("## Before and after", "> ## Before and after"), [NO_SECTION]),
        (README.replace("Status", "<b>Status</b>"), []),
        (README.replace("Status", "Demo.\nStatus"), []),
        (README.replace("Status", "Demo.  \nStatus"), []),
        (README.replace("Status", "### Status").replace(SAYS, "\n\nWorks."), []),
        (README.replace(SAYS, ":\n\n    code\n\nInstall it."), [NO_STATUS]),
    ],
)
def test_the_readme(repo, readme, found):
    assert check(repo({"skills/demo/README.md": readme})) == (found, [])


@pytest.mark.parametrize(
    ("changes", "found"),
    [
        ({"skills/demo/SKILL.md": skill(license_line="")}, f"{ONLY_MIT} None"),
        ({"skills/demo/SKILL.md": skill(license_line="license: GPL\n")}, f"{ONLY_MIT} 'GPL'"),
        ({"skills/demo/SKILL.md": skill(license_line="license: [MIT]\n")}, f"{ONLY_MIT} ['MIT']"),
        ({"LICENSE": None}, "demo/SKILL.md: LICENSE is missing"),
        (
            {"LICENSE": "Apache License\nMIT License\n"},
            "demo/SKILL.md: license is MIT, but the repo's LICENSE file is not the MIT License",
        ),
        (
            {"skills/demo/SKILL.md": "---\nname: demo\n"},
            "demo/SKILL.md: the frontmatter never closes",
        ),
    ],
)
def test_the_license_and_the_frontmatter(repo, changes, found):
    assert check(repo(changes)) == ([found], [])


def test_one_failure_does_not_hide_another(repo):
    skills = repo(
        {
            "LICENSE": None,
            "skills/a/SKILL.md": skill(),
            "skills/b/SKILL.md": "",
            "skills/demo/README.md": None,
        }
    )
    assert check(skills)[0] == [
        "a/SKILL.md: LICENSE is missing",
        "a/README.md: README.md is missing",
        "b/SKILL.md: no frontmatter: the first line must be ---",
        "demo/SKILL.md: LICENSE is missing",
        "demo/README.md: README.md is missing",
    ]


def test_code_with_a_passing_test_passes(repo):
    files = {"skills/demo/scripts/tool.py": "", "skills/demo/tests/test_tool.py": PASSES}
    assert check(repo(files)) == ([], [])


def test_code_with_no_test_of_its_own_fails(repo):
    """Neither another folder's tests nor a folder whose name starts the same count."""
    files = {"skills/demo/scripts/tool.py": "", "skills/demo-two/test_two.py": PASSES}
    assert check(repo(files)) == ([NO_TESTS], ["demo-two"])


def test_a_failing_suite_fails(repo):
    """Wherever the failing test is, since one run covers every skill."""
    files = {"skills/demo/test_demo.py": PASSES, "skills/other/test_other.py": FAILS}
    (found,), waiting = check(repo(files))
    assert found.startswith("skills: pytest exited 1:\n")
    assert "a broken skill" in found
    assert waiting == ["other"]


def test_a_test_file_that_cannot_be_imported_fails(repo):
    found, _ = check(repo({"skills/demo/test_demo.py": "import no_such_module\n"}))
    assert found[0] == NO_TESTS
    assert found[1].startswith("skills: pytest exited 2:\n")


def test_output_that_is_not_utf_8_does_not_stop_the_check(repo):
    code = "import atexit\nimport os\n\natexit.register(os.write, 1, b'\\xff')\n\n\n"
    assert check(repo({"skills/demo/test_demo.py": code + PASSES})) == ([], [])


def test_no_suite_runs_for_a_folder_that_has_not_opted_in(repo):
    files = {"skills/demo/SKILL.md": skill(version=None), "skills/demo/test_demo.py": FAILS}
    assert check(repo(files)) == ([], ["demo"])


@pytest.mark.parametrize("name", ["missing", "empty"])
def test_no_folders_is_a_failure(tmp_path, name):
    (tmp_path / "empty").mkdir()
    assert check(tmp_path / name) == ([f"{name}: no skill folders found"], [])


def test_main_prints_failures_then_the_folders_that_wait(repo, capsys):
    skills = repo({"LICENSE": None, "skills/a/x.txt": "", "skills/b/x.txt": ""})
    assert main([str(skills)]) == 1
    assert capsys.readouterr().out == (
        "demo/SKILL.md: LICENSE is missing\nnot opted in, no metadata.version in SKILL.md: a, b\n"
    )


def test_main_is_silent_when_every_folder_passes(repo, capsys):
    assert main([str(repo())]) == 0
    assert capsys.readouterr().out == ""


def test_a_relative_folder_works(repo, monkeypatch):
    repo({"skills/demo/test_demo.py": PASSES})
    monkeypatch.chdir(repo().parent)
    assert main(["skills"]) == 0


def test_the_script_exits_with_the_result(repo, monkeypatch):
    monkeypatch.setattr(sys, "argv", ["check_skill.py", str(repo({"LICENSE": None}))])
    with pytest.raises(SystemExit) as stopped:
        runpy.run_path(sys.modules["check_skill"].__file__, run_name="__main__")
    assert stopped.value.code == 1
