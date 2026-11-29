#!/usr/bin/env python
"""Refuse a commit that would add something that must not go public.

This is the make-public kit's Commit gate. It scans only what the new commit
adds, never all of history, so a finding already in history does not block
every later commit. public_readiness.py covers history.

  staged         the staged changes and the author and committer addresses
  message FILE   the commit message in FILE (the commit-msg hook passes it),
                 comment lines included, up to the cut line of `git commit -v`

It looks for private local paths, author or committer addresses that are not
GitHub noreply addresses, and the private terms. It does not look for secrets;
run a secret scanner beside it, such as `gitleaks git --pre-commit --staged`.

The private terms file is named by the PUBLIC_READINESS_WORDS environment
variable and must live outside the repository. One term per line; `#` starts a
comment. A line that starts with `re:` is a regular expression, for example a
private tracker's ID pattern: `re:\\b(?:ABC|XYZ)-\\d+\\b`. The file is read as
UTF-8, with or without a byte order mark.

While the variable is unset, the gate prints one line saying the private terms
were not checked, skips only that check, and runs every other one. So a fresh
clone can commit without the private list. Once the variable is set, the list
must be usable: an empty value, a file that cannot be read or decoded, a file
inside the repository, a file with no terms or a bad `re:` line stops the gate.

A finding names its kind, file and line, never the matched text, because the
output can land in logs and the match is exactly what must not.

Exit codes: 0 nothing found, 1 something found, 2 the gate could not run.
"""

from __future__ import annotations

import os
import re
import subprocess
import sys
from pathlib import Path

ENV = "PUBLIC_READINESS_WORDS"
UNSET_NOTICE = f"private terms not checked: {ENV} unset"
NOREPLY = re.compile(r"(^|\+)[^@]*@users\.noreply\.github\.com$|^noreply@github\.com$", re.I)
PATHS = [
    r"\b[A-Za-z]:[\\/]+Users[\\/]+[^\\/\s\"'`<>]+",  # Windows home folders
    r"/Users/[A-Za-z0-9._-]+/",  # macOS home folders
    r"/home/(?!runner/)[A-Za-z0-9._-]+/",  # Linux home folders, CI runner excluded
]
SCISSORS = re.compile(r"^\S -{24} >8 -{24}\r?$")
HUNK = re.compile(r"^@@ -\d+(?:,\d+)? \+(\d+)(?:,\d+)? @@")
# Pin every diff option a user's config could change, so the output always has
# the shape the parser expects and shows the real added bytes.
DIFF = [
    "diff", "--cached", "--no-color", "--no-ext-diff", "--no-textconv", "--text",
    "--src-prefix=a/", "--dst-prefix=b/", "--unified=0", "--no-renames",
]  # fmt: skip


class GateError(Exception):
    """The gate could not run. Exit 2."""


def git(*args: str) -> tuple[int, str]:
    try:
        p = subprocess.run(
            ["git", *args], capture_output=True, text=True, encoding="utf-8", errors="replace"
        )
    except OSError:
        raise GateError("could not run git") from None
    return p.returncode, p.stdout


def load_terms() -> list[tuple[str, re.Pattern[str]]] | None:
    """Return the private term patterns, or None when the variable is unset."""
    if ENV not in os.environ:
        return None
    name = os.environ[ENV].strip()
    if not name:
        raise GateError(f"{ENV} is set but empty. Unset it, or point it at the terms file")
    # Never echo the path: it is a private local path itself.
    try:
        path = Path(name).expanduser().resolve()
        code, top = git("rev-parse", "--show-toplevel")
        if code == 0 and path.is_relative_to(Path(top.strip()).resolve()):
            raise GateError(f"{ENV} points inside the repository. Keep the terms file outside it")
        text = path.read_bytes().decode("utf-8-sig")
    except OSError:
        raise GateError(f"the file {ENV} names cannot be read") from None
    except UnicodeDecodeError:
        raise GateError(f"the file {ENV} names is not UTF-8. Save it as UTF-8") from None
    pats = []
    for number, line in enumerate(text.splitlines(), 1):
        term = line.strip()
        if not term or term.startswith("#"):
            continue
        if term.startswith("re:"):
            try:
                pats.append(("term", re.compile(term[3:])))
            except re.error:
                # Name the line only: the pattern is a private term too.
                raise GateError(f"line {number} of the terms file is not a valid regex") from None
        else:
            pats.append(("term", re.compile(r"(?<!\w)" + re.escape(term) + r"(?!\w)", re.I)))
    if not pats:
        raise GateError(f"the file {ENV} names holds no terms")
    return pats


def scan(line: str, where: str, pats, found: list[str]) -> None:
    for kind, pat in pats:
        if pat.search(line):
            found.append(f"{kind} at {where}")


def header_path(line: str) -> str:
    rest = line[4:]
    return rest[2:] if rest.startswith("b/") else rest


def check_staged(pats) -> list[str]:
    code, diff = git(*DIFF)
    if code != 0:
        raise GateError("could not read the staged changes")
    found: list[str] = []
    path, number, in_hunk = "?", 0, False
    for line in diff.split("\n"):
        # A file's header runs from "diff --git" to its first hunk. Inside a hunk
        # every line starting "+" is added content, even one that reads "+++ x".
        if line.startswith("diff --git "):
            path, in_hunk = "?", False
        elif not in_hunk and line.startswith("+++ "):
            path = header_path(line)
        elif m := HUNK.match(line):
            number, in_hunk = int(m.group(1)), True
        elif in_hunk and line.startswith("+"):
            scan(line[1:], f"{path}:{number}", pats, found)
            number += 1
    for var in ("GIT_AUTHOR_IDENT", "GIT_COMMITTER_IDENT"):
        code, ident = git("var", var)
        m = re.search(r"<([^>]*)>", ident)
        if code != 0 or not m:
            raise GateError(f"could not read {var}")
        if not NOREPLY.search(m.group(1)):
            found.append(f"email: {var} is not a GitHub noreply address")
    return found


def check_message(file: str, pats) -> list[str]:
    try:
        text = Path(file).read_text(encoding="utf-8-sig", errors="replace")
    except OSError:
        raise GateError("could not read the commit message file") from None
    found: list[str] = []
    # Comment lines are scanned too: with `git commit -m` or --cleanup=verbatim
    # git keeps them in the commit. Only the diff that `git commit -v` shows
    # below its cut line is left out, since git always drops it.
    for number, line in enumerate(text.split("\n"), 1):
        if SCISSORS.match(line):
            break
        scan(line, f"commit message:{number}", pats, found)
    return found


def main(argv: list[str]) -> int:
    try:
        if (
            not argv
            or argv[0] not in ("staged", "message")
            or (argv[0] == "message") != (len(argv) == 2)
        ):
            raise GateError("usage: commit_gate.py staged | commit_gate.py message FILE")
        terms = load_terms()
        if terms is None:
            print(f"commit gate: {UNSET_NOTICE}", file=sys.stderr)
        pats = [("path", re.compile(p)) for p in PATHS] + (terms or [])
        found = check_staged(pats) if argv[0] == "staged" else check_message(argv[1], pats)
    except GateError as e:
        print(f"commit gate: {e}", file=sys.stderr)
        return 2
    for f in found:
        print(f"commit gate: {f}", file=sys.stderr)
    if found:
        print(f"commit gate: refused, {len(found)} finding(s)", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
