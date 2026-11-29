#!/usr/bin/env python3
"""Check a git repository for content that must not go public.

Scans every commit on every ref (all branches, tags and remote refs), including
commit messages, for:

  email   an author or committer address that is not a GitHub noreply address
  path    a private local path, such as C:\\Users\\<user>\\ or /home/<user>/
  id      a match for a tracker ID pattern you pass with --id-pattern
  word    a term from a word list you keep outside the repository (--words)

With --github OWNER/REPO it also scans pull request and issue titles, bodies,
comments and review bodies through the GitHub CLI (`gh`), because a visibility
change publishes those too.

It does not look for secrets. Run a full-history secret scanner for that, such
as `gitleaks git --log-opts="--all" .`. The summary says so every time.

Exit codes: 0 nothing found, 1 something found, 2 a check could not run or
was not requested. A check that did not run is never reported as clean: the
tracker ID scrub needs --id-pattern, the personal data and employer-name scrub
needs --words, and the PR and issue text review needs --github.

Usage:
  python public_readiness.py --repo . --words ../private-terms.txt \\
      --id-pattern '\\bABC-\\d+\\b' --github owner/repo
"""

from __future__ import annotations

import argparse
import fnmatch
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

NOREPLY = re.compile(r"(^|\+)[^@]*@users\.noreply\.github\.com$|^noreply@github\.com$", re.I)
DEFAULT_PATHS = [
    r"\b[A-Za-z]:[\\/]+Users[\\/]+[^\\/\s\"'`<>]+",  # Windows home folders
    r"/Users/[A-Za-z0-9._-]+/",  # macOS home folders
    r"/home/(?!runner/)[A-Za-z0-9._-]+/",  # Linux home folders, CI runner excluded
]
SNIPPET = 120
# Each history finding kind belongs to one component of the make-public kit.
# The flag is the input a component needs before it searches for anything;
# None means it always runs.
COMPONENTS = [
    ("private path scrub", "path", None),
    ("tracker ID scrub", "id", "--id-pattern REGEX"),
    ("personal data and employer-name scrub", "word", "--words FILE"),
]
NOT_REQUESTED = 3


def run(cmd: list[str], cwd: Path | None = None) -> tuple[int, str]:
    try:
        p = subprocess.run(
            cmd, cwd=cwd, capture_output=True, text=True, encoding="utf-8", errors="replace"
        )
    except FileNotFoundError:
        return 127, ""
    return p.returncode, p.stdout


def split_lines(text: str) -> list[str]:
    # Split on "\n" only. str.splitlines() also breaks on U+2028 and other marks.
    return text.split("\n")


def load_words(path: Path, repo: Path) -> list[str]:
    path = path.resolve()
    if path.is_relative_to(repo.resolve()):
        print(
            "--words must be outside the repository, so the list is never committed",
            file=sys.stderr,
        )
        raise SystemExit(2)
    terms = [w.strip() for w in split_lines(path.read_text(encoding="utf-8"))]
    return [w for w in terms if w and not w.startswith("#")]


def build_patterns(args: argparse.Namespace, repo: Path) -> list[tuple[str, re.Pattern[str]]]:
    pats: list[tuple[str, re.Pattern[str]]] = []
    for p in DEFAULT_PATHS + args.path_pattern:
        pats.append(("path", re.compile(p)))
    for p in args.id_pattern:
        pats.append(("id", re.compile(p)))
    if args.words:
        for w in load_words(Path(args.words), repo):
            pats.append(("word", re.compile(r"(?<!\w)" + re.escape(w) + r"(?!\w)", re.I)))
    return pats


def scan_text(text: str, where: str, pats, found: dict) -> None:
    for line in split_lines(text):
        for kind, pat in pats:
            m = pat.search(line)
            if m:
                key = (kind, m.group(0).lower())
                found.setdefault(key, []).append((where, line.strip()[:SNIPPET]))


def check_emails(repo: Path, allow: set[str]) -> tuple[int, dict]:
    code, out = run(["git", "log", "--all", "--format=%h%x00%ae%x00%ce"], repo)
    if code != 0:
        return 2, {}
    found: dict = {}
    for line in split_lines(out):
        if not line:
            continue
        h, ae, ce = line.split("\x00")
        for e in {ae, ce}:
            if e and not NOREPLY.search(e) and e.lower() not in allow:
                found.setdefault(("email", e.lower()), []).append((h, "commit metadata"))
    return 0, found


