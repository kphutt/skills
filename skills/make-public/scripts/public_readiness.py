#!/usr/bin/env python3
"""Check a git repository for content that must not go public.

Scans every commit on every ref in this clone (branches, tags and remote refs):
its message, its author and committer names, its file names, and every line it
adds to a file, lines typed while merging included. It also reads the names of
those refs, and the message and tagger name of each annotated tag, also of a
signed tag that a merge commit keeps. It searches them for:

  email   an author, committer or tagger address that is not a GitHub noreply one,
          or an address in a message line such as `Co-authored-by: Ana <ana@a.example>`
  path    a private local path, such as C:\\Users\\<user>\\ or /home/<user>/
  id      a tracker ID, by the prefix you pass with --id-prefix, such as ABC
          for ABC-12, or by a regex of your own with --id-pattern
  word    a term from a word list you keep outside the repository (--words)

With --github OWNER/REPO it also scans pull request and issue titles, bodies,
comments, review bodies, pull request branch names, and review comments on lines
with the file name and code above them, through the GitHub CLI (`gh`), because a
visibility change publishes those too. It then checks that this clone holds the
last commit of each pull request, which a normal clone may lack.

The last lines say what the run read. Look at everything else yourself. A file
is read as UTF-16 when a line of it, in any commit, has a control character or
starts with a UTF-16 byte order mark. Each version of such a file is read whole.

The --words file has the format commit_gate.py reads: one term per line, `#`
lines are comments, and a line that starts with `re:` is a case-sensitive
regular expression. The output never shows a term, because it can land in a
log. A term is found beside an underscore, but not inside a longer word. The
spaces inside it also match hyphens and underscores, and the other way round. An
end that is a mark, such as the `@` in `@a.example`, can touch a letter. A
`word` finding names the term's line in that file. Any other finding on a line
that holds a term, and a file name that holds one, is shown as withheld.

It does not look for secrets. Run a full-history secret scanner for that, with
the two commands in the README's Full-history secret scan. The summary says so
every time.

Exit codes: 0 nothing found, 1 something found, 2 a check could not run or
was not requested. A check that did not run is never reported as clean: the
tracker ID scrub needs --id-prefix or --id-pattern, the personal data and
employer-name scrub needs --words, and the two pull request checks need --github. A shallow clone
stops the run with 2, and a ref that leads to no commit makes it end with 2.

Usage:
  python public_readiness.py --repo . --words ../private-terms.txt \\
      --id-prefix ABC --github owner/repo
"""

from __future__ import annotations

import argparse
import codecs
import fnmatch
import json
import os
import re
import shutil
import subprocess
import sys
import unicodedata
from pathlib import Path
from typing import NoReturn

