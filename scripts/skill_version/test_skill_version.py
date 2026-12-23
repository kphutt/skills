"""Tests for skill_version.py, and the check of this repo's own skills.

Run: python -m pytest scripts/skill_version
"""

from pathlib import Path

import pytest
from skill_version import check

REPO = Path(__file__).resolve().parents[2]


def skill(version=None):
    metadata = f'metadata:\n  version: "{version}"\n' if version else ""
    return f"---\nname: demo\n{metadata}---\n\nBody.\n"


@pytest.fixture
def findings(tmp_path):
    """Write one skill folder from `{file name: text}` and check it."""

    def run(files):
        folder = tmp_path / "skills" / "demo"
        folder.mkdir(parents=True)
        for name, text in files.items():
            (folder / name).write_bytes(text if isinstance(text, bytes) else text.encode())
        return check(tmp_path / "skills")

    return run


def mismatch(place, stated, source):
    return [f"demo/{place}: states {stated}, but metadata.version in SKILL.md states {source}"]


def test_this_repos_skills_each_state_one_version():
    assert check(REPO / "skills") == []


def test_a_folder_where_every_place_matches_passes(findings):
    files = {
        "SKILL.md": skill("0.1.0"),
        "CHANGELOG.md": "# Changelog\n\n## [0.1.0] - 2026-12-12\n\n## [0.0.9]\n",
        "README.md": "# demo\n\nStatus: v0.1.0, pre-1.0.\n",
    }
    assert findings(files) == []


@pytest.mark.parametrize(
    "files",
    [
        {},
        {"SKILL.md": skill()},
        {"SKILL.md": skill("0.1.0")},
        {"SKILL.md": "---\nname: demo\nmetadata:\n  author: someone\n---\n"},
        {"SKILL.md": skill(), "README.md": "Status: pre-1.0.\n\nNeeds tool v2.0.0.\n"},
        {"SKILL.md": skill("0.1.0"), "CHANGELOG.md": "# Changelog\n\n## Unreleased\n\n- A fix.\n"},
    ],
)
def test_a_place_that_states_no_version_passes(findings, files):
    assert findings(files) == []


@pytest.mark.parametrize(
    "heading",
    ["## 0.2.0", "## [0.2.0]", "## 0.2.0 (2026-12-12)", "## [0.2.0] - 2026-12-12", "  ##  0.2.0  "],
)
@pytest.mark.parametrize("above", ["", "## Unreleased\n\n", "## [Unreleased] - soon\n\n"])
def test_the_newest_changelog_heading_must_match(findings, heading, above):
    text = f"# Changelog\n\n{above}{heading}\n\n- A change.\n\n## 0.1.0\n"
    assert findings({"SKILL.md": skill("0.1.0"), "CHANGELOG.md": text}) == mismatch(
        "CHANGELOG.md", "0.2.0", "0.1.0"
    )


@pytest.mark.parametrize("version", ["1.0.0-rc.1", "1.0.0+build.5", "1.0.0-alpha-2.x7+a-b.0"])
def test_pre_release_and_build_parts_are_read(findings, version):
    files = {
        "SKILL.md": skill(version),
        "CHANGELOG.md": f"## {version}\n",
        "README.md": f"Status: v{version}.\n",
    }
    assert findings(files) == []


@pytest.mark.parametrize(
    "line",
    [
        "Status: v0.2.0.",
        "**Status:** v0.2.0 works",
        "**Status**: (v0.2.0)",
        "> status: V0.2.0, early",
        "- Status: v0.2.0",
        "**Status** - v0.2.0, pre-1.0",
        "Status -v0.2.0",
        "Status- v0.2.0",
        "**Status**-v0.2.0",
        "Status \u2013 v0.2.0",
        "Status\u2013v0.2.0",
        "Status \u2014 v0.2.0",
        "Status\u2014v0.2.0",
        "| Status | v0.2.0 |",
        "## Status\n\nv0.2.0",
        "Status:\nv0.2.0",
        "**Status:**\nv0.2.0",
    ],
)
def test_a_readme_status_line_must_match(findings, line):
    text = f"# demo\n\n{line}\n\nNeeds tool v9.9.9.\n"
    assert findings({"SKILL.md": skill("0.1.0"), "README.md": text}) == mismatch(
        "README.md", "0.2.0", "0.1.0"
    )


def test_only_the_status_lines_own_text_is_read(findings):
    text = "Needs tool v9.0.0.\nStatus: early\nNeeds tool v9.1.0.\nStatus: v0.1.0\n"
    assert findings({"SKILL.md": skill("0.1.0"), "README.md": text}) == []


def test_a_sentence_that_opens_with_the_word_is_not_a_status_line(findings):
    text = "Status codes follow v2.0.0.\nStatus-code v2.0.0 is old.\n"
    assert findings({"SKILL.md": skill("0.1.0"), "README.md": text}) == []


def test_every_version_in_the_status_line_is_checked(findings):
    files = {"SKILL.md": skill("0.1.0"), "README.md": "Status: v0.1.0, not v0.1 or v0.2.0.\n"}
    assert findings(files) == [
        *mismatch("README.md", "0.1", "0.1.0"),
        *mismatch("README.md", "0.2.0", "0.1.0"),
    ]


@pytest.mark.parametrize("files", [{}, {"SKILL.md": skill()}])
def test_a_version_with_no_source_fails(findings, files):
    files = files | {"CHANGELOG.md": "## 0.1.0\n", "README.md": "Status: v0.1.0\n"}
    assert findings(files) == [
        *mismatch("CHANGELOG.md", "0.1.0", "no version"),
        *mismatch("README.md", "0.1.0", "no version"),
    ]