def check_history(repo: Path, pats, exclude: list[str]) -> tuple[int, dict]:
    # One pass over every commit's message and patch, on every ref.
    code, out = run(
        ["git", "log", "--all", "-p", "--no-color", "--no-ext-diff", "--format=@@commit %h%n%B"],
        repo,
    )
    if code != 0:
        return 2, {}
    found: dict = {}
    commit, path = "?", "message"
    for line in split_lines(out):
        if line.startswith("@@commit "):
            commit, path = line.split(" ", 1)[1], "message"
            continue
        if line.startswith("+++ b/"):
            path = line[6:]
            continue
        if line.startswith(("---", "+++", "diff --git", "index ", "@@ ")):
            continue
        if path != "message" and not line.startswith("+"):
            continue  # only added lines; removed ones were added by an earlier commit
        if path != "message" and any(fnmatch.fnmatch(path, g) for g in exclude):
            continue
        scan_text(line, f"{commit} {path}", pats, found)
    return 0, found


def check_github(slug: str, pats) -> tuple[int, dict]:
    if not shutil.which("gh"):
        return 2, {}
    found: dict = {}
    for kind, fields in (
        ("pr", "number,title,body,comments,reviews"),
        ("issue", "number,title,body,comments"),
    ):
        code, out = run(
            ["gh", kind, "list", "-R", slug, "--state", "all", "--limit", "5000", "--json", fields]
        )
        if code != 0:
            return 2, {}
        for item in json.loads(out or "[]"):
            where = f"{kind} #{item['number']}"
            scan_text(item.get("title") or "", where, pats, found)
            scan_text(item.get("body") or "", where, pats, found)
            for c in (item.get("comments") or []) + (item.get("reviews") or []):
                scan_text(c.get("body") or "", where + " comment", pats, found)
    return 0, found


def report(name: str, code: int, found: dict, needs: str | None = None) -> None:
    if code == NOT_REQUESTED:
        print(f"[{name}] NOT CHECKED: not requested (pass {needs})")
        return
    if code == 2:
        print(f"[{name}] NOT CHECKED: the check could not run")
        return
    if not found:
        print(f"[{name}] clean")
        return
    print(f"[{name}] {len(found)} finding(s)")
    for (kind, match), hits in sorted(found.items()):
        where, text = hits[0]
        more = f" (+{len(hits) - 1} more)" if len(hits) > 1 else ""
        print(f"  {kind}: {match!r} at {where}{more}")
        if text != "commit metadata":
            print(f"      {text}")


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--repo", default=".", help="repository to scan (default: .)")
    ap.add_argument("--words", help="file of private terms, one per line, kept OUTSIDE the repo")
    ap.add_argument(
        "--id-pattern",
        action="append",
        default=[],
        help="regex for a private tracker ID; repeat for several",
    )
    ap.add_argument(
        "--path-pattern",
        action="append",
        default=[],
        help="extra regex for a private path; repeat for several",
    )
    ap.add_argument(
        "--allow-email",
        action="append",
        default=[],
        help="an address that may appear in commit metadata; repeat for several",
    )
    ap.add_argument(
        "--exclude-path",
        action="append",
        default=[],
        metavar="GLOB",
        help="skip files matching GLOB, such as vendored test data; repeat for several",
    )
    ap.add_argument(
        "--github", metavar="OWNER/REPO", help="also scan PR and issue text on GitHub (needs gh)"
    )
    args = ap.parse_args()

    repo = Path(args.repo)
    if run(["git", "rev-parse", "--git-dir"], repo)[0] != 0:
        print(f"not a git repository: {repo}", file=sys.stderr)
        return 2
    pats = build_patterns(args, repo)

    # A scrub counts as requested only when it has something to search for,
    # so a --words file holding only comments is not a pass either.
    kinds = {kind for kind, _ in pats}
    given = {"--id-pattern REGEX": "id" in kinds, "--words FILE": "word" in kinds}
    results = [
        ("personal email scrub", *check_emails(repo, {e.lower() for e in args.allow_email}), None)
    ]
    hcode, hfound = check_history(repo, pats, args.exclude_path)
    for name, kind, needs in COMPONENTS:
        if needs and not given[needs]:
            # Nothing to search for, so a clean result would be a false pass.
            results.append((name, NOT_REQUESTED, {}, needs))
            continue
        results.append((name, hcode, {k: v for k, v in hfound.items() if k[0] == kind}, None))
    if args.github:
        results.append(("PR and issue text review", *check_github(args.github, pats), None))
    else:
        results.append(("PR and issue text review", NOT_REQUESTED, {}, "--github OWNER/REPO"))

    for name, code, found, needs in results:
        report(name, code, found, needs)
    print("[secrets] NOT CHECKED by this script: run a full-history secret scanner")

    if any(code in (2, NOT_REQUESTED) for _, code, _, _ in results):
        return 2
    return 1 if any(found for _, _, found, _ in results) else 0


if __name__ == "__main__":
    sys.exit(main())