NOREPLY = re.compile(r"(^|\+)[^@]*@users\.noreply\.github\.com$|^noreply@github\.com$", re.I)
# A message line that names a person, such as "Co-authored-by: Ana <ana@a.example>".
CREDIT = re.compile(r"^[ \t]*[a-z][a-z0-9-]*[ \t]*:(.*)", re.I | re.M)
# An address in angle brackets. A ":" or a "/" makes it a URL or a git address.
ADDRESS = re.compile(r"<([^<>\s@:/]+@[^<>\s@:/]+)>")
# Addresses in such a line that belong to a service: Dependabot signs with GitHub's support one.
SERVICE = re.compile(r"^(no-?reply@.+|support@github\.com)$", re.I)
# What may come right before a plain term or a Windows drive: no letter or digit,
# unless it ends a written-out code such as "\n", "\x20", "\u0020" or "%20".
# commit_gate.py has the same lines.
START = (
    r"(?i:(?<![^\W_])|(?<=\\[abfnrtv])|(?<=\\x[0-9a-f]{2})|(?<=\\u[0-9a-f]{4})"
    r"|(?<=\\U[0-9a-f]{8})|(?<=%[0-9a-f]{2}))"
)
# What may come right before "/home/": a drive letter, a compiler flag of one letter, or a longer
# one that GCC has for a folder. More would also fit a part of an app.
FOLDER_FLAG = r"(?<=[-/][A-Za-z])|(?<=-isystem)|(?<=-iquote)|(?<=-isysroot)|(?<=-idirafter)"
# The folders that Fedora Silverblue, FreeBSD, Solaris and macOS keep home folders in.
SYSTEM_FOLDER = r"(?<=/var)|(?<=/usr)|(?<=/export)|(?<=/System/Volumes/Data)"
# A name in a home path: letters of any alphabet, and an accent stored on its own.
NAME = r"[\w.\-\u0300-\u036f]"
# The home folder of a CI runner, which is not private. A full stop can come after it.
RUNNER = rf"runner(?:/|\.*(?!/|{NAME}))"
# With no slash after the name, a path under "home" could be a part of an app, as in "../home/".
# So it counts only where a path can start, or after a flag, a drive letter or a system folder.
BEFORE = rf"(?<![.~@)}}\-]){START}|{FOLDER_FLAG}|{SYSTEM_FOLDER}"
HOME_PATHS = [
    rf"(?:{top}{NAME}+(?=/)|(?:{BEFORE}){top}{NAME}+(?<!\.))"
    # macOS and Linux home folders, CI runner excluded
    for top in ("/Users/", rf"/home/(?!{RUNNER})")
]
DEFAULT_PATHS = [
    # Windows home folders. With a "/" after the drive, "https://users/x" looks much the same.
    rf"(?i)(?=[A-Z]:)(?:(?=.:\\)|{START})[A-Z]:[\\/]+Users[\\/]+[^\\/\s\"'`<>]+",
    *HOME_PATHS,
]
SNIPPET = 120
WITHHELD = "a match (withheld, because a private term is beside it)"
# Each history finding kind belongs to one component of the make-public kit.
# The flag is the input a component needs before it searches for anything;
# None means it always runs.
COMPONENTS = [
    ("private path scrub", "path", None),
    ("tracker ID scrub", "id", "--id-prefix PREFIX"),
    ("personal data and employer-name scrub", "word", "--words FILE"),
]
# A mistake, a large repeat count, clashing flags, and brackets nested thousands deep.
BAD_REGEX = (re.error, OverflowError, ValueError, RecursionError)
NOT_REQUESTED = 3
LACKING = 4
LIMIT = 5000  # `gh` stops at the --limit it is given and does not say so
PAGE = 100  # `gh pr list` and `gh issue list` give at most this many comments or reviews of each
PR_TEXT = "PR and issue text review"
PR_COMMITS = "pull request commits"
SLASH = re.compile(r"[\\/]")


def run(cmd: list[str], cwd: Path | None = None) -> tuple[int, str]:
    try:
        # Git's old grafts file can hide a commit, so git is told to read none.
        env = {**os.environ, "GIT_GRAFT_FILE": os.devnull}
        p = subprocess.run(cmd, cwd=cwd, capture_output=True, env=env)
    except OSError:  # no such program, or a folder this user can't open
        return 127, ""
    # Not text=True, which turns a lone "\r" inside a line of a file into a new line.
    # A byte that is not UTF-8 is kept as a stand-in, for readings() to turn back.
    return p.returncode, p.stdout.decode("utf-8", "surrogateescape")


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
    # Not str.splitlines(), which also breaks on U+2028 and other marks.
    return re.split(r"\r\n?|\n", text)


def plain_path(path: str) -> str:
    """A path to compare: in lower case, with single forward slashes and none at the ends.

    An accented letter can be stored as one character or as two, so each pair is joined.
    """
    return re.sub(r"[\\/]+", "/", unicodedata.normalize("NFC", path)).strip("/").lower()


def stop(message: str) -> NoReturn:
    print(message, file=sys.stderr)
    raise SystemExit(2)


def term_text(term: str) -> str:
    """The plain term as a regex. Between two of its words, spaces, hyphens and underscores count
    as the same, because a branch or a file name can't hold a space."""
    words = re.split(r"(?<=[^\s_-])[\s_-]+(?=[^\s_-])", term)
    return r"[\s_-]+".join(map(re.escape, words))


def term_pattern(term: str) -> re.Pattern[str]:
    """Finds the plain term in any case, but not inside a longer word.

    An end of the term that is not a letter or a digit, such as the "@" in "@a.example", can
    stand right beside one.
    """
    text = term_text(term)
    start = START if term[0].isalnum() else ""
    end = r"(?![^\W_])" if term[-1].isalnum() else ""
    # The term is looked for first: trying each start before it takes several times as long.
    return re.compile(rf"(?={text}{end}){start}{text}", re.I)


def repo_folders(repo: Path) -> list[Path]:
    """The folders the repository is known to keep files in, however `repo` names it: a folder
    inside it, its .git folder, a bare repository, or one of several worktrees."""
    listed = run(["git", "worktree", "list", "--porcelain"], repo)[1].split("\n")
    trees = [x.removeprefix("worktree ") for x in listed if x.startswith("worktree ")]
    # For a submodule, or a repository whose git folder is kept apart, that list gives the git
    # folder and not the folder its files are in, so git is asked for that one too.
    asked = [repo, *map(Path, trees)]
    tops = [run(["git", "rev-parse", "--show-toplevel"], x)[1].removesuffix("\n") for x in asked]
    return [Path(x).resolve() for x in (*trees, *tops) if x]


