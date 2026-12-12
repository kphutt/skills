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

It prints one line per failure, then the folders that have not opted in, by name. It exits 0
when nothing failed, else 1. A part that is missing or can't be read is a failure, never a
skip. The rules: docs/designs/skill-checklist.md.
"""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

from skill_version import (
    BLOCK,
    HEADING,
    STATUS,
    Unreadable,
    frontmatter,
    read,
    skill_versions,
    unfenced,
)

# Each license a skill may name, and the words the repo's LICENSE file then opens with.
LICENSES = {"MIT": "MIT License"}


def needed(folder: Path, name: str) -> str:
    text = read(folder, name)
    if text is None:
        raise Unreadable(f"{name} is missing")
    return text


def sections(text: str) -> list[tuple[str, list[str]]]:
    """Each `## ` heading in lower case with the lines under it. The first has no heading."""
    found: list[tuple[str, list[str]]] = [("", [])]
    for line in unfenced(text):
        heading = HEADING.match(line)
        if heading:
            found.append((heading[1].strip(" #").lower(), []))
        else:
            found[-1][1].append(line)
    return found


def check_readme(text: str) -> list[str]:
    findings = []
    parts = sections(text)
    if not any(STATUS.findall("\n".join(parts[0][1]))):
        findings.append("no 'Status:' line before the first '## ' heading")
    titles = [title for title, _ in parts]
    if "before and after" not in titles:
        return [*findings, "no '## Before and after' section"]
    at = titles.index("before and after")
    if "how it works" in titles[:at]:
        findings.append("'## Before and after' must come before '## How it works'")
    blocks = parts[at][1].count(BLOCK)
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
            if skill is None or not skill_versions(skill):
                waiting.append(folder.name)
                continue
            findings += [
                f"{folder.name}/SKILL.md: {f}" for f in check_license(skill, skills.parent)
            ]
        except Unreadable as e:
            findings.append(f"{folder.name}/SKILL.md: {e}")
            continue
        try:
            readme = check_readme(needed(folder, "README.md"))
        except Unreadable as e:
            readme = [str(e)]
        findings += [f"{folder.name}/README.md: {f}" for f in readme]
        if any(folder.rglob("*.py")):
            with_code.append(folder)
    return findings + check_tests(skills, with_code), waiting


def main(argv: list[str]) -> int:
    if len(argv) != 1:
        print("usage: check_skill.py <the folder that holds the skills>")
        return 1
    findings, waiting = check(Path(argv[0]).resolve())
    for finding in findings:
        print(finding)
    if waiting:
        print(f"not opted in, no metadata.version in SKILL.md: {', '.join(waiting)}")
    return 1 if findings else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
