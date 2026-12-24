"""Check every SKILL.md's frontmatter against the open Agent Skills spec.

Run from the repo's root:

    python scripts/skill_version/check_frontmatter.py skills

The rules come from skills-ref, the spec's own reference library, pinned in
.pre-commit-config.yaml. It checks which fields are there, the name and the lengths. This script
adds what it leaves out:

- The type of every value: `metadata` maps text to text, and every other field is text. None of
  them may be empty.
- A name that is exactly the folder's. The library trims and normalizes both before it compares.
- Reading the file. The library ends the frontmatter at the first `---` it finds, even one inside
  a value, and never sees the fields after it.

It prints one line per finding and exits 1, or exits 0 when there is none. A folder with no
SKILL.md is a finding, except the ones in NOT_YET, which the output names. So is a name in NOT_YET
that has no folder.
The standard and its pinned version: docs/designs/skill-frontmatter.md.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from skill_version import Unreadable, frontmatter, read
from skills_ref.validator import validate_metadata

# Folders that hold a backlog but no skill yet. One that gains a SKILL.md must leave this list.
NOT_YET: tuple[str, ...] = ()


def wrong_types(data: dict) -> list[str]:
    """The values that are not the type the spec gives their field."""
    findings = []
    for field, value in data.items():
        if not isinstance(field, str):
            findings.append(f"a field's name must be text, found {field!r}")
        elif field == "metadata":
            if not (isinstance(value, dict) and value):
                findings.append(
                    f"metadata must be a set of keys that is not empty, found {value!r}"
                )
                continue
            for key, each in value.items():
                if not (isinstance(key, str) and isinstance(each, str)):
                    findings.append(f"metadata.{key} must be text, so put it in quotes: {each!r}")
                elif not each.strip():
                    findings.append(f"metadata.{key} must not be empty")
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
        data = frontmatter(text)
    except Unreadable as e:
        return [f"SKILL.md: {e}"]
    # The library fails on some wrong types, so it runs only once every type is right.
    findings = wrong_types(data) or validate_metadata(data, folder)
    if not findings and data["name"] != folder.name:
        findings = [f"name must be exactly the folder's name, found {data['name']!r}"]
    return [f"SKILL.md: {finding}" for finding in findings]


def check(skills: Path) -> list[str]:
    """One line per finding, over every folder in `skills`."""
    folders = sorted(p for p in skills.iterdir() if p.is_dir()) if skills.is_dir() else []
    if not folders:
        return [f"{skills.name}: no skill folders found"]
    findings = [f"{folder.name}: {line}" for folder in folders for line in check_folder(folder)]
    gone = [name for name in NOT_YET if name not in {folder.name for folder in folders}]
    return findings + [
        f"{name}: it has no folder, so take it off NOT_YET in check_frontmatter.py" for name in gone
    ]


def main() -> int:
    parser = argparse.ArgumentParser(description="Check every SKILL.md's frontmatter.")
    parser.add_argument("skills", type=Path, help="the folder that holds the skill folders")
    findings = check(parser.parse_args().skills)
    waiting = f"; no skill yet in: {', '.join(NOT_YET)}" if NOT_YET else ""
    print("\n".join(findings) or f"all clean{waiting}")
    return 1 if findings else 0


if __name__ == "__main__":
    # A finding quotes the file, so it can hold a character the console's encoding lacks.
    sys.stdout.reconfigure(encoding="utf-8", errors="backslashreplace")
    sys.exit(main())