def load_words(path: Path, repo: Path) -> list[tuple[int, re.Pattern[str], re.Pattern[str]]]:
    """Each term's line number, the pattern that finds it and the one that hides it.

    The second also matches inside a longer word, so no output shows a term's text.
    """
    path = path.resolve()
    if any(path.is_relative_to(folder) for folder in repo_folders(repo)):
        stop("--words must be outside the repository, so the list is never committed")
    # No message echoes the path or a term: both are private.
    try:
        text = path.read_bytes().decode("utf-8-sig")
    except UnicodeDecodeError:
        text = "\0"
    except OSError:
        stop("the --words file cannot be read")
    # Without a byte order mark, UTF-16 can pass as UTF-8 with these characters between the letters.
    if re.search(r"[\0-\x08\x0e-\x1f\x7f-\x84\x86-\x9f]", text):
        stop("the --words file is not UTF-8. Save it as UTF-8")
    words = []
    for number, line in enumerate(text.splitlines(), 1):
        term = unicodedata.normalize("NFC", line.strip())
        if not term or term.startswith("#"):
            continue
        bad = f"line {number} of the --words file"
        if term.startswith("re:"):
            try:
                find = re.compile(term[3:])
            except BAD_REGEX:
                stop(f"{bad} is not a valid regex")
            if find.search(""):
                stop(f"{bad} matches empty text, so it would match every line")
            hide = re.compile(term[3:], re.I)  # some output is in lower case
        elif "#" in term:
            stop(f"{bad} has a # after the term. Put comments on their own line")
        else:
            find = term_pattern(term)
            hide = re.compile(term_text(term), re.I)
        words.append((number, find, hide))
    return words


def option_patterns(option: str, given: list[str]) -> list[re.Pattern[str]]:
    patterns = []
    for number, text in enumerate(given, 1):
        try:
            patterns.append(re.compile(text))
        except BAD_REGEX:
            # The message does not echo the pattern, which can be private.
            stop(f"{option} number {number} is not a valid regex")
    return patterns


def id_patterns(prefixes: list[str]) -> list[re.Pattern[str]]:
    """Finds the IDs with each prefix, in any case. An ID can stand beside an underscore, as in the
    branch name `fix_abc-12_dates`, and text can follow its number, but nothing longer ends in the
    prefix: `xabc-9` is no `ABC` ID."""
    patterns = []
    for number, prefix in enumerate(prefixes, 1):
        if not re.fullmatch(r"[A-Za-z][A-Za-z0-9_]*", prefix):
            stop(
                f"--id-prefix number {number} is not a prefix. Give the part before the hyphen, "
                "such as ABC for ABC-12, or use --id-pattern for an ID of another shape"
            )
        patterns.append(re.compile(rf"{START}{prefix}-[0-9]+", re.I))
    return patterns


class Patterns:
    """What to search for, and what the output must not show."""

    def __init__(self, args: argparse.Namespace, repo: Path) -> None:
        paths = [re.compile(p) for p in DEFAULT_PATHS]
        paths += option_patterns("--path-pattern", args.path_pattern)
        self.shown = [("path", p) for p in paths]
        ids = id_patterns(args.id_prefix) + option_patterns("--id-pattern", args.id_pattern)
        self.shown += [("id", p) for p in ids]
        # Not an empty one, which would allow an empty match, found again and again.
        self.allowed = {plain_path(p) for p in args.allow_path} - {""}
        self.words = load_words(Path(args.words), repo) if args.words else []
        self.numbers: dict[str, dict[str, int]] = {}

    def find(self, kind: str, pat: re.Pattern[str], texts: list[str], name: bool) -> list[str]:
        """Each match in `texts`, once and in lower case, but no path the user allowed.
        `name` says they are file names, whose last part is a file and not a home folder."""
        seen: dict[str, str] = {}
        folders_only = name and pat.pattern in HOME_PATHS
        for text in texts:
            at = 0
            while at <= len(text) and (m := pat.search(text, at)):
                at = max(m.end(), m.start() + 1)  # a match can be empty
                if kind == "path" and plain_path(m[0]) in self.allowed:
                    # Another path can start at any slash in this one.
                    slash = SLASH.search(text, m.start() + 1, m.end())
                    at = slash.start() if slash else at
                elif not folders_only or "/" in text[m.end() :]:
                    match = m[0].lower()
                    seen.setdefault(unicodedata.normalize("NFC", match), match)
        return list(seen.values())

    def private(self, *texts: str) -> bool:
        # Both patterns: ignoring case makes a negated part of a regex match less.
        return any(
            find.search(r) or hide.search(r)
            for _, find, hide in self.words
            for text in texts
            for r in readings(text)
        )

    def number(self, name: str, kind: str) -> str:
        """Names a file or a tag by a number, so two private names never print as one place."""
        seen = self.numbers.setdefault(kind, {})
        return f"{kind} #{seen.setdefault(name, len(seen) + 1)}"

    def label(self, name: str, kind: str) -> str:
        """The name to print for a file or a tag."""
        # A name can hold a newline, which would print as a line of its own.
        shown = printable(readings(name)[0])
        if self.private(name, shown):
            return f"{self.number(name, kind)} (name withheld)"
        return shown


