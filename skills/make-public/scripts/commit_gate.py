#!/usr/bin/env python3
"""Refuse a commit that would add something that must not go public.

This is the make-public kit's Commit gate. It scans only what the new commit
adds, never all of history, so a finding already in history does not block
every later commit. public_readiness.py covers history.

  staged         the staged changes and the author and committer addresses
  message FILE   the commit message in FILE (the commit-msg hook passes it)

It looks for private local paths, author or committer addresses that are not
GitHub noreply addresses, and the private terms. It does not look for secrets;
run a secret scanner beside it, such as `gitleaks git --pre-commit --staged`.

The private terms file is named by the PUBLIC_READINESS_WORDS environment
variable and must live outside the repository. One term per line; `#` starts a
comment. A line that starts with `re:` is a regular expression, for example a
private tracker's ID pattern: `re:\\b(?:ABC|XYZ)-\\d+\\b`. While the variable is
unset, or the file holds no terms, every commit is refused, so a machine
without the list never passes by accident.

Exit codes: 0 nothing found, 1 something found, 2 the gate could not run.
"""

from __future__ import annotations

import os
import re
import subprocess
import sys
from pathlib import Path

ENV = "PUBLIC_READINESS_WORDS"
NOREPLY = re.compile(r"(^|\+)[^@]*@users\.noreply\.github\.com$|^noreply@github\.com$", re.I)
PATHS = [
    r"\b[A-Za-z]:[\\/]+Users[\\/]+[^\\/\s\"'`<>]+",  # Windows home folders
    r"/Users/[A-Za-z0-9._-]+/",                    # macOS home folders
    r"/home/(?!runner/)[A-Za-z0-9._-]+/",          # Linux home folders, CI runner excluded
]


def git(*args: str) -> tuple[int, str]:
    p = subprocess.run(["git", *args], capture_output=True, text=True,
                       encoding="utf-8", errors="replace")
    return p.returncode, p.stdout


def fail(msg: str) -> int:
    print(f"commit gate: {msg}", file=sys.stderr)
    return 2


def load_terms() -> list[tuple[str, re.Pattern[str]]] | str:
    name = os.environ.get(ENV, "").strip()
    if not name:
        return f"{ENV} is not set, so the private terms were not searched. Point it at the terms file"
    path = Path(name).expanduser().resolve()
    code, top = git("rev-parse", "--show-toplevel")
    if code == 0 and path.is_relative_to(Path(top.strip()).resolve()):
        return f"{ENV} points inside the repository. Keep the terms file outside it"
    if not path.is_file():
        return f"{ENV} names a file that does not exist: {path}"
    pats = []
    for line in path.read_text(encoding="utf-8").split("\n"):
        term = line.strip()
        if not term or term.startswith("#"):
            continue
        if term.startswith("re:"):
            pats.append(("term", re.compile(term[3:])))
        else:
            pats.append(("term", re.compile(r"(?<!\w)" + re.escape(term) + r"(?!\w)", re.I)))
    if not pats:
        return f"the file {ENV} names holds no terms"
    return pats


def scan(lines, where: str, pats, found: list[str]) -> None:
    for line in lines:
        for kind, pat in pats:
            if pat.search(line):
                # Name the kind and place, never the matched term: the output can land in logs.
                found.append(f"{kind} at {where}: {line.strip()[:120]}" if kind == "path"
                             else f"{kind} at {where}")


def check_staged(pats) -> list[str] | str:
    code, diff = git("diff", "--cached", "--no-color", "--no-ext-diff", "-U0")
    if code != 0:
        return "could not read the staged changes"
    found: list[str] = []
    path = "?"
    for line in diff.split("\n"):
        if line.startswith("+++ "):
            path = line[6:] if line.startswith("+++ b/") else line[4:]
        elif line.startswith("+"):
            scan([line[1:]], path, pats, found)
    for var in ("GIT_AUTHOR_IDENT", "GIT_COMMITTER_IDENT"):
        code, ident = git("var", var)
        m = re.search(r"<([^>]*)>", ident)
        if code != 0 or not m:
            return f"could not read {var}"
        if not NOREPLY.search(m.group(1)):
            found.append(f"email: {var} is not a GitHub noreply address")
    return found


def main(argv: list[str]) -> int:
    if not argv or argv[0] not in ("staged", "message") or (argv[0] == "message") != (len(argv) == 2):
        return fail("usage: commit_gate.py staged | commit_gate.py message FILE")
    terms = load_terms()
    if isinstance(terms, str):
        return fail(terms)
    pats = [("path", re.compile(p)) for p in PATHS] + terms
    if argv[0] == "staged":
        found = check_staged(pats)
        if isinstance(found, str):
            return fail(found)
    else:
        found = []
        text = Path(argv[1]).read_text(encoding="utf-8", errors="replace")
        lines = [ln for ln in text.split("\n") if not ln.startswith("#")]
        scan(lines, "commit message", pats, found)
    for f in found:
        print(f"commit gate: {f}", file=sys.stderr)
    if found:
        print(f"commit gate: refused, {len(found)} finding(s)", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
