"""Check every skill folder that has opted in against the checklist a skill must pass.

Run from the repo's root:

    python scripts/skill_version/check_skill.py skills

A folder opts in by setting `metadata.version` in its `SKILL.md`. Each one must have:

- a `Status:` line in its README before the first `## ` heading,
- a `## Before and after` section in its README, with a real input and the skill's output in
  two fenced code blocks, before any `## How it works` section,
- a `license` in its `SKILL.md` that the repo's `LICENSE` file covers,
- when it holds a `.py` file, at least one test that `pytest skills` collects from it, in a
  run where every test passes.

It prints one line per failure, with pytest's own output after it when the tests fail, then
the folders that have not opted in, by name. It exits 0 when nothing failed, else 1. A part
that is missing or can't be read is a failure, never a skip.
The rules: docs/designs/skill-checklist.md.
"""

from __future__ import annotations

import argparse
import re
import subprocess
import sys
from itertools import pairwise
from pathlib import Path

from markdown_it import MarkdownIt
from markdown_it.token import Token
from skill_version import (
    STATUS,
    Unreadable,
    frontmatter,
    read,
    skill_versions,
)

# Each license a skill may name, and the words the repo's LICENSE file then opens with.
LICENSES = {"MIT": "MIT License"}

# The parts of a line that a reader sees as text.
SEEN = ("text", "code_inline", "softbreak", "hardbreak")

# What stands for a block that holds no text for a reader, read as a heading is.
MARKS = {"fence": "# fence", "code_block": "# code", "hr": "# rule"}

# A bare `Status:` takes the next line as its text. A code block, a rule or a heading is none.
WORDS = re.compile(r"(?!#+\s)\W*\w")


def needed(folder: Path, name: str) -> str:
    text = read(folder, name)
    if text is None:
        raise Unreadable(f"{name} is missing")
    return text


def failures(check, *args) -> list[str]:
    """What the check finds, or the one part that it can't read."""
    try:
        return check(*args)
    except Unreadable as e:
        return [str(e)]


def words(inline: Token) -> str:
    """The text a reader sees, without the markup or any HTML."""
    breaks = ("softbreak", "hardbreak")
    return "".join(
        "\n" if t.type in breaks else t.content for t in inline.children if t.type in SEEN
    )


def check_readme(folder: Path) -> list[str]:
    findings = []
    titles: list[str] = []
    # What stands before the first `## ` heading, then what stands under each one. Text always
    # follows the token that opens its block.
    parts: list[list[str]] = [[]]
    for before, token in pairwise(MarkdownIt().parse(needed(folder, "README.md"))):
        if token.type in MARKS:
            parts[-1].append(MARKS[token.type])
        elif token.type == "inline" and before.tag == "h2" and before.level == 0:
            titles.append(words(token).strip().lower())
            parts.append([])
        elif token.type == "inline":
            parts[-1].append("# " * (before.type == "heading_open") + words(token))
    intro, *bodies = parts
    if not any(WORDS.match(said) for said in STATUS.findall("\n".join(intro))):
        findings.append("no 'Status:' line before the first '## ' heading")
    if "before and after" not in titles:
        return [*findings, "no '## Before and after' section"]
    at = titles.index("before and after")
    if "how it works" in titles[:at]:
        findings.append("'## Before and after' must come before '## How it works'")
    blocks = bodies[at].count(MARKS["fence"])
    if blocks < 2:
        findings.append(
            "'## Before and after' needs two fenced code blocks, the input and the output, "
            f"found {blocks}"
        )
    return findings


def check_license(text: str, repo: Path) -> list[str]:
    name = frontmatter(text).get("license")
    if name not in list(LICENSES):
        return [f"license must be one of {sorted(LICENSES)}, found {name!r}"]
    if not needed(repo, "LICENSE").startswith(LICENSES[name]):
        return [f"license is {name}, but the repo's LICENSE file is not the {LICENSES[name]}"]
    return []


def check_tests(skills: Path, folders: list[Path]) -> list[str]:
    """One pytest run over the skills folder must pass and collect a test from each folder."""
    if not folders:
        return []
    command = [sys.executable, "-m", "pytest", "-v", "--rootdir=.", skills.name]
    run = subprocess.run(
        command, cwd=skills.parent, capture_output=True, encoding="utf-8", errors="replace"
    )
    lines = run.stdout.splitlines()
    findings = [
        f"{folder.name}: holds a .py file, but pytest collects no test from the folder"
        for folder in folders
        if not any(li.startswith(f"{skills.name}/{folder.name}/") and "::" in li for li in lines)
    ]
    if run.returncode:
        findings.append(f"{skills.name}: pytest exited {run.returncode}:\n{run.stdout}{run.stderr}")
    return findings


def check(skills: Path) -> tuple[list[str], list[str]]:
    """The failures, one line each, and the names of the folders that have not opted in."""
    findings: list[str] = []
    waiting: list[str] = []
    with_code: list[Path] = []
    folders = sorted(p for p in skills.iterdir() if p.is_dir()) if skills.is_dir() else []
    if not folders:
        return [f"{skills.name}: no skill folders found"], []
    for folder in folders:
        try:
            skill = read(folder, "SKILL.md")
            opted_in = skill is not None and skill_versions(skill)
        except Unreadable as e:
            findings.append(f"{folder.name}/SKILL.md: {e}")
            continue
        if not opted_in:
            waiting.append(folder.name)
            continue
        license_failures = failures(check_license, skill, skills.parent)
        findings += [f"{folder.name}/SKILL.md: {f}" for f in license_failures]
        findings += [f"{folder.name}/README.md: {f}" for f in failures(check_readme, folder)]
        if any(folder.rglob("*.py")):
            with_code.append(folder)
    return findings + check_tests(skills, with_code), waiting


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument("skills", type=Path)
    findings, waiting = check(parser.parse_args(argv).skills.resolve())
    for finding in findings:
        print(finding)
    if waiting:
        print(f"not opted in, no metadata.version in SKILL.md: {', '.join(waiting)}")
    return 1 if findings else 0


if __name__ == "__main__":
    sys.exit(main())