def scan_text(
    text: str, where: str, pats: Patterns, found: dict, hide: bool = False, name: bool = False
) -> None:
    """Search each line of `text`. `name` says it is a file name, which git prints with no slash in
    front, so a home folder at the top of the repo is looked for with one."""
    for line in split_lines(text):
        texts = readings(line)
        is_name, name = name, False  # after a line break, a name is not at the top of the repo
        paths = texts + [f"/{x}" for x in texts if is_name]
        for number, find, _ in pats.words:
            if any(find.search(x) for x in texts):
                found.setdefault(("word", number, False), []).append((where, ""))
        snippet = "\t".join(map(printable, texts[0].strip()[:SNIPPET].split("\t")))
        line_hidden = None  # the same for every match, and slow to work out on a long line
        for kind, pat in pats.shown:
            for match in pats.find(kind, pat, paths if kind == "path" else texts, is_name):
                # Check what is printed too: a term with "^" or "$" can match only the cut text.
                if line_hidden is None:
                    line_hidden = hide or pats.private(line, snippet)
                hidden = line_hidden or pats.private(match)
                # The key holds the match even when it is withheld, so each one gets its own line.
                hit = (where, "" if hidden else snippet)
                found.setdefault((kind, match, hidden), []).append(hit)


class Added:
    """Searches the lines commits add, and reads whole each file that UTF-16 text may be in.

    Git splits lines at a byte, which can be one half of a UTF-16 letter, so no line of such a
    file can be read alone.
    """

    def __init__(self, pats: Patterns, found: dict) -> None:
        self.pats, self.found = pats, found
        # Each path's contents, by ID, and the places that hold them.
        self.versions: dict[str, dict[str, dict[str, None]]] = {}
        self.odd: set[str] = set()
        self.held: dict[str, list[tuple[str, str]]] = {}

    def line(self, line: str, path: str, blob: str, where: str) -> None:
        # A submodule's ID names a commit, not a file.
        if blob.strip("0") and line != f"Subproject commit {blob}":
            self.versions.setdefault(path, {}).setdefault(blob, {})[where] = None
        # A control character, or the mark that starts a UTF-16 file.
        if re.search("[\x00-\x08\x0e-\x1f]|^(\udcff\udcfe|\udcfe\udcff)", line):
            self.odd.add(path)
            # A stray NUL can stand inside a word, and a built program ends each name with one.
            texts = dict.fromkeys(line.replace("\x00", x) for x in ("", " "))
            self.held.setdefault(blob, []).extend((text, where) for text in texts)
        else:
            scan_text(line, where, self.pats, self.found)

    def finish(self, repo: Path) -> int:
        for path in sorted(self.odd):
            for blob, places in self.versions[path].items():
                code, text = run([*GIT, "cat-file", "blob", blob], repo)
                if code:
                    return code
                raw = text.encode("utf-8", "surrogateescape")
                codes = ("utf-16-le", "utf-16-be")
                texts = [raw[i:].decode(c, "replace") for c in codes for i in (0, 1)]
                parts = [(text, place) for text in texts for place in places]
                parts += self.held.pop(blob, [])
                # A term in one reading would show as odd letters in another.
                hide = any(self.pats.private(x) for text, _ in parts for x in split_lines(text))
                for text, place in parts:
                    scan_text(text, place, self.pats, self.found, hide)
        return 0


# Fixed here, because a user's own git settings can change what git shows.
GIT = ["git", "--no-replace-objects"]
LOG = [*GIT, "-c", "log.showRoot=true", "log", "--all"]
LOG += ["--no-color", "--no-show-signature", "--encoding=UTF-8"]
Tags = list[tuple[list[str], str, str]]  # each place it is in, its tagger's address, its text


