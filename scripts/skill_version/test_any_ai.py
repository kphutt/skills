"""The parts of AGENTS.md's "Any AI" rule that a script can check.

Run from the repo's root:

    python -m pytest -q scripts/skill_version/test_any_ai.py
"""

import re
from pathlib import Path

import pytest

ROOT = Path(__file__).parents[2]

# Skills whose files still need one AI tool. A skill leaves this list in the change that fixes it.
NOT_YET = {"precedent"}
# Skills whose SKILL.md must be enough on its own, so that pasting it into a chat works.
ONE_FILE = ["catalyst"]

PRODUCT = re.compile(
    r"\b(claude|codex|gemini|cursor|copilot|windsurf|opencode|chatgpt|openai|anthropic|exa)\b"
    r"|\b(opus|sonnet|haiku|fable|gpt)\b"
    r"|\(that is /"
    r"|\b(WebSearch|WebFetch|subagent_type|mcp__\w+|allowed-tools)\b|\$ARGUMENTS|\bAgent\(",
    re.IGNORECASE,
)
# Names of real files and folders that a skill may have to look for in someone's project.
FILE_NAMES = re.compile(r"`(CLAUDE(\.local)?\.md|\.claude)`")
# "Opus" with no version, or with its maker's name in front. An exact id is lower case.
MODEL = re.compile(
    r"\b(?:Opus|Sonnet|Haiku|Fable|GPT|Gemini)\b(?![ -]\d)|\bClaude (?:Opus|Sonnet|Haiku|Fable)\b"
)

# A link to another file, the name of a Markdown file, or a folder next to SKILL.md.
OTHER_FILE = re.compile(
    r"\]\((?!#)|[\w./-]+\.md\b|\b(?:agents|references|assets|scripts|docs|design)/"
)


def products(text: str) -> list[str]:
    return [m.group() for m in PRODUCT.finditer(FILE_NAMES.sub("", text))]


def other_files(text: str) -> list[str]:
    """Each place that sends the reader to a second file. A web address is not one."""
    return OTHER_FILE.findall(re.sub(r"https?://[^\s)>]+", "#", text))


def opening(readme: str) -> str:
    """What a reader sees before the first section, the "Needs" line included."""
    return re.split(r"^## ", readme, maxsplit=1, flags=re.MULTILINE)[0]


def skill_folders() -> list[Path]:
    found = sorted(p.parent for p in (ROOT / "skills").glob("*/SKILL.md"))
    assert len(found) >= 12
    return found


def pages() -> list[Path]:
    # traps/README.md is left out: its plan was locked before the runs and stays as it was.
    results = sorted(ROOT.glob("evals/*/README.md"))
    assert results
    return [
        ROOT / "README.md",
        ROOT / "evals" / "README.md",
        *results,
        *(s / "README.md" for s in skill_folders()),
    ]


def instructions(folder: Path) -> str:
    """SKILL.md and the pages it sends the AI to, less web addresses of sources.

    That is every page in references/ and assets/, and each one next to SKILL.md. The README is
    read by itself, and a skill's backlog files are not instructions.
    """
    skip = re.compile(r"README\.md|.+-(backlog|archive|notes)\.md")
    files = [p for p in sorted(folder.glob("*.md")) if not skip.fullmatch(p.name)]
    for name in ("references", "assets"):
        files += sorted((folder / name).rglob("*.md"))
    text = "\n".join(p.read_text(encoding="utf-8") for p in files)
    return re.sub(r"https?://[^\s)>]+", "", text)


def ties(folder: Path) -> list[str]:
    skill = instructions(folder)
    readme = (folder / "README.md").read_text(encoding="utf-8")
    # work-audit's SKILL.md keeps every step in the README, so all of it is instructions.
    read = readme if folder.name == "work-audit" else opening(readme)
    return products(skill) + products(read) + MODEL.findall(readme)


@pytest.mark.parametrize("folder", skill_folders(), ids=lambda p: p.name)
def test_a_skill_names_no_ai_product(folder):
    if folder.name in NOT_YET:
        assert ties(folder), f"{folder.name} is clean now: take it off NOT_YET"
    else:
        assert ties(folder) == []


