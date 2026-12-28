#!/usr/bin/env python
"""Refuse a commit that would add something that must not go public.

This is the make-public kit's Commit gate. It scans only what the new commit
adds, never all of history, so a finding already in history does not block
every later commit. public_readiness.py covers history.

  staged         the staged changes, their file names, and the author and
                 committer (address and name)
  message FILE   every line of the commit message in FILE (the commit-msg
                 hook passes it, before git's cleanup), and the author and
                 committer again, since by then git knows an --author or
                 amended author

It looks for private local paths, addresses that are not GitHub noreply
addresses, and the private terms. It does not look for secrets; run a secret
scanner beside it, such as `gitleaks git --pre-commit --staged`.

Added content it cannot read as text is a finding, never a silent pass: a
UTF-16 file (with a byte order mark) is decoded and scanned, and any other
file whose added lines hold NUL bytes is reported as not scanned. So is a file
with a Git LFS filter, whose content goes to the LFS store, not into the diff.
A line, message or file name that is not valid UTF-8 is scanned as UTF-8 and
again as cp1252.

A file name such as `home/NAME/x`, at the top of the repository, is not taken for
a home folder: some projects keep an app in a `home` folder there, and this gate
has no option to let one through. public_readiness.py reports it.

The private terms file is named by the PUBLIC_READINESS_WORDS environment
variable and must live outside the repository. One term per line. A line whose
first character is `#` is a comment; a `#` after a term is an error, so a
comment can never quietly become part of a term. Plain terms ignore case, and
are not found inside a longer word. An end that is a mark, such as the `@` in
`@a.example`, can touch a letter. A line that starts with `re:` is a
case-sensitive regular expression, for example a private tracker's ID pattern:
`re:\\b(?:ABC|XYZ)-\\d+\\b`. A pattern that matches empty text is an
error. The file is read as UTF-8, with or without a byte order mark.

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

import codecs
import os
import re
import subprocess
import sys
import unicodedata
from pathlib import Path

ENV = "PUBLIC_READINESS_WORDS"
UNSET_NOTICE = f"private terms not checked: {ENV} unset"
NOREPLY = re.compile(r"(?:\d+\+)?[^@+\s]+@users\.noreply\.github\.com|noreply@github\.com", re.I)
# What may come right before a plain term or a Windows drive: no letter or digit,
# unless it ends a written-out code such as "\n", "\x20", "\u0020" or "%20".
# public_readiness.py has the same lines.
START = (
    r"(?i:(?<![^\W_])|(?<=\\[abfnrtv])|(?<=\\x[0-9a-f]{2})|(?<=\\u[0-9a-f]{4})"
    r"|(?<=\\U[0-9a-f]{8})|(?<=%[0-9a-f]{2}))"
)
# A name in a home path: letters of any alphabet, and an accent stored on its own.
NAME = r"[\w.\-\u0300-\u036f]"
# The home folder of a CI runner, which is not private. A full stop can come after it.
RUNNER = rf"runner(?:/|\.*(?!/|{NAME}))"
PATHS = [
    # Windows homes, any case. With a "/" after the drive, "https://users/x" looks much the same.
    rf"(?i)(?=[A-Z]:)(?:(?=.:\\)|{START})[A-Z]:[\\/]+Users[\\/]+[^\\/\s\"'`<>]+",
    rf"/Users/{NAME}+",  # macOS home folders
    rf"/home/(?!{RUNNER}){NAME}+",  # Linux homes, CI runner excluded
]
HUNK = re.compile(r"^@@ -\d+(?:,\d+)? \+(\d+)(?:,\d+)? @@")
UTF16_BOMS = (b"\xff\xfe", b"\xfe\xff")
UTF32_BOMS = (b"\xff\xfe\x00\x00", b"\x00\x00\xfe\xff")
WITHHELD = "a file (name withheld)"
# Pin every diff option a user's config could change, so the output always has
# the shape the parser expects and shows the real added bytes.
DIFF = [
    "diff", "--cached", "--no-color", "--no-ext-diff", "--no-textconv", "--text",
    "--src-prefix=a/", "--dst-prefix=b/", "--unified=0", "--no-renames",
]  # fmt: skip


class GateError(Exception):
    """The gate could not run. Exit 2."""


def git_bytes(*args: str, data: bytes | None = None) -> tuple[int, bytes]:
    try:
        p = subprocess.run(
            ["git", *args],
            input=data,
            stdin=None if data is not None else subprocess.DEVNULL,
            capture_output=True,
        )
    except OSError:
        raise GateError("could not run git") from None
    return p.returncode, p.stdout


def git(*args: str) -> tuple[int, str]:
    # Decode by hand and never translate newlines: a lone carriage return
    # inside an added line must stay inside that line.
    code, out = git_bytes(*args)
    return code, out.decode("utf-8", "replace")


def term_pattern(term: str) -> re.Pattern[str]:
    """Finds the plain term in any case, but not inside a longer word.

    An end of the term that is not a letter or a digit, such as the "@" in "@a.example", can
    stand right beside one. Between two of its words, spaces, hyphens and underscores count as
    the same, because a branch or a file name can't hold a space.
    """
    words = re.split(r"(?<=[^\s_-])[\s_-]+(?=[^\s_-])", term)
    text = r"[\s_-]+".join(map(re.escape, words))
    start = START if term[0].isalnum() else ""
    end = r"(?![^\W_])" if term[-1].isalnum() else ""
    # The term is looked for first: trying each start before it takes several times as long.
    return re.compile(rf"(?={text}{end}){start}{text}", re.I)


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
        text = "\0"
    except (OSError, ValueError, RuntimeError):
        raise GateError(f"the file {ENV} names cannot be read") from None
    # Without a byte order mark, UTF-16 can pass as UTF-8 with these characters between the letters.
    if re.search(r"[\0-\x08\x0e-\x1f\x7f-\x84\x86-\x9f]", text):
        raise GateError(f"the file {ENV} names is not UTF-8. Save it as UTF-8")
    pats = []
    for number, line in enumerate(text.splitlines(), 1):
        term = unicodedata.normalize("NFC", line.strip())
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
            pat = term_pattern(term)
        pats.append(("term", pat))
    if not pats:
        raise GateError(f"the file {ENV} names holds no terms")
    return pats


def decodings(raw: bytes) -> list[str]:
    """The texts to scan for raw bytes: UTF-8, plus cp1252 when UTF-8 fails."""
    try:
        return [raw.decode("utf-8")]
    except UnicodeDecodeError:
        return [raw.decode("utf-8", "replace"), raw.decode("cp1252", "replace")]


def matches(text: str | bytes, pats) -> list[str]:
    texts = decodings(text) if isinstance(text, bytes) else [text]
    # An accented letter can be stored as one character or as two, so join each pair as well.
    texts += [unicodedata.normalize("NFC", t) for t in texts]
    return [kind for kind, pat in pats if any(pat.search(t) for t in texts)]


def scan(line: str | bytes, where: str, pats, found: list[str]) -> None:
    found.extend(f"{kind} at {where}" for kind in matches(line, pats))


def check_ident(pats, found: list[str]) -> None:
    for var in ("GIT_AUTHOR_IDENT", "GIT_COMMITTER_IDENT"):
        code, ident = git_bytes("var", var)
        m = re.match(rb"(.*?)\s*<([^>]*)>", ident)
        if code != 0 or not m:
            raise GateError(f"could not read {var}")
        if not NOREPLY.fullmatch(m.group(2).decode("utf-8", "replace")):
            found.append(f"email: {var} is not a GitHub noreply address")
        scan(m.group(1), f"{var} name", pats, found)


def file_labels(pats, found: list[str]) -> dict[bytes, str]:
    """Scan each staged file name; return the label to print for each one."""
    code, out = git_bytes(
        "diff", "--cached", "--name-only", "-z", "--no-renames", "--diff-filter=d"
    )
    if code != 0:
        raise GateError("could not read the staged file names")
    labels = {}
    for n, name in enumerate(filter(None, out.split(b"\0")), 1):
        kinds = matches(name, pats)
        labels[name] = f"file #{n} (name withheld)" if kinds else name.decode("utf-8", "replace")
        found.extend(f"{kind} in the name of {labels[name]}" for kind in kinds)
    check_filters(labels, found)
    return labels


def check_filters(labels: dict[bytes, str], found: list[str]) -> None:
    """Report each staged file whose content Git LFS keeps out of the diff."""
    if not labels:
        return
    code, out = git_bytes(
        "check-attr", "--cached", "-z", "--stdin", "filter", data=b"\0".join(labels) + b"\0"
    )
    if code != 0:
        raise GateError("could not read the staged files' filter attributes")
    fields = out.split(b"\0")
    for i in range(0, len(fields) - 2, 3):
        name, _, value = fields[i : i + 3]
        if value == b"lfs":
            found.append(f"filtered content not scanned at {labels.get(name, WITHHELD)}")


LFS_POINTER = b"version https://git-lfs.github.com/spec/v1\n"


def check_pointers(labels: dict[bytes, str], found: list[str]) -> None:
    """Report each staged blob that is an LFS pointer, whatever the attributes say."""
    for name, label in labels.items():
        code, blob = git_bytes("cat-file", "--batch", data=b":" + name + b"\n")
        _, _, blob = blob.partition(b"\n")
        if code == 0 and blob.startswith(LFS_POINTER):
            msg = f"filtered content not scanned at {label}"
            if msg not in found:
                found.append(msg)


def header_name(field: bytes) -> bytes:
    """The file name from a "+++ " header field, C-quoting undone."""
    if field.startswith(b'"') and field.endswith(b'"'):
        field = codecs.escape_decode(field[1:-1])[0]
    return field[2:] if field.startswith(b"b/") else field


def scan_utf16(name: bytes, label: str, pats, found: list[str]) -> bool:
    """Scan a staged UTF-16 file whole. False when the blob is not UTF-16."""
    code, blob = git_bytes("cat-file", "--batch", data=b":" + name + b"\n")
    header, _, blob = blob.partition(b"\n")
    if code != 0 or header.endswith(b" missing"):
        return False
    blob = blob[: int(header.rsplit(b" ", 1)[-1])]
    if blob.startswith(UTF32_BOMS) or not blob.startswith(UTF16_BOMS):
        return False
    try:
        text = blob.decode("utf-16")
    except UnicodeDecodeError:
        return False
    if "\0" in text:
        # Real UTF-16 text holds no NUL characters; this is something else.
        return False
    for number, line in enumerate(text.split("\n"), 1):
        scan(line, f"{label}:{number}", pats, found)
    # Bytes that only look like UTF-16 (a misaligned BOM, say) decode to other
    # characters. So also scan the bytes with their NULs taken out, and report
    # anything that the decoded text did not show.
    seen = set(matches(text, pats))
    for kind in matches(blob.replace(b"\0", b""), pats):
        if kind not in seen:
            found.append(f"{kind} in content not readable as UTF-16 at {label}")
    return True


def check_staged(pats) -> list[str]:
    found: list[str] = []
    labels = file_labels(pats, found)
    check_pointers(labels, found)
    code, diff = git_bytes("-c", "core.quotePath=false", *DIFF)
    if code != 0:
        raise GateError("could not read the staged changes")
    name, label, number, in_hunk, skip = b"", WITHHELD, 0, False, False
    # Work on raw bytes and split only on newlines, so a lone carriage return or
    # a byte that is not UTF-8 stays inside its line.
    for line in diff.split(b"\n"):
        # A file's header runs from "diff --git" to its first hunk. Inside a hunk
        # every line starting "+" is added content, even one that reads "+++ x".
        if line.startswith(b"diff --git "):
            name, label, in_hunk, skip = b"", WITHHELD, False, False
        elif not in_hunk and line.startswith(b"+++ "):
            # Git ends a name holding a space with a tab, so the name ends there.
            name = header_name(line[4:].rstrip(b"\t"))
            # A name the list does not know is never printed.
            label = labels.get(name, WITHHELD)
        elif m := HUNK.match(line.decode("ascii", "replace")):
            number, in_hunk = int(m.group(1)), True
        elif in_hunk and line.startswith(b"+") and not skip:
            if b"\0" in line:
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
        raw = Path(file).read_bytes()
    except OSError:
        raise GateError("could not read the commit message file") from None
    found: list[str] = []
    # Every line is scanned, comments and anything below a cut line included:
    # the hook runs before git's cleanup, and with -m, -F or --cleanup=verbatim
    # git keeps those lines in the commit.
    raw = raw.removeprefix(codecs.BOM_UTF8)
    for number, line in enumerate(re.split(rb"\r\n|\n|\r", raw), 1):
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