def read_tag(raw: str) -> tuple[str, tuple[str, str]]:
    """The ID of what a tag points to, then its tagger's address and its text."""
    head, _, message = raw.partition("\n\n")
    field = dict(line.partition(" ")[::2] for line in head.split("\n"))
    if not {"object", "tag"} <= set(field):
        stop("error: this repo has a broken tag, so nothing was checked: see `git fsck`")
    tagger, _, rest = field.get("tagger", "").partition(" <")
    return field["object"], (rest.partition(">")[0], f"{field['tag']}\n{tagger}\n{message}")


def read_refs(repo: Path, pats: Patterns) -> tuple[int, list[tuple[str, str]], Tags]:
    """Each branch and tag name with the kind of thing it leads to, then each tag on the way there.

    A tag can point to another tag, which is published with it. Each tag is read once, and
    goes by the name of every ref that is this tag. If there is none, it goes by its ID and the name
    of every ref that leads to it.
    """
    form = "--format=%(objectname) %(objecttype) %(refname:short)"
    code, out = run([*GIT, "for-each-ref", form], repo)
    rows = [row.split(" ", 2) for row in split_lines(out)[:-1]]
    own: dict[str, list[str]] = {}
    for target, _, name in rows:
        own.setdefault(target, []).append(name)
    refs = []
    tags: dict[str, tuple[list[str], str, str]] = {}
    for target, kind, name in rows:
        while kind == "tag":
            # Git's own formats stop at a NUL in the message, so the tag is read as it is stored.
            bad, raw = run([*GIT, "cat-file", "tag", target], repo)
            if bad:
                return 2, [], []
            tag, (target, (email, text)) = target, read_tag(raw)
            names = own.get(tag, [])
            inside, _, rest = text.partition("\n")
            if inside in names:  # the name of a ref is read by itself
                text = rest
            places = tags.setdefault(tag, ([pats.label(n, "tag") for n in names], email, text))[0]
            if not names:
                places.append(f"tag {tag[:10]} behind {pats.label(name, 'tag')}")
            bad, kind = run([*GIT, "cat-file", "-t", target], repo)
            if bad:
                return 2, [], []
            kind = kind.strip()
        refs.append((name, kind))
    return code, refs, list(tags.values())


def read_kept_tags(repo: Path) -> tuple[int, Tags]:
    """Each signed tag that a commit keeps inside it, as a merge of a signed tag does."""
    code, out = run([*LOG, "-z", "--format=raw"], repo)
    kept: Tags = []
    for commit in filter(None, out.split("\x00")):
        head = commit.partition("\n\n")[0]
        found = re.findall(r"^mergetag (.*(?:\n .*)*)", head, re.M)
        for number, raw in enumerate(found, 1):
            _, (email, text) = read_tag(raw.replace("\n ", "\n"))
            kept.append(([f"tag {number} kept in commit {head.split()[1]}"], email, text))
    return code, kept


def credited(message: str) -> list[str]:
    """Each person's address in the lines of a commit or tag message that name people."""
    found = [email for line in CREDIT.findall(message) for email in ADDRESS.findall(line)]
    return [email for email in found if not SERVICE.search(email)]


def check_emails(repo: Path, allow: set[str], pats: Patterns) -> tuple[int, dict]:
    code, out = run([*LOG, "-z", "--format=%h%n%ae%n%ce%n%B"], repo)
    rcode, refs, tags = read_refs(repo, pats)
    kcode, kept = read_kept_tags(repo)
    if code or rcode or kcode:
        return 2, {}
    found: dict = {}
    places = []
    for text in filter(None, out.split("\x00")):
        commit, author, committer, message = text.split("\n", 3)
        places.append([commit, author, committer, *credited(message)])
    for held, email, text in tags + kept:
        places += [[place, email, *credited(text)] for place in held]
    for where, *emails in places:
        for e in {e.strip("<>") for e in emails}:
            if e and not NOREPLY.search(e) and e.lower() not in allow:
                key = ("email", e.lower(), pats.private(e, e.lower()))
                found.setdefault(key, []).append((where, ""))
    return 0, found


# -c shows a merge's lines that differ from every parent; plain `git log` shows none.
DIFF = ["-c", "--no-renames", "--no-relative", "--ignore-submodules=none"]
PATCH = ["-p", "-U0", "--text", "--no-ext-diff", "--no-textconv", "--submodule=short"]
PATCH += ["--full-index", "--src-prefix=a/", "--dst-prefix=b/"]