@pytest.mark.parametrize("name", ONE_FILE)
def test_the_skill_file_is_enough_on_its_own(name):
    folder = ROOT / "skills" / name
    text = (folder / "SKILL.md").read_text(encoding="utf-8")
    assert "## The task" in text
    assert other_files(text) == []
    assert not (folder / "agents").exists()


@pytest.mark.parametrize(
    "line",
    [
        "It is in agents/catalyst.",
        "It is in `design/concept`.",
        "First read `METHOD.md` in this folder.",
        "Follow the rules in README.md.",
        "Read [the rules](rules.txt).",
    ],
)
def test_a_second_file_is_found(line):
    assert other_files(line)


@pytest.mark.parametrize(
    "line", ["[a page](https://example.com/docs/x.md) and more", "[below](#the-task)"]
)
def test_a_link_to_the_web_or_the_same_page_is_fine(line):
    assert other_files(line) == []


@pytest.mark.parametrize("page", pages(), ids=lambda p: p.relative_to(ROOT).as_posix())
def test_a_model_is_named_with_its_version(page):
    if page.parent.name not in NOT_YET or page.parent.parent.name == "evals":
        assert MODEL.findall(page.read_text(encoding="utf-8")) == []


@pytest.mark.parametrize(
    "line",
    ["Use Claude Code.", "Search with Exa.", "model: opus", "allowed-tools: Read", "WebFetch it."]
    + [
        "Call mcp__exa__search.",
        "Not that (that is /comments).",
        "Take `$ARGUMENTS`.",
        'Agent(subagent_type="x")',
        "Ask ChatGPT.",
    ],
)
def test_a_product_is_found(line):
    assert products(line)


@pytest.mark.parametrize(
    "line", ["Read `CLAUDE.md`.", "Look in `.claude`.", "Give an example of a tool."]
)
def test_a_file_name_and_plain_words_are_fine(line):
    assert products(line) == []


@pytest.mark.parametrize("line", ["run with Sonnet", "GPT said", "Claude Opus 5.6", "Gemini."])
def test_a_model_with_no_version_is_found(line):
    assert MODEL.findall(line)


@pytest.mark.parametrize("line", ["Opus 5.6", "GPT-6.3 Astra", "`claude-opus-5-6`", "Gemini 4"])
def test_a_model_with_its_version_is_fine(line):
    assert MODEL.findall(line) == []


@pytest.mark.parametrize("page", ["references/steps.md", "assets/a-backlog.md", "HOW-TO.md"])
def test_a_page_of_instructions_is_read_but_not_its_links(tmp_path, page):
    (tmp_path / "SKILL.md").write_text("Read the other page.\n", encoding="utf-8")
    (tmp_path / "README.md").write_text("# a\n", encoding="utf-8")
    steps = tmp_path / page
    steps.parent.mkdir(exist_ok=True)
    steps.write_text("See [a page](https://claude.com/x) and more.\n", encoding="utf-8")
    assert ties(tmp_path) == []
    steps.write_text("See [a page](https://claude.com/x), then use Codex.\n", encoding="utf-8")
    assert ties(tmp_path) == ["Codex"]


def test_the_backlog_files_are_not_read(tmp_path):
    for name in ("SKILL.md", "README.md"):
        (tmp_path / name).write_text("# a\n", encoding="utf-8")
    (tmp_path / "a-notes.md").write_text("Tried with Codex.\n", encoding="utf-8")
    assert ties(tmp_path) == []


@pytest.mark.parametrize(("name", "found"), [("work-audit", ["Claude"]), ("other", [])])
def test_a_readme_that_holds_the_steps_is_read_in_full(tmp_path, name, found):
    folder = tmp_path / name
    folder.mkdir()
    (folder / "SKILL.md").write_text("Read README.md.", encoding="utf-8")
    (folder / "README.md").write_text("# a\n\n## Steps\n\nUse Claude.\n", encoding="utf-8")
    assert ties(folder) == found


def test_only_the_opening_is_read():
    assert opening("# a\n\nNeeds: x\n\n## Use\n\nClaude") == "# a\n\nNeeds: x\n\n"
