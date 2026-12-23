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

The --words file has the format commit_gate.py reads: one term per line, `#`
lines are comments, and a line that starts with `re:` is a case-sensitive
regular expression. The output never shows a term, because it can land in a
log. A `word` finding names the term's line in that file. Any other finding on
a line that holds a term, and a file name that holds one, is shown as withheld.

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
import codecs
import fnmatch
import json
import re
import shutil
import subprocess
import sys
import unicodedata
from pathlib import Path
from typing import NoReturn

NOREPLY = re.compile(r"(^|\+)[^@]*@users\.noreply\.github\.com$|^noreply@github\.com$", re.I)
# What may come right before a plain term or a Windows drive letter: no letter, digit or
# underscore, unless it ends a written-out code such as "\n", "\x20", "\u0020" or "%20".
# commit_gate.py has the same lines.
START = (
    r"(?i:(?<!\w)|(?<=\\[abfnrtv])|(?<=\\x[0-9a-f]{2})|(?<=\\u[0-9a-f]{4})"
    r"|(?<=\\U[0-9a-f]{8})|(?<=%[0-9a-f]{2}))"
)
DEFAULT_PATHS = [
    rf"(?=[A-Za-z]:){START}[A-Za-z]:[\\/]+Users[\\/]+[^\\/\s\"'`<>]+",  # Windows home folders
    r"/Users/[A-Za-z0-9._-]+/",  # macOS home folders
    r"/home/(?!runner/)[A-Za-z0-9._-]+/",  # Linux home folders, CI runner excluded
]
SNIPPET = 120
WITHHELD = "a match (withheld, because a private term is beside it)"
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
        p = subprocess.run(cmd, cwd=cwd, capture_output=True)
    except FileNotFoundError:
        return 127, ""
    # Not text=True, which turns a lone "\r" inside a line of a file into a new line.
    # A byte that is not UTF-8 is kept as a stand-in, for readings() to turn back.
    return p.returncode, p.stdout.decode("utf-8", "surrogateescape").replace("\r\n", "\n")


def readings(text: str) -> list[str]:
    """The texts to search. The first is the one to print.

    Text with a byte that is not UTF-8 is read as cp1252 too. An accented letter can be stored
    as one character or as two, so each text is also read with every such pair joined.
    """
    texts = [text]
    if re.search("[\udc80-\udcff]", text):
        raw = text.encode("utf-8", "surrogateescape")
        texts = [raw.decode("cp1252", "replace"), raw.decode("utf-8", "replace")]
    return list(dict.fromkeys(texts + [unicodedata.normalize("NFC", x) for x in texts]))


def printable(text: str) -> str:
    """`text` with its control characters as escapes, so none can start or write over a line."""
    return re.sub(r"[\x00-\x1f\x7f-\x9f]", lambda m: f"\\x{ord(m[0]):02x}", text)


def split_lines(text: str) -> list[str]:
    # Split on "\n" only. str.splitlines() also breaks on U+2028 and other marks.
    return text.split("\n")


def stop(message: str) -> NoReturn:
    print(message, file=sys.stderr)
    raise SystemExit(2)


def term_pattern(term: str) -> re.Pattern[str]:
    """Finds the plain term in any case, but not inside a longer word."""
    text = re.escape(term)
    # The term is looked for first: trying each start before it takes several times as long.
    return re.compile(rf"(?={text}(?!\w)){START}{text}", re.I)


def load_words(path: Path, repo: Path) -> list[tuple[int, re.Pattern[str], re.Pattern[str]]]:
    """Each term's line number, the pattern that finds it and the one that hides it.

    The second also matches inside a longer word, so no output shows a term's text.
    """
    path = path.resolve()
    if path.is_relative_to(repo.resolve()):
        stop("--words must be outside the repository, so the list is never committed")
    # No message echoes the path or a term: both are private.
    try:
        text = path.read_bytes().decode("utf-8-sig")
    except UnicodeDecodeError:
        stop("the --words file is not UTF-8. Save it as UTF-8")
    except OSError:
        stop("the --words file cannot be read")
    words = []
    for number, line in enumerate(text.splitlines(), 1):
        term = unicodedata.normalize("NFC", line.strip())
        if not term or term.startswith("#"):
            continue
        bad = f"line {number} of the --words file"
        if term.startswith("re:"):
            try:
                find = re.compile(term[3:])
            except (re.error, OverflowError, ValueError):  # a large repeat count, clashing flags
                stop(f"{bad} is not a valid regex")
            if find.search(""):
                stop(f"{bad} matches empty text, so it would match every line")
            hide = re.compile(term[3:], re.I)  # some output is in lower case
        elif "#" in term:
            stop(f"{bad} has a # after the term. Put comments on their own line")
        else:
            find = term_pattern(term)
            hide = re.compile(re.escape(term), re.I)
        words.append((number, find, hide))
    return words