def check_history(
    repo: Path, pats: Patterns, exclude: list[str], read: list[str], allow: set[str]
) -> tuple[int, dict]:
    runs = [
        run([*LOG, "-z", "--format=%h%n%ae%n%ce%n%an%n%cn%n%B"], repo),
        # No path in git starts with "/", so a file name never looks like a commit.
        run([*LOG, *DIFF, "-z", "--name-only", "--format=/%h"], repo),
        run([*LOG, *DIFF, *PATCH, "--format=commit %h"], repo),
    ]
    rcode, refs, tags = read_refs(repo, pats)
    kcode, kept = read_kept_tags(repo)
    if rcode or kcode or any(code for code, _ in runs):
        return 2, {}
    messages, names, patch = (out for _, out in runs)
    found: dict = {}

    def scan_signed(emails: list[str], text: str, where: str) -> None:
        # An allowed address may be public, so what it holds may be too.
        for email in emails:
            if email.strip("<>").lower() not in allow:
                scan_text(email, where, pats, found)
        scan_text(text, where, pats, found)

    commits = [m for m in messages.split("\x00") if m]
    for text in commits:
        commit, author, committer, rest = text.split("\n", 3)
        scan_signed([author, committer], rest, f"{commit} message")

    for name in filter(None, names.split("\x00")):
        if name.startswith("/"):
            commit = name[1:]
        else:
            # Git puts a line break before the first name of each commit.
            name = name.removeprefix("\n")
            place = f"{commit} the name of {pats.number(name, 'file')}"
            scan_text(name, place, pats, found, name=True)

    added = Added(pats, found)
    for path, where, blobs in scan_patch(patch, pats, exclude, added):
        texts = []
        for blob in blobs:
            code, text = run([*GIT, "cat-file", "blob", blob], repo) if blob.strip("0") else (0, "")
            if code:
                return 2, {}
            texts.append(text.split("\n"))
        *parents, merged = texts
        old = set().union(*parents)
        for line in merged:
            if line not in old:
                added.line(line, path, blobs[-1], where)
    if added.finish(repo):
        return 2, {}

    for number, (name, _) in enumerate(refs, 1):
        # A number, because the name can be private.
        place = f"the name of ref {number} that `git for-each-ref` lists"
        scan_text(name, place, pats, found)
    for held, email, text in tags + kept:
        for place in held:
            scan_signed([email], text, f"{place} message")
    read += [
        f"{len(commits)} commits: messages, names and addresses of authors and committers, "
        "file names, and added lines (also those typed while merging), as UTF-8, Windows-1252 or "
        "UTF-16 text",
        f"{len(refs)} branch and tag names, and {len(tags + kept)} tag messages with "
        "the name and address of their tagger",
    ]
    return 0, found


def unquote(path: str) -> str:
    """A path as git prints it: in quotes, with escapes, when it has odd characters."""
    if not path.startswith('"'):
        return path
    raw = path[1:-1].encode("utf-8", "surrogateescape")
    return codecs.escape_decode(raw)[0].decode("utf-8", "surrogateescape")


def scan_patch(
    patch: str, pats: Patterns, exclude: list[str], added: Added
) -> list[tuple[str, str, list[str]]]:
    """Search the added lines. Returns the merged files whose lines git does not print.

    Each comes with its path, its place and the IDs of its contents: one for each parent, then
    the result.
    """
    unread: list[tuple[str, str, list[str]]] = []
    blobs: list[str] = []
    in_hunk = skip = False
    commit = path = label = ""
    mark = 1  # how many "+" an added line starts with: one for each parent
    for line in patch.split("\n"):
        # Inside a hunk each line starts with "+", "-", " " or "\\", so none looks like these.
        if line.startswith("commit "):
            commit = line.removeprefix("commit ")
        elif line.startswith("diff --"):
            in_hunk = False
            if line.startswith("diff --combined "):
                path = unquote(line.removeprefix("diff --combined "))
                label = pats.label(path, "file")
                skip = any(fnmatch.fnmatch(path, g) for g in exclude)
        elif line.startswith("index ") and not in_hunk:
            blobs = re.split(r",|\.\.", line.split(" ")[1])
        elif line.startswith("mode ") and not in_hunk:
            # A submodule's ID names a commit, so it counts as no file.
            modes = re.split(r",|\.\.", line.split(" ")[1])
            blobs = ["0" if m == "160000" else b for m, b in zip(modes, blobs, strict=True)]
        elif line == "Binary files differ" and not in_hunk and not skip:
            if blobs[-1].strip("0"):  # if not, the merge leaves no file here
                unread.append((path, f"{commit} {label}", blobs))
        elif line.startswith("@@"):
            in_hunk, mark = True, len(line) - len(line.lstrip("@")) - 1
        elif line.startswith("+++ ") and not in_hunk:
            # Git adds a tab after a name with a space, and quotes a name with odd characters.
            path = unquote(line[4:].removesuffix("\t")).removeprefix("b/")
            label = pats.label(path, "file")
            skip = any(fnmatch.fnmatch(path, g) for g in exclude)
        elif in_hunk and not skip and line.startswith("+" * mark):
            # Only added lines: removed ones were added by an earlier commit.
            added.line(line[mark:], path, blobs[-1], f"{commit} {label}")
    return unread


