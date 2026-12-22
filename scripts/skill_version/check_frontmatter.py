"""Check every SKILL.md's frontmatter against the open Agent Skills spec.

Run from the repo's root:

    python scripts/skill_version/check_frontmatter.py skills

The checker is skills-ref, the spec's own reference library, pinned in .pre-commit-config.yaml.
It checks which fields are there, the name and the lengths. It does not check the type of
every value, so this script adds that: `metadata` maps text to text, and every other field is
text that is not empty.

It prints one line per finding and exits 1, or exits 0 when there is none. A folder with no
SKILL.md is a finding, except the ones in NOT_YET, which the output names.
The standard and its pinned version: docs/designs/skill-frontmatter.md.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from skill_version import Unreadable, frontmatter, read
from skills_ref import validate

# Folders that hold a backlog but no skill yet. One that gains a SKILL.md must leave this list.
NOT_YET = ("ship-text",)


def wrong_types(data: dict) -> list[str]:
    """The values that are not the type the spec gives their field."""
    findings = []
    for field, value in data.items():
        if field == "metadata":
            if not isinstance(value, dict):
                findings.append("metadata must be a set of keys")
                continue
            findings += [
                f"metadata.{key} must be text, so put it in quotes: {each!r}"
                for key, each in value.items()
                if not (isinstance(key, str) and isinstance(each, str))
            ]
        elif not (isinstance(value, str) and value.strip()):
            findings.append(f"{field} must be text that is not empty, found {value!r}")
    return findings


def check_folder(folder: Path) -> list[str]:
    try:
        text = read(folder, "SKILL.md")
        if text is None:
            return [] if folder.name in NOT_YET else ["SKILL.md is missing"]
        if folder.name in NOT_YET:
            return ["it has a SKILL.md now, so take it off NOT_YET in check_frontmatter.py"]
        findings = wrong_types(frontmatter(text))
    except Unreadable as e:
        return [f"SKILL.md: {e}"]
    return [f"SKILL.md: {finding}" for finding in findings + validate(folder)]


def check(skills: Path) -> list[str]:
    """One line per finding, over every folder in `skills`."""
    folders = sorted(p for p in skills.iterdir() if p.is_dir()) if skills.is_dir() else []
    if not folders:
        return [f"{skills.name}: no skill folders found"]
    return [f"{folder.name}: {line}" for folder in folders for line in check_folder(folder)]


def main() -> int:
    parser = argparse.ArgumentParser(description="Check every SKILL.md's frontmatter.")
    parser.add_argument("skills", type=Path, help="the folder that holds the skill folders")
    findings = check(parser.parse_args().skills)
    print("\n".join(findings) or f"all clean; no skill yet in: {', '.join(NOT_YET)}")
    return 1 if findings else 0


if __name__ == "__main__":
    sys.exit(main())
