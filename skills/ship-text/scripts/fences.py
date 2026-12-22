"""Says which lines of a Markdown text are fenced code.

The fence rule, from CommonMark 0.31.2 (https://spec.commonmark.org/0.31.2/#fenced-code-blocks):

  - An opening fence is 3 or more backticks or 3 or more tildes, after at most 3 spaces of
    indentation. 4 columns (a tab counts to the next multiple of 4) make it indented code. The
    rest of the line is the info string; in a backtick fence it may hold no backtick, or the
    line is inline code, not a fence.
  - A closing fence uses the opening character, is at least as long, has at most 3 spaces of
    indentation, and only spaces or tabs after it. Any other line inside the fence is code.
  - A fence that never closes runs to the end of the text, or to the end of the blockquote or
    list item it sits in.

Indentation counts from the content of the container a line sits in, so `Reader` also tracks the
two containers that move it: blockquotes and list items (spec sections 5.1 and 5.2), with
paragraph continuation lines. A fence in a list item indented 4 or more columns is a fence, as
GitHub renders it.

Limit, stated once: raw HTML blocks (section 4.6) are not read, so a fence-shaped line inside
`<pre>`, an HTML comment, or directly under a `<details>` line with no blank line between reads
as a fence here, while GitHub shows it as HTML. A link reference definition reads as paragraph
text, and a setext heading only as the end of its paragraph. Containers nest at most MAX_DEPTH
deep, so a bounded cost per line is never a minute spent on one hostile comment.

Standard library only.
"""

from __future__ import annotations

import re

_FENCE = re.compile(r"(`{3,}|~{3,})(.*)$")
_BULLET = re.compile(r"[-+*](?=[ \t]|$)")
_ORDERED = re.compile(r"(\d{1,9})[.)](?=[ \t]|$)")
_THEMATIC = re.compile(r"([-*_])(?:[ \t]*\1){2,}[ \t]*$")
_ATX = re.compile(r"#{1,6}(?:[ \t]|$)")
_SETEXT = re.compile(r"(?:=+|-+)[ \t]*$")
# No more containers open past this depth; the rest of such a line reads as paragraph text.
# Every open container re-reads the line, so without a cap one 64 KB comment line of nested list
# markers takes over a minute to read.
MAX_DEPTH = 100


def _expand(s: str, col: int) -> str:
    """`s` with the run of spaces and tabs it starts with turned into spaces, where `s` starts at
    column `col`. A tab moves to the next multiple of 4, as CommonMark counts it."""
    i, c = 0, col
    while i < len(s) and s[i] in " \t":
        c = c + 4 - c % 4 if s[i] == "\t" else c + 1
        i += 1
    return " " * (c - col) + s[i:]


def _indent(s: str) -> int:
    return len(s) - len(s.lstrip(" "))


def _blank(s: str) -> bool:
    return not s.strip(" \t")


def opener(text: str) -> tuple[str, str] | None:
    """(the run of fence characters, the info string) when `text`, already past its
    indentation, opens a fence. None otherwise."""
    m = _FENCE.match(text)
    if not m or (m.group(1)[0] == "`" and "`" in m.group(2)):
        return None
    return m.group(1), m.group(2).strip(" \t")


def closes(text: str, fence: str) -> bool:
    """True when `text`, already past its indentation, closes a fence opened by `fence`."""
    m = _FENCE.match(text)
    return (
        bool(m)
        and m.group(1)[0] == fence[0]
        and len(m.group(1)) >= len(fence)
        and _blank(m.group(2))
    )


def _quote(s: str, col: int) -> tuple[str, int] | None:
    """(the rest, its column) after the blockquote marker `s` starts with, at column `col`, with
    the one optional space after it. None when `s` does not start with one."""
    s = _expand(s, col)
    ind = _indent(s)
    if ind > 3 or s[ind : ind + 1] != ">":
        return None
    s, col = _expand(s[ind + 1 :], col + ind + 1), col + ind + 1
    if s.startswith(" "):
        s, col = s[1:], col + 1
    return s, col


