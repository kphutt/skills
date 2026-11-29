#!/usr/bin/env python
"""Refuse a commit that would add something that must not go public.

This is the make-public kit's Commit gate. It scans only what the new commit
adds, never all of history, so a finding already in history does not block
every later commit. public_readiness.py covers history.

  staged         the staged changes, their file names, and the author and
                 committer (address and name)
  message FILE   the commit message in FILE (the commit-msg hook passes it),
                 and the author and committer again, since by then git knows
                 an --author or amended author

It looks for private local paths, addresses that are not GitHub noreply
addresses, and the private terms. It does not look for secrets; run a secret
scanner beside it, such as `gitleaks git --pre-commit --staged`.

Added content it cannot read as text is a finding, never a silent pass: a
UTF-16 file (with a byte order mark) is decoded and scanned, and any other
file whose added lines hold NUL bytes is reported as not scanned.

The private terms file is named by the PUBLIC_READINESS_WORDS environment
variable and must live outside the repository. One term per line. A line whose
first character is `#` is a comment; a `#` after a term is an error, so a
comment can never quietly become part of a term. Plain terms ignore case. A
line that starts with `re:` is a case-sensitive regular expression, for
example a private tracker's ID pattern: `re:\\b(?:ABC|XYZ)-\\d+\\b`. A
pattern that matches empty text is an error. The file is read as UTF-8, with
or without a byte order mark.

While the variable is unset, the gate prints one line saying the private terms
were not checked, skips only that check, and runs every other one. So a fresh
clone can commit without the private list. Once the variable is set, the list
must be usable: an empty value, a file that cannot be read or decoded, a file
inside the repository, a file with no terms or a bad line stops the gate.

A finding names its kind, file and line, never the matched text, because the
output can land in logs and the match is exactly what must not. A file whose
name itself matches is shown as a numbered, withheld name.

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
NOREPLY = re.compile(r"(?:\d+\+)?[^@+\s]+@users\.noreply\.github\.com|noreply@github\.com", re.I)
# A POSIX home path ends at a separator, a quote, a bracket, a space or the end.
END = r"(?=[/\s\"'`)>\]]|$)"
PATHS = [
    r"(?i)\b[A-Z]:[\\/]+Users[\\/]+[^\\/\s\"'`<>]+",  # Windows home folders, any case
    r"/Users/[A-Za-z0-9._-]+" + END,  # macOS home folders
    r"/home/(?!runner" + END + r")[A-Za-z0-9._-]+" + END,  # Linux homes, CI runner excluded
]
SCISSORS = re.compile(r"^\S -{24} >8 -{24}$")
HUNK = re.compile(r"^@@ -\d+(?:,\d+)? \+(\d+)(?:,\d+)? @@")
UTF16_BOMS = (b"\xff\xfe", b"\xfe\xff")
# Pin every diff option a user's config could change, so the output always has
# the shape the parser expects and shows the real added bytes.
DIFF = [
    "diff", "--cached", "--no-color", "--no-ext-diff", "--no-textconv", "--text",
    "--src-prefix=a/", "--dst-prefix=b/", "--unified=0", "--no-renames",
]  # fmt: skip


class GateError(Exception):
    """The gate could not run. Exit 2."""


def git_bytes(*args: str) -> tuple[int, bytes]:
    try:
        p = subprocess.run(["git", *args], capture_output=True)
    except OSError:
        raise GateError("could not run git") from None
    return p.returncode, p.stdout


def git(*args: str) -> tuple[int, str]:
    # Decode by hand and never translate newlines: a lone carriage return
    # inside an added line must stay inside that line.
    code, out = git_bytes(*args)
    return code, out.decode("utf-8", "replace")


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
    except UnicodeDecodeError:
        raise GateError(f"the file {ENV} names is not UTF-8. Save it as UTF-8") from None
    except (OSError, ValueError, RuntimeError):
        raise GateError(f"the file {ENV} names cannot be read") from None
    pats = []
    for number, line in enumerate(text.splitlines(), 1):
        term = line.strip()
        if not term or term.startswith("#"):
            continue
        # Name the line only, never its text: every line is a private term.
        bad = f"line {number} of the terms file"
        if term.startswith("re:"):
            try:
                pat = re.compile(term[3:])
            except re.error:
                raise GateError(f"{bad} is not a valid regex") from None
            if pat.search(""):
                raise GateError(f"{bad} matches empty text, so it would match every line")
        elif "#" in term:
            raise GateError(f"{bad} has a # after the term. Put comments on their own line")
        else:
            pat = re.compile(r"(?<!\w)" + re.escape(term) + r"(?!\w)", re.I)
        pats.append(("term", pat))
    if not pats:
        raise GateError(f"the file {ENV} names holds no terms")
    return pats


def matches(text: str, pats) -> list[str]:
    return [kind for kind, pat in pats if pat.search(text)]


def scan(line: str, where: str, pats, found: list[str]) -> None:
    found.extend(f"{kind} at {where}" for kind in matches(line, pats))


def check_ident(pats, found: list[str]) -> None:
    for var in ("GIT_AUTHOR_IDENT", "GIT_COMMITTER_IDENT"):
        code, ident = git("var", var)
        m = re.match(r"(.*?)\s*<([^>]*)>", ident)
        if code != 0 or not m:
            raise GateError(f"could not read {var}")
        if not NOREPLY.fullmatch(m.group(2)):
            found.append(f"email: {var} is not a GitHub noreply address")
        scan(m.group(1), f"{var} name", pats, found)


def file_labels(pats, found: list[str]) -> dict[str, str]:
    """Scan each staged file name; return the label to print for each one."""
    code, out = git("diff", "--cached", "--name-only", "-z", "--no-renames", "--diff-filter=d")
    if code != 0:
        raise GateError("could not read the staged file names")
    labels = {}
    for n, name in enumerate(filter(None, out.split("\0")), 1):
        kinds = matches(name, pats)
        labels[name] = f"file #{n} (name withheld)" if kinds else name
        found.extend(f"{kind} in the name of {labels[name]}" for kind in kinds)
    return labels


def scan_utf16(name: str, label: str, pats, found: list[str]) -> bool:
    """Scan a staged UTF-16 file whole. False when the blob is not UTF-16."""
    code, blob = git_bytes("cat-file", "blob", f":{name}")
    if code != 0 or not blob.startswith(UTF16_BOMS):
        return False
    try:
        text = blob.decode("utf-16")
    except UnicodeDecodeError:
        return False
    for number, line in enumerate(text.split("\n"), 1):
        scan(line, f"{label}:{number}", pats, found)
    return True


def check_staged(pats) -> list[str]:
    found: list[str] = []
    labels = file_labels(pats, found)
    code, diff = git("-c", "core.quotePath=false", *DIFF)
    if code != 0:
        raise GateError("could not read the staged changes")
    name, number, in_hunk, skip = "?", 0, False, False
    for line in diff.split("\n"):
        # A file's header runs from "diff --git" to its first hunk. Inside a hunk
        # every line starting "+" is added content, even one that reads "+++ x".
        if line.startswith("diff --git "):
            name, in_hunk, skip = "?", False, False
        elif not in_hunk and line.startswith("+++ "):
            # Git ends a name holding a space with a tab, so the name ends there.
            name = (line[6:] if line.startswith("+++ b/") else line[4:]).rstrip("	")
        elif m := HUNK.match(line):
            number, in_hunk = int(m.group(1)), True
        elif in_hunk and line.startswith("+") and not skip:
            label = labels.get(name) or ("a file (name withheld)" if matches(name, pats) else name)
            if "\0" in line:
                # Not text. Scan it as UTF-16 if it is, else say it was not scanned.
                skip = True
                if not scan_utf16(name, label, pats, found):
                    found.append(f"binary content not scanned at {label}")
                continue
            scan(line[1:], f"{label}:{number}", pats, found)
            number += 1
    check_ident(pats, found)
    return found


def check_message(file: str, pats) -> list[str]:
    try:
        text = Path(file).read_bytes().decode("utf-8-sig", "replace")
    except OSError:
        raise GateError("could not read the commit message file") from None
    found: list[str] = []
    below_cut = False
    # Comment lines are scanned too: with `git commit -m` or --cleanup=verbatim
    # git keeps them in the commit. Below a cut line, the diff `git commit -v`
    # adds is skipped only for its removed and context lines; every other line
    # is still scanned, because with -m or -F git keeps the text after a cut line.
    for number, line in enumerate(re.split(r"\r\n|\n|\r", text), 1):
        if SCISSORS.match(line):
            below_cut = True
        elif not (below_cut and line[:1] in ("-", " ")):
            scan(line, f"commit message:{number}", pats, found)
    check_ident(pats, found)
    return found


def main(argv: list[str]) -> int:
    try:
        if argv != ["staged"] and not (len(argv) == 2 and argv[0] == "message"):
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