def check_github(slug: str, pats: Patterns, read: list[str], heads: set[str]) -> tuple[int, dict]:
    """The findings in GitHub text. Adds the last commit of each pull request to `heads`."""
    if not shutil.which("gh"):
        return 2, {}
    found: dict = {}
    counts = []
    for kind, fields in (
        ("pr", "number,title,body,comments,reviews,headRefOid,headRefName"),
        ("issue", "number,title,body,comments"),
    ):
        code, out = run(
            ["gh", kind, "list", "-R", slug, "--state", "all", "--limit", str(LIMIT)]
            + ["--json", fields]
        )
        items = json.loads(out or "[]") if code == 0 else []
        if code != 0 or len(items) >= LIMIT:
            return 2, {}
        counts.append(len(items))
        for item in items:
            where = f"{kind} #{item['number']}"
            if kind == "pr":
                heads.add(item["headRefOid"])
                # GitHub keeps showing this name after the branch is deleted.
                scan_text(item["headRefName"], f"{where} branch name", pats, found)
            scan_text(item.get("title") or "", where, pats, found)
            scan_text(item.get("body") or "", where, pats, found)
            for part in ("comments", "reviews"):
                texts = item.get(part) or []
                if len(texts) >= PAGE:
                    # Unlike `list`, `view` fetches every page.
                    code, out = run(
                        ["gh", kind, "view", str(item["number"]), "-R", slug, "--json", part]
                    )
                    if code != 0:
                        return 2, {}
                    texts = json.loads(out)[part]
                for c in texts:
                    scan_text(c.get("body") or "", where + " comment", pats, found)
    code, out = run(
        ["gh", "api", "--paginate", f"repos/{slug}/pulls/comments?per_page=100"]
        + ["--jq", ".[] | {body, path, diff_hunk, pull_request_url}"]
    )
    if code != 0:
        return 2, {}
    for line in filter(None, out.split("\n")):
        comment = json.loads(line)
        where = f"pr #{comment['pull_request_url'].rpartition('/')[2]}"
        scan_text(comment["body"] or "", f"{where} comment on a line", pats, found)
        # GitHub keeps showing the file name and code after a force-push takes the commit away.
        scan_text(comment["path"], f"{where} file name above a comment", pats, found, name=True)
        code = "\n".join(x[1:] for x in (comment["diff_hunk"] or "").split("\n"))
        scan_text(code, f"{where} code above a comment", pats, found)
    read.append(
        f"{counts[0]} pull requests and {counts[1]} issues: titles, bodies, conversation "
        "comments, review summaries, pull request branch names, and review comments on lines with "
        "the file name and code above them"
    )
    return 0, found


def unread_refs(repo: Path, pats: Patterns) -> list[str]:
    """A line for each ref that leads to no commit, because only commits are read."""
    return [
        f"[ref to a {kind}] NOT CHECKED: look at what {pats.label(name, 'ref')} points to yourself"
        for name, kind in read_refs(repo, pats)[1]
        if kind != "commit"
    ]


def check_pr_commits(repo: Path, heads: set[str]) -> int:
    code, out = run([*GIT, "rev-list", "--all"], repo)
    if code != 0:
        return 2
    return 0 if heads <= set(out.split()) else LACKING


