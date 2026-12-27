"""Find private details in a draft: home folder paths, email addresses and the user's own names.

`review.py` runs this on every draft, code blocks included, since a pasted log is where such a
detail hides. A finding gives the line and the kind, never the text, because output gets logged.
The names are in the file PUBLIC_READINESS_WORDS points at, one a line, the same file that
make-public's commit gate reads. It does not look for phone numbers, street addresses or secrets,
or for a name or a tracker ID that is not in that file.

Standard library only.
"""

from __future__ import annotations

import os
import re
import subprocess
import unicodedata
from collections.abc import Sequence
from pathlib import Path

import lint

ENV = "PUBLIC_READINESS_WORDS"
# From here to `PATHS`, the same lines as in make-public's commit_gate.py. A test compares them.
NOREPLY = re.compile(r"(?:\d+\+)?[^@+\s]+@users\.noreply\.github\.com|noreply@github\.com", re.I)
# What may come right before a plain term or a Windows drive: no letter or digit,
# unless it ends a written-out code such as "\n", "\x20", "\u0020" or "%20".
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

# A Windows home as Git Bash, WSL and Cygwin write it, in any case. The lint has this one too.
GIT_BASH = r"(?i)(?<![^\W_])(?<!\.)(?:/mnt|/cygdrive)?/[a-z]/Users/[a-z]"
EMAIL = re.compile(
    # `logo@2x.png` is a picture for a sharper screen, not an address.
    r"(?<![\w.%+\-])[\w.%+\-]+@(?!\dx\.(?:png|jpe?g|gif|webp|avif|svg)\b)"
    r"(?:(?:[^\W_]|-)+\.)+[^\W\d_]{2,}(?![^\W_]|-(?!-))"
)
# Names set aside for examples, so nobody's address: RFC 2606 and RFC 6761.
EXAMPLE = re.compile(r"[@.](?:example(?:\.(?:com|net|org))?|test|invalid|localhost)$", re.I)


PATH = "a home folder path"
LISTED = "a name from your private list"


class GateError(Exception):
    """The file of private terms can't be used."""


def git(*args: str) -> tuple[int, str]:
    found = lint._on_path("git")
    if not found:
        return 1, ""  # Without git, the draft can still be checked.
    p = subprocess.run([found, *args], stdin=subprocess.DEVNULL, capture_output=True)
    return p.returncode, p.stdout.decode("utf-8", "replace")


# The next two functions are the same as in make-public's commit_gate.py. A test compares them.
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


def _is_someones(m: re.Match[str]) -> bool:
    # `git@host:owner/repo` is where a repo is, not someone's address.
    address = m[0].lstrip("_")  # Markdown italics
    remote = address.startswith("git@") and m.string[m.end() : m.end() + 1] in (":", "/")
    return not (remote or NOREPLY.fullmatch(address) or EXAMPLE.search(address))


def _has_email(line: str) -> bool:
    return any(_is_someones(m) for m in EMAIL.finditer(line))


def find(text: str) -> list[tuple[int, str]]:
    """The line and the kind of each private detail, one finding a line for each kind."""
    found = []
    for n, line in enumerate(text.split("\n"), 1):
        if any(re.search(p, line) for p in (*PATHS, GIT_BASH)):
            found.append((n, PATH))
        if _has_email(line):
            found.append((n, "an email address"))
    return found


def listed(text: str, terms: Sequence[tuple[str, re.Pattern[str]]]) -> list[int]:
    """The number of each line that holds a name from the list."""
    found = []
    for n, line in enumerate(unicodedata.normalize("NFC", text).split("\n"), 1):
        # Two spaces, a tab or a no-break space inside a name still show the name.
        forms = {line, " ".join(line.split())}
        if any(pattern.search(form) for _, pattern in terms for form in forms):
            found.append(n)
    return found


def list_is_in(folder: Path) -> bool:
    """Whether the file of private names is somewhere in this folder."""
    name = os.environ.get(ENV, "").strip()
    return bool(name) and Path(name).expanduser().resolve().is_relative_to(folder)
