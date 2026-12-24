"""Find private details in a draft: home folder paths, email addresses and phone numbers.

`review.py` runs this on every draft, code blocks included, since a pasted log is where such a
detail hides. A finding gives the line and the kind, never the text, because output gets logged.
It does not look for names, street addresses, secrets or tracker IDs.

Standard library only.
"""

from __future__ import annotations

import re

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
    r"(?:[A-Za-z0-9\-]+\.)+[A-Za-z]{2,}(?![^\W_]|-)"
)
# Names set aside for examples, so nobody's address: RFC 2606 and RFC 6761.
EXAMPLE = re.compile(r"[@.](?:example(?:\.(?:com|net|org))?|test|invalid|localhost)$", re.I)
# Only shapes that little else has: a country code after "+", or ten digits in the North American
# grouping. A plain run of digits could be any number.
PHONE = re.compile(
    r"(?<![^\W_])(?<![.+\-/=#])(?:"
    r"\+\d{1,3}(?:[ .\-]?\(?\d{1,4}\)?){2,5}"
    r"|(?:1[ .\-])?(?:\(\d{3}\)[ .\-]?\d{3}[ .\-]|\d{3}[.\-]\d{3}[.\-]|\d{3} \d{3}-)\d{4}"
    r")(?!(?!x\d)[^\W_]|-|\.\d)"
)


PATH = "a home folder path"


def _is_someones(m: re.Match[str]) -> bool:
    # `git@host:owner/repo` is where a repo is, not someone's address.
    address = m[0].lstrip("_")  # Markdown italics
    remote = address.startswith("git@") and m.string[m.end() : m.end() + 1] in (":", "/")
    return not (remote or NOREPLY.fullmatch(address) or EXAMPLE.search(address))


def _has_email(line: str) -> bool:
    return any(_is_someones(m) for m in EMAIL.finditer(line))


def _has_phone(line: str) -> bool:
    return any(8 <= sum(c.isdigit() for c in m[0]) <= 15 for m in PHONE.finditer(line))


def find(text: str) -> list[tuple[int, str]]:
    """The line and the kind of each private detail, one finding a line for each kind."""
    found = []
    for n, line in enumerate(text.split("\n"), 1):
        if any(re.search(p, line) for p in (*PATHS, GIT_BASH)):
            found.append((n, PATH))
        if _has_email(line):
            found.append((n, "an email address"))
        if _has_phone(line):
            found.append((n, "a phone number"))
    return found