def report(name: str, code: int, found: dict, needs: str | None = None) -> None:
    if code == NOT_REQUESTED:
        print(f"[{name}] NOT CHECKED: not requested (pass {needs})")
        return
    if code == 2:
        print(f"[{name}] NOT CHECKED: the check could not run")
        return
    if code == LACKING:
        print(f"[{name}] NOT CHECKED: this clone lacks some of them. Run this, then scan again:")
        print('  git fetch origin "+refs/pull/*/head:refs/remotes/origin/pull/*"')
        print("  In a clone of a fork, put the main repo's address in place of the first `origin`.")
        return
    if name == PR_COMMITS:
        print(f"[{name}] in this clone, so the checks above read them")
        return
    if not found:
        print(f"[{name}] clean")
        return
    print(f"[{name}] {len(found)} finding(s)")
    for (kind, match, hidden), hits in sorted(found.items()):
        where, text = hits[0]
        others = [w for w in dict.fromkeys(w for w, _ in hits) if w != where]
        more = f" (+{len(others)} more)" if others else ""
        if kind == "word":
            shown = f"the term on line {match} of the --words file"
        else:
            shown = WITHHELD if hidden else repr(match)
        print(f"  {kind}: {shown} at {where}{more}")
        if text:
            print(f"      {text}")
        if others:
            print(f"      also at {', '.join(others)}")


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--repo", default=".", help="repository to scan (default: .)")
    ap.add_argument(
        "--words",
        help="file of private terms, kept OUTSIDE the repo: one per line, or re: and a regex",
    )
    ap.add_argument(
        "--id-prefix",
        action="append",
        default=[],
        metavar="PREFIX",
        help="the letters before the hyphen in a private tracker's IDs, such as ABC for ABC-12; "
        "finds them in any case; repeat for several",
    )
    ap.add_argument(
        "--id-pattern",
        action="append",
        default=[],
        metavar="REGEX",
        help="regex for a private tracker ID of another shape; repeat for several",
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
        "--allow-path",
        action="append",
        default=[],
        metavar="PATH",
        help="a path finding that is not private, as printed but without the quotes, such as a "
        "folder named home in your own source tree; repeat for several",
    )
    ap.add_argument(
        "--exclude-path",
        action="append",
        default=[],
        metavar="GLOB",
        help="skip the contents of files matching GLOB, such as test data; repeat for several",
    )
    ap.add_argument(
        "--github", metavar="OWNER/REPO", help="also scan PR and issue text on GitHub (needs gh)"
    )
    args = ap.parse_args()

    repo = Path(args.repo)
    if not os.path.isdir(repo):  # Path.is_dir() raises when a parent can't be read
        stop(f"--repo is not a folder: {repo}")
    if run(["git", "rev-parse", "--git-dir"], repo)[0] != 0:
        print(f"not a git repository that you can read: {repo}", file=sys.stderr)
        return 2
    if run(["git", "rev-parse", "--is-shallow-repository"], repo)[1].strip() == "true":
        print("this clone is shallow. Run git fetch --unshallow, then scan again", file=sys.stderr)
        return 2
    pats = Patterns(args, repo)

    # A scrub counts as requested only when it has something to search for,
    # so a --words file holding only comments is not a pass either.
    given = {
        "--id-prefix PREFIX": bool(args.id_prefix or args.id_pattern),
        "--words FILE": bool(pats.words),
    }
    allow = {e.lower() for e in args.allow_email}
    results = [("personal email scrub", *check_emails(repo, allow, pats), None)]
    read: list[str] = []
    hcode, hfound = check_history(repo, pats, args.exclude_path, read, allow)
    for name, kind, needs in COMPONENTS:
        if needs and not given[needs]:
            # Nothing to search for, so a clean result would be a false pass.
            results.append((name, NOT_REQUESTED, {}, needs))
            continue
        results.append((name, hcode, {k: v for k, v in hfound.items() if k[0] == kind}, None))
    if args.github:
        heads: set[str] = set()
        code, found = check_github(args.github, pats, read, heads)
        results.append((PR_TEXT, code, found, None))
        results.append((PR_COMMITS, code or check_pr_commits(repo, heads), {}, None))
    else:
        for name in (PR_TEXT, PR_COMMITS):
            results.append((name, NOT_REQUESTED, {}, "--github OWNER/REPO"))

    for name, code, found, needs in results:
        report(name, code, found, needs)
    unread = unread_refs(repo, pats)
    for line in unread:
        print(line)
    print("[secrets] NOT CHECKED by this script: run a full-history secret scanner")
    for what in read:
        print(f"read {what}")
    if args.exclude_path:
        print("read only the names of files matching --exclude-path")
    print("Nothing else was read. Look at the rest yourself.")

    if unread or any(code for _, code, _, _ in results):
        return 2
    return 1 if any(found for _, _, found, _ in results) else 0


if __name__ == "__main__":
    sys.stdout.reconfigure(errors="backslashreplace")  # a Windows pipe can't hold every letter
    sys.exit(main())