def _item(text: str, para: bool) -> re.Match | None:
    """The list marker `text` starts with, when it starts a list item here. A thematic break wins
    over a bullet, and an item interrupts a paragraph only with content and, ordered, from 1."""
    if _THEMATIC.match(text):
        return None
    m = _BULLET.match(text) or _ORDERED.match(text)
    if m and para and (_blank(text[m.end() :]) or (m.re is _ORDERED and int(m.group(1)) != 1)):
        return None
    return m


class Reader:
    """Feed it a text's lines in order; `feed` says what each one is.

    `feed(line)` returns (kind, info). `kind` is "open" or "close" for a fence line, "code" for
    a line inside a fence, and "prose" for anything else. `info` is an opening fence's info
    string, "" otherwise. `open` is True while a fence is open, so after the last line it says a
    fence never closed.
    """

    def __init__(self) -> None:
        self._containers: list[list] = []  # ["quote"], or ["item", width, fresh]
        self._fence: str | None = None
        self._fence_depth = 0
        self._para = False  # a paragraph is open in the innermost container

    @property
    def open(self) -> bool:
        return self._fence is not None

    def _starts_block(self, s: str, col: int) -> bool:
        """Would the rest of a line, at column `col`, start a block of its own? Asked only when a
        container did not continue, so the paragraph is not the innermost open block and a list
        item needs neither content nor a 1 to start (cmark's `blocks.c` checks the paragraph
        rule against the innermost matched block)."""
        s = _expand(s, col)
        ind = _indent(s)
        if ind >= 4:
            return False
        t = s[ind:]
        return (
            t.startswith(">")
            or opener(t) is not None
            or bool(_ATX.match(t))
            or bool(_THEMATIC.match(t))
            or _item(t, False) is not None
        )

    def feed(self, line: str) -> tuple[str, str]:
        s, col, matched = line, 0, 0
        for box in self._containers:
            if box[0] == "quote":
                after = _quote(s, col)
                if after is None:
                    break
                s, col = after
            elif _blank(s):
                if box[2]:
                    break  # an item can begin with at most one blank line
            else:
                s = _expand(s, col)
                if _indent(s) < box[1]:
                    break
                s, col = s[box[1] :], col + box[1]
                box[2] = False
            matched += 1

        if self._fence is not None:
            if matched >= self._fence_depth:
                s = _expand(s, col)
                if _indent(s) <= 3 and closes(s[_indent(s) :], self._fence):
                    self._fence = None
                    return "close", ""
                return "code", ""
            self._fence = None  # its blockquote or list item ended, and the fence with it

        if matched < len(self._containers):
            if self._para and not _blank(s) and not self._starts_block(s, col):
                return "prose", ""  # a paragraph continuation line keeps every container open
            del self._containers[matched:]
            self._para = False

        while len(self._containers) < MAX_DEPTH:  # open new containers
            s = _expand(s, col)
            ind = _indent(s)
            if ind > 3:
                break
            after = _quote(s, col)
            if after is not None:
                s, col = after
                self._containers.append(["quote"])
                self._para = False
                continue
            t = s[ind:]
            m = _item(t, self._para)
            if m is None:
                break
            start, col = col, col + ind + m.end()
            rest = _expand(t[m.end() :], col)
            gap = _indent(rest)
            if _blank(rest):
                s, width, fresh = "", 1, True
            elif gap > 4:
                s, width, fresh = rest[1:], 1, False  # the content starts with indented code
            else:
                s, width, fresh = rest[gap:], gap, False
            col += width
            self._containers.append(["item", col - start, fresh])
            self._para = False

        if _blank(s):
            self._para = False
            return "prose", ""
        s = _expand(s, col)
        ind = _indent(s)
        if ind > 3:
            return "prose", ""  # paragraph continuation, or indented code: no fence either way
        t = s[ind:]
        found = opener(t)
        if found:
            self._fence, self._fence_depth, self._para = found[0], len(self._containers), False
            return "open", found[1]
        if _ATX.match(t) or _THEMATIC.match(t) or (self._para and _SETEXT.match(t)):
            self._para = False
        else:
            self._para = True
        return "prose", ""