class Patterns:
    """What to search for, and what the output must not show."""

    def __init__(self, args: argparse.Namespace, repo: Path) -> None:
        self.shown = [("path", re.compile(p)) for p in DEFAULT_PATHS + args.path_pattern]
        self.shown += [("id", re.compile(p)) for p in args.id_pattern]
        self.words = load_words(Path(args.words), repo) if args.words else []

    def private(self, *texts: str) -> bool:
        # Both patterns: ignoring case makes a negated part of a regex match less.
        return any(
            find.search(x) or hide.search(x)
            for _, find, hide in self.words
            for text in texts
            for x in readings(text)
        )


def scan_text(text: str, where: str, pats: Patterns, found: dict) -> None:
    # GitHub text can hold "\r\n", and a "$" in a pattern does not match before the "\r".
    for line in split_lines(text.replace("\r\n", "\n")):
        texts = readings(line)
        for number, find, _ in pats.words:
            if any(find.search(x) for x in texts):
                found.setdefault(("word", number, False), []).append((where, ""))
        for kind, pat in pats.shown:
            m = next(filter(None, map(pat.search, texts)), None)
            if not m:
                continue
            # Check what is printed too: a term with "^" or "$" can match only the cut text.
            match, snippet = m.group(0).lower(), texts[0].strip()[:SNIPPET]
            snippet = "\t".join(map(printable, snippet.split("\t")))
            hidden = pats.private(line, match, snippet)
            # The key holds the match even when it is withheld, so each one gets its own line.
            hit = (where, "" if hidden else snippet)
            found.setdefault((kind, match, hidden), []).append(hit)


def check_emails(repo: Path, allow: set[str], pats: Patterns) -> tuple[int, dict]:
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
                key = ("email", e.lower(), pats.private(e, e.lower()))
                found.setdefault(key, []).append((h, ""))
    return 0, found


def check_history(repo: Path, pats: Patterns, exclude: list[str]) -> tuple[int, dict]:
    # One pass over every commit's message and patch, on every ref. git allows no NUL in a
    # message, so the two NULs show where each message starts and ends.
    log = ["git", "log", "--all", "-p", "--no-color"]
    code, out = run([*log, "--no-ext-diff", "--format=%x00%h%n%B%n%x00"], repo)
    if code != 0:
        return 2, {}
    found: dict = {}
    commit = label = ""
    in_message = in_hunk = skip = False
    for line in split_lines(out):
        if line == "\0":
            in_message = False
        elif line.startswith("\0"):
            commit, in_message, in_hunk = line[1:], True, False
        elif in_message:
            scan_text(line, f"{commit} message", pats, found)
        # Inside a hunk each line starts with "+", "-", " " or "\\", so none looks like these.
        elif line.startswith("diff --git "):
            in_hunk = False
        elif line.startswith("@@ "):
            in_hunk = True
        elif line.startswith("+++ ") and not in_hunk:
            # git ends a name that holds a space with a tab, and quotes one with odd characters.
            path = line[4:].removesuffix("\t")
            if path.startswith('"'):
                raw = path[1:-1].encode("utf-8", "surrogateescape")
                path = codecs.escape_decode(raw)[0].decode("utf-8", "surrogateescape")
            path = path.removeprefix("b/")
            # A name can hold a newline, which would print as a line of its own.
            name = printable(readings(path)[0])
            label = "a file (name withheld)" if pats.private(path, name) else name
            skip = any(fnmatch.fnmatch(path, g) for g in exclude)
        elif in_hunk and not skip and line.startswith("+"):
            # Only added lines: removed ones were added by an earlier commit.
            scan_text(line[1:], f"{commit} {label}", pats, found)
    return 0, found


def check_github(slug: str, pats: Patterns) -> tuple[int, dict]:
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
    for (kind, match, hidden), hits in sorted(found.items()):
        where, text = hits[0]
        more = f" (+{len(hits) - 1} more)" if len(hits) > 1 else ""
        if kind == "word":
            shown = f"the term on line {match} of the --words file"
        else:
            shown = WITHHELD if hidden else repr(match)
        print(f"  {kind}: {shown} at {where}{more}")
        if text:
            print(f"      {text}")


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--repo", default=".", help="repository to scan (default: .)")
    ap.add_argument(
        "--words",
        help="file of private terms, kept OUTSIDE the repo: one per line, or re: and a regex",
    )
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
    pats = Patterns(args, repo)

    # A scrub counts as requested only when it has something to search for,
    # so a --words file holding only comments is not a pass either.
    given = {"--id-pattern REGEX": bool(args.id_pattern), "--words FILE": bool(pats.words)}
    results = [
        (
            "personal email scrub",
            *check_emails(repo, {e.lower() for e in args.allow_email}, pats),
            None,
        )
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
    sys.stdout.reconfigure(errors="backslashreplace")  # a Windows pipe can't hold every letter
    sys.exit(main())
