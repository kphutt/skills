"""Find every skill folder that states two different versions of itself.

The source is `metadata.version` in the folder's `SKILL.md`. Two other places may state the
version, and each must then equal the source:

- `CHANGELOG.md`: the first `## ` heading that is not `Unreleased`, written `## 0.1.0` or
  `## [0.1.0]`, with an optional date after it.
- `README.md`: every `vX.Y.Z` in the status line, the line that starts with `Status:`.

A folder that states no version anywhere passes. A part that is there but can't be read is a
finding, never a skip. The rules: docs/designs/one-version-number.md.

`check(skills)` returns one line per finding. test_skill_version.py runs it on this repo.
"""

from __future__ import annotations

import re
from pathlib import Path

import yaml

NUMBER = r"(?:0|[1-9]\d*)"
IDENTIFIER = rf"(?:{NUMBER}|\d*[a-zA-Z-][0-9a-zA-Z-]*)"
SEMVER = (
    rf"{NUMBER}\.{NUMBER}\.{NUMBER}(?:-{IDENTIFIER}(?:\.{IDENTIFIER})*)?"
    r"(?:\+[0-9a-zA-Z-]+(?:\.[0-9a-zA-Z-]+)*)?"
)
HEADING = re.compile(r" {0,3}##[ \t]+(.*)")
UNRELEASED = re.compile(r"\[?unreleased\]?(?:\s.*)?", re.IGNORECASE)
RELEASE = re.compile(rf"(?:\[({SEMVER})\]|({SEMVER}))(?:\s.*)?")
# A line that opens with a version, whatever heading marks stand before it.
STRAY = re.compile(r"[\s#\[*_v]*\d+\.\d+\.\d+")
STATUS = re.compile(r"[\s>#*_]*status[\s*_]*(?::|$)(.*)", re.IGNORECASE)
V_NUMBER = re.compile(r"(?<![\w.])v(\d[\w.+-]*)", re.IGNORECASE)
FENCE = re.compile(r" {0,3}(`{3,}|~{3,})(.*)")
PLACES = ("SKILL.md", "CHANGELOG.md", "README.md")


class Unreadable(Exception):
    """A part of a skill folder that is there but can't be read."""


def read(folder: Path, name: str) -> str | None:
    """The file's text, or None when the folder has no file of that name in any case."""
    found = sorted(p.name for p in folder.iterdir() if p.name.lower() == name.lower())
    if not found:
        return None
    if found != [name]:
        raise Unreadable(f"the file must be named {name}, found {', '.join(found)}")
    try:
        return (folder / name).read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError) as e:
        raise Unreadable(f"can't read the file: {e}") from e


def source_version(text: str) -> str | None:
    """`metadata.version` in a SKILL.md, or None when it has none."""
    lines = text.splitlines()
    if not lines or lines[0].rstrip() != "---":
        raise Unreadable("no frontmatter: the first line must be ---")
    end = next((i for i, line in enumerate(lines[1:], 1) if line.rstrip() == "---"), None)
    if end is None:
        raise Unreadable("the frontmatter never closes")
    try:
        data = yaml.safe_load("\n".join(lines[1:end]))
    except yaml.YAMLError as e:
        raise Unreadable(f"the frontmatter is not valid YAML: {e}") from e
    if not isinstance(data, dict):
        raise Unreadable("the frontmatter is not a set of keys")
    if "version" in data:
        raise Unreadable("version must sit under metadata, not at the top level")
    if "metadata" not in data:
        return None
    metadata = data["metadata"]
    if not isinstance(metadata, dict):
        raise Unreadable("metadata is not a set of keys")
    if "version" not in metadata:
        return None
    version = metadata["version"]
    if not isinstance(version, str) or not re.fullmatch(SEMVER, version):
        raise Unreadable(f"metadata.version must be a string like '0.1.0', found {version!r}")
    return version


def unfenced(text: str) -> list[str]:
    """The lines outside fenced code blocks."""
    out: list[str] = []
    fence = ""
    for line in text.splitlines():
        mark = FENCE.match(line)
        if fence:
            if mark and mark[1].startswith(fence) and not mark[2].strip():
                fence = ""
        elif mark:
            fence = mark[1]
        else:
            out.append(line)
    if fence:
        raise Unreadable("a fenced code block never closes")
    return out


def changelog_versions(text: str) -> list[str]:
    """The newest release in a CHANGELOG, as a list of one, or an empty list."""
    lines = unfenced(text)
    for line in lines:
        heading = HEADING.match(line)
        if not heading or UNRELEASED.fullmatch(heading[1].strip()):
            continue
        release = RELEASE.fullmatch(heading[1].strip())
        if not release:
            raise Unreadable(f"the newest release heading has no version: {line.strip()}")
        return [release[1] or release[2]]
    for line in lines:
        if STRAY.match(line):
            raise Unreadable(f"a version must be in a '## ' heading: {line.strip()}")
    return []


def readme_versions(text: str) -> list[str]:
    """Every version in a README's status line. A bare `Status` takes the next line's text."""
    lines = [line for line in unfenced(text) if line.strip()]
    versions: list[str] = []
    for i, line in enumerate(lines):
        status = STATUS.match(line)
        if status:
            said = status[1] if status[1].strip("*_ \t") else " ".join(lines[i + 1 : i + 2])
            versions += [v.rstrip(".") for v in V_NUMBER.findall(said)]
    return versions


def check_folder(folder: Path) -> list[str]:
    findings: list[str] = []
    read_as = (
        lambda text: [source_version(text)],
        changelog_versions,
        readme_versions,
    )
    stated: list[list[str | None]] = []
    for name, versions_in in zip(PLACES, read_as, strict=True):
        try:
            text = read(folder, name)
            stated.append([] if text is None else versions_in(text))
        except Unreadable as e:
            findings.append(f"{folder.name}/{name}: {e}")
            stated.append([])
    if findings:
        return findings
    source = stated[0][0] if stated[0] else None
    for name, versions in zip(PLACES[1:], stated[1:], strict=True):
        for version in versions:
            if version != source:
                wanted = source or "no version"
                findings.append(
                    f"{folder.name}/{name}: states {version}, "
                    f"but metadata.version in SKILL.md states {wanted}"
                )
    return findings


def check(skills: Path) -> list[str]:
    """One line per finding, over every folder in `skills`."""
    folders = sorted(p for p in skills.iterdir() if p.is_dir()) if skills.is_dir() else []
    if not folders:
        return [f"{skills.name}: no skill folders found"]
    return [finding for folder in folders for finding in check_folder(folder)]