def test_fenced_examples_are_not_read(findings):
    files = {
        "SKILL.md": skill("0.1.0"),
        "CHANGELOG.md": "```\n## 9.0.0\n~~~\n```\n## 0.1.0\n",
        "README.md": "~~~~text\nStatus: v9.0.0\n~~~\n~~~~ not a close\n  ~~~~~\nStatus: v0.1.0\n",
    }
    assert findings(files) == []


CLOSES = "a fenced code block never closes"
HAS_NO_VERSION = "the newest release heading has no version"
IN_A_HEADING = "a version must be in a '## ' heading"
NO_FRONTMATTER = "no frontmatter: the first line must be ---"
NOT_KEYS = "metadata is not a set of keys"
NOT_SEMVER = "metadata.version must be a string like '0.1.0', found"


@pytest.mark.parametrize(
    ("name", "text", "said"),
    [
        ("SKILL.md", "", NO_FRONTMATTER),
        ("SKILL.md", "# demo\n---\nname: demo\n---\n", NO_FRONTMATTER),
        ("SKILL.md", "---\nname: demo\n", "the frontmatter never closes"),
        ("SKILL.md", "---\nname: [demo\n---\n", "the frontmatter is not valid YAML: while"),
        ("SKILL.md", "---\nlicense: 2026-13-45\n---\n", "the frontmatter is not valid YAML: month"),
        ("SKILL.md", "---\nlicense: !!bool x\n---\n", "the frontmatter is not valid YAML: 'x'"),
        ("SKILL.md", "---\na: b\u2028---\nversion: x\n---\n", "the frontmatter is not valid YAML:"),
        ("CHANGELOG.md", "Text\u2028## 0.1.0\n\n## Added\n", f"{HAS_NO_VERSION}: ## Added"),
        (
            "SKILL.md",
            '---\nmetadata:\n  version: "0.1.0"\n  version: "0.2.0"\n---\n',
            "the frontmatter repeats the key version",
        ),
        (
            "SKILL.md",
            "---\nmetadata:\n  a: b\nmetadata:\n  c: d\n---\n",
            "the frontmatter repeats the key metadata",
        ),
        ("SKILL.md", "---\ndemo\n---\n", "the frontmatter is not a set of keys"),
        (
            "SKILL.md",
            "---\nversion: 0.1.0\n---\n",
            "version must sit under metadata, not at the top level",
        ),
        ("SKILL.md", "---\nmetadata: 0.1.0\n---\n", NOT_KEYS),
        ("SKILL.md", "---\nmetadata:\n---\n", NOT_KEYS),
        ("SKILL.md", "---\nmetadata:\n  version:\n---\n", f"{NOT_SEMVER} None"),
        ("SKILL.md", "---\nmetadata:\n  version: 0.1\n---\n", f"{NOT_SEMVER} 0.1"),
        ("SKILL.md", skill("v0.1.0"), f"{NOT_SEMVER} 'v0.1.0'"),
        ("SKILL.md", skill("0.01.0"), f"{NOT_SEMVER} '0.01.0'"),
        ("SKILL.md", b"\xff", "can't read the file: 'utf-8'"),
        ("skill.md", skill("0.1.0"), "the file must be named SKILL.md, found ['skill.md']"),
        ("Changelog.md", "", "the file must be named CHANGELOG.md, found ['Changelog.md']"),
        ("CHANGELOG.md", "## v0.1.0\n", f"{HAS_NO_VERSION}: ## v0.1.0"),
        ("CHANGELOG.md", "## Added\n\n## 0.1.0\n", f"{HAS_NO_VERSION}: ## Added"),
        ("CHANGELOG.md", "## 0.1.0beta\n", f"{HAS_NO_VERSION}: ## 0.1.0beta"),
        ("CHANGELOG.md", "# 0.1.0\n", f"{IN_A_HEADING}: # 0.1.0"),
        ("CHANGELOG.md", "[v0.1.0]\n--------\n", f"{IN_A_HEADING}: [v0.1.0]"),
        ("CHANGELOG.md", "```\n## 0.1.0\n", CLOSES),
        ("README.md", "~~~\nStatus: v0.1.0\n", CLOSES),
    ],
)
def test_a_part_that_cannot_be_read_is_a_finding(findings, name, text, said):
    canonical = {"skill.md": "SKILL.md", "Changelog.md": "CHANGELOG.md"}.get(name, name)
    (found,) = findings({name: text})
    assert found.startswith(f"demo/{canonical}: {said}")


def test_every_folder_is_checked(tmp_path):
    for name in ("b", "a"):
        (tmp_path / name).mkdir()
        (tmp_path / name / "CHANGELOG.md").write_text("## 0.1.0\n", encoding="utf-8")
    (tmp_path / "notes.txt").write_text("a file, not a skill", encoding="utf-8")
    assert [line.split(":")[0] for line in check(tmp_path)] == ["a/CHANGELOG.md", "b/CHANGELOG.md"]


@pytest.mark.parametrize("name", ["missing", "."])
def test_no_skill_folders_is_a_finding(tmp_path, name):
    (tmp_path / "file.txt").write_text("", encoding="utf-8")
    skills = tmp_path / name
    assert check(skills) == [f"{skills.name}: no skill folders found"]
