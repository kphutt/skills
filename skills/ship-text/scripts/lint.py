"""Run the ship-text Vale style over a draft, a commit message or the lines a commit adds.

    python scripts/lint.py draft.md                   a file, whole
    python scripts/lint.py --stdin < draft.md
    python scripts/lint.py --staged CHANGELOG.md      only the lines the commit adds
    python scripts/lint.py --commit-msg .git/COMMIT_EDITMSG

The rules are in `vale/`, and `references/playbook.md` explains them. This file only picks the
lines Vale reads. Vale gets the whole text with every other line emptied of its words, so line
numbers hold and a line that was not picked can't be flagged. Fenced code is never picked.
A mark that only looks like the start of a comment, code or a heading is sent as a look-alike, so no
rule has to tell them apart.

Vale skips some text on its own, and reports nothing for it. Where that text is prose a reader
would see, this file refuses the input: a Vale control comment, a tag such as `<pre>` or `<style>`,
a comment or tag that never ends, `$$` math that never ends. What is left unread is code, and text
a page doesn't show as prose: whole HTML comments, link titles, `$$` math and footnotes nothing
points to. A few rules read those too, but not the math. Math between single dollar signs is read
as prose, because `"$HOME" and "$PATH"` looks the same. A commit message's lines that start with one
`#`, or with what git's `core.commentChar` says, count as git's notes.

Exit codes:
    0  no finding. Stderr says how many lines were read, so an empty run can't pass for a clean one.
    1  findings, printed as `path:line: rule message`.
    2  could not check: no input, an unreadable file, git or Vale failed, text Vale would skip,
       `core.commentChar` set to `auto`, or a code fence that never closes. Findings win over an
       unclosed fence.

Needs Vale 3.26.0 or later on PATH (https://vale.sh/docs/install). There is no way to skip it.
Standard library only.
"""

from __future__ import annotations

import argparse
import contextlib
import html
import json
import os
import re
import subprocess
import sys
from collections import Counter
from pathlib import Path
from typing import NamedTuple

sys.path.insert(0, str(Path(__file__).resolve().parent))
from fences import Reader  # noqa: E402

CONFIG = Path(__file__).resolve().parent.parent / "vale" / ".vale.ini"
MIN_VALE = (3, 26, 0)
VALE_TIMEOUT = 60  # seconds
# What the two mark rules put before each finding of a list. See `parse`.
LISTED = "\x1e"

# What an unpicked line keeps: its indentation, quote and list markers in any order, and a heading
# marker. A marker with nothing after it ends the line.
_STRUCTURE = re.compile(
    r"(?:[ \t]*(?:>|(?:[-*+]|\d{1,9}[.)])(?=[ \t]|$)))*[ \t]*(?:#{1,6}(?=[ \t]|$))?[ \t]*"
)
# What it gets for its text. Markdown does not read a no-break space as a blank line, so the block
# the line sits in stays open, and the lines after it parse as they did.
PLACEHOLDER = chr(0xA0)
# Vale skips what stands between two dollar signs, so prose such as `"$HOME" and "$PATH"` would be
# lost. It gets this look-alike instead, and never sees a real one.
DOLLAR = chr(0xFF04)
# A `<!--` that opens no comment gets this for its `<`, so that `Counts` can take every other one
# for a comment. So does any other mark that `Counts` would misread where it stands: see
# `mark_look_alikes`.
LOOK_ALIKE = {ord(c): chr(ord(c) + 0xFEE0) for c in "<>#|`"}
# The end of `$$` math: nothing may follow it but a label such as `{#eq-one}`.
_MATH_END = re.compile(r"\$\$[ \t]*(?:\{#[\w:.-]+\}[ \t]*)?")
# Vale takes this for a fence's info string wherever it stands, and drops findings after it.
_LONG_TICKS = re.compile(r"`{3}[^`]")
# The line `git commit -v` writes above the diff, after git's comment mark and a space. Git cuts
# the message at this exact line only.
_SCISSORS = "-" * 24 + " >8 " + "-" * 24
# Each one overrides a git setting or attribute that would drop or shift the added lines.
_DIFF_FLAGS = (
    "-U0",
    "--inter-hunk-context=0",
    "--text",
    "--no-relative",
    "--no-color",
    "--no-ext-diff",
    "--no-textconv",
)
_HUNK = re.compile(r"^@@ -\d+(?:,\d+)? \+(\d+)(?:,\d+)? @@")
# A comment, in any form Vale takes for one, that starts with `vale`: it can switch rules off.
_CONTROL = re.compile(r"<[!/?][\s>!/?-]*vale\s")
# The parts of Markdown text that decide whether a tag is a tag, first match first: an escaped
# character, a code span, a comment, a tag. A raw HTML block has only the last two, and there a tag
# with no end still counts as one. A comment with no end is matched by its opening mark.
_TAG = r"<!--(?:-?>|.*?-->)?|<(?=[A-Za-z/!?])(?:[^<>\"']|\"[^\"]*\"|'[^']*')*>"
_IN_HTML = re.compile(_TAG + "?", re.DOTALL)
_IN_TEXT = re.compile(r"\\.|(?<!`)(`+)(?!`).*?(?<!`)\1(?!`)|" + _TAG, re.DOTALL)
_NOTHING = re.compile("(?!)")
# The tags and classes whose text Vale 3.26.0 skips, beyond `<code>` and its like. The closing
# tag is let through, since the opening one is refused.
_SKIPPED = re.compile(
    r"<(?:pre|script|style|noscript|iframe|data)(?![\w-])"
    r"|<.*\sclass\s*=[^=]*(?<![\w-])(?:code|pre|problematic)(?![\w-])",
    re.IGNORECASE | re.DOTALL,
)


class CannotCheck(Exception):
    """There is no real answer. Exit 2, never 0."""


class Alert(NamedTuple):
    line: int  # 1-based
    check: str  # such as "ShipText.Punctuation"
    message: str  # starts with the rule's ID in the playbook


class Result(NamedTuple):
    alerts: list[Alert]
    read: int  # lines Vale was given
    skipped: int  # picked lines that are code or `$$` math
    fence_left_open: bool


def _on_path(tool: str) -> str | None:
    """`tool` from an absolute PATH folder.

    On Windows, `shutil.which` and a bare name also look in the current folder, and that folder can
    be a checkout of someone else's code.
    """
    name = f"{tool}.exe" if os.name == "nt" else tool
    for folder in os.environ.get("PATH", "").split(os.pathsep):
        path = os.path.join(folder, name)
        if os.path.isabs(folder) and os.path.isfile(path) and os.access(path, os.X_OK):
            return path
    return None


def vale_binary() -> str:
    """Vale from PATH, at a version this style was tested with or later."""
    path = _on_path("vale")
    if not path:
        raise CannotCheck("Vale is not on PATH. Install it: https://vale.sh/docs/install")
    said = _run([path, "--version"]).stdout.decode("utf-8", errors="replace").strip()
    found = re.search(r"(\d+)\.(\d+)\.(\d+)$", said)
    if not found or tuple(map(int, found.groups())) < MIN_VALE:
        need = ".".join(map(str, MIN_VALE))
        raise CannotCheck(f"{path} says {said!r}. This style needs Vale {need} or later.")
    return path


def _run(cmd: list[str], **kwargs) -> subprocess.CompletedProcess:
    try:
        return subprocess.run(cmd, capture_output=True, check=False, **kwargs)
    except (OSError, subprocess.TimeoutExpired) as exc:
        raise CannotCheck(f"could not run {cmd[0]}: {exc}") from exc


def split_lines(text: str) -> list[str]:
    """`text` as its lines, counted the way git and Vale count them. `str.splitlines` also breaks
    on a form feed and a few Unicode marks, which would shift every number after one."""
    lines = [line.removesuffix("\r") for line in text.split("\n")]
    return lines[:-1] if lines[-1] == "" else lines


def blank_outside(lines: list[str], keep: set[int]) -> str:
    """`lines` joined, with the words taken out of each line whose number is not in `keep`.

    The line keeps its Markdown structure. Emptied fully, a list item would turn the indented
    line below it into a code block, which Vale skips.
    """
    out = []
    for n, line in enumerate(lines, 1):
        kept = _STRUCTURE.match(line).group()
        out.append(line if n in keep or kept == line else kept + PLACEHOLDER)
    return "\n".join(out) + "\n"


def _in_math(line: str, quotes: int, column: int) -> bool:
    """Can `line` go on with math that opened at `column`, inside `quotes` blockquotes?"""
    marks = _STRUCTURE.match(line).group().expandtabs(4)
    if marks.replace(">", "").strip():
        return False  # a list item or a heading
    return marks.count(">") == quotes and len(marks) >= column


def display_math(lines: list[str], blocks: list[str]) -> tuple[set[int], dict[int, int]]:
    """The numbers of the lines that are `$$` math, and of the lines math would take by mistake,
    each with the line that opens it: a line starts with `$$`, and nothing ends the math or text
    follows its end. `blocks` says what holds each line, as `Reader.block` does."""
    math, broken = set(), {}
    n = 0
    while n < len(lines):
        start, marks = n, _STRUCTURE.match(lines[n]).group()
        rest = lines[n][len(marks) :]
        n += 1
        if blocks[start] != "text" or "#" in marks or not rest.startswith("$$"):
            continue
        rest = rest.lstrip("$")
        place = marks.count(">"), len(marks.expandtabs(4))
        while not (end := re.search(r"(?<!\\)\$\$", rest)):
            if n == len(lines) or blocks[n] != "text" or not _in_math(lines[n], *place):
                break
            rest = lines[n]
            n += 1
        if end and _MATH_END.fullmatch(rest[end.start() :]):
            math.update(range(start + 1, n + 1))
        else:
            broken.update(dict.fromkeys(range(start + 1, n + 1), start + 1))
    return math, broken


def _hides(text: str, raw_html: bool) -> re.Match | None:
    """The first tag or comment in `text`, one block, that would keep Vale from reading it."""
    for part in (_IN_HTML if raw_html else _IN_TEXT).finditer(text):
        found = part.group()
        if not found.startswith("<") or found.endswith("-->"):
            continue
        if found.startswith("<!--") or (raw_html and not found.endswith(">")):
            return part  # it never ends, so everything after it is lost
        if _SKIPPED.match(html.unescape(found)):
            return part
    return None


def mark_look_alikes(lines: list[str], groups: list[tuple[str, list[int]]]) -> list[str]:
    """`lines` with a look-alike for each mark that `Counts` would take for more than it is.

    That is a `<!--` that opens no comment, a backtick that is no part of a code span, and a mark
    that starts a line of raw HTML or the middle of a paragraph, where it makes no quote, heading
    or table. `groups` is as in `refuse_hidden`.
    """

    def swap(marks: str, text: str) -> str:
        return re.sub(marks, lambda m: m[0].translate(LOOK_ALIKE), text)

    out = list(lines)
    for block, numbers in groups:
        text = "\n".join(lines[n] for n in numbers)
        parts, end = [], 0
        for found in {"html": _IN_HTML, "text": _IN_TEXT}.get(block, _NOTHING).finditer(text):
            if found[0].startswith(("<!--", "`")):
                inside = found[0] if found[0][0] == "<" else swap("<(?=!--)", found[0])
                parts += [swap("`|<(?=!--)", text[end : found.start()]), inside]
                end = found.end()
        text = "".join(parts) + swap("`|<(?=!--)", text[end:])
        if ">" not in _STRUCTURE.match(text).group():
            text = swap(r"(?<=\n)[ \t]*" + ("[>#|]" if block == "html" else "[>#]"), text)
        for n, line in zip(numbers, text.split("\n"), strict=True):
            out[n] = line
    return out


def refuse_hidden(lines: list[str], groups: list[tuple[str, list[int]]], name: str) -> None:
    """CannotCheck when something in `lines`, as Vale gets them, would make it skip prose.

    `groups` has each paragraph, raw HTML block or other line: what holds it, as `Reader.block`
    says it, and the indexes of its lines. A group is looked at whole, since a tag or code span can
    wrap. Plain text is also looked at line by line, so a stray backtick in one line can't pair with
    one in the next and pass a tag off as code. The price is that a code span which wraps next to a
    tag's name is refused too.
    """

    def refuse(n: int, found: str) -> None:
        shown = " ".join(found.split())[:40]
        raise CannotCheck(
            f"{name}:{n}: `{shown}` can hide text from the rules. Take it out, or show it in a "
            "fenced code block"
        )

    # Vale reads character references in a comment, so they are resolved first.
    plain = "\n".join(html.unescape(line).replace("\n", " ") for line in lines)
    if control := _CONTROL.search(plain):
        n = plain.count("\n", 0, control.start()) + 1
        refuse(n, plain[control.start() :].split(">")[0] + ">")
    for block, numbers in groups:
        if block not in ("html", "text"):
            continue
        pieces = [(numbers[0], "\n".join(lines[n] for n in numbers))]
        if block == "text":
            pieces += [(n, lines[n]) for n in numbers]
        for first, text in pieces:
            if found := _hides(text, block == "html"):
                refuse(first + text.count("\n", 0, found.start()) + 1, found.group())


def parse(stdout: str) -> list[Alert]:
    """Vale's JSON for one text. Any other shape is CannotCheck."""
    try:
        data = json.loads(stdout)
        if not isinstance(data, dict) or len(data) > 1:
            raise ValueError("not one text's alerts")
        alerts = [
            Alert(int(a["Line"]), str(a["Check"]), str(a["Message"]))
            for found in data.values()
            for a in found
        ]
    except (ValueError, KeyError, TypeError) as exc:
        raise CannotCheck(f"Vale's output can't be read ({exc}): {stdout[:200]!r}") from exc
    # `Punctuation` and `Exclamation` also list their findings, in an alert Vale can't drop. What
    # is listed and was not placed is reported at the list's line.
    placed = [a for a in alerts if not a.message.startswith(LISTED)]
    left = Counter((a.check, a.message) for a in placed)
    for a in alerts:
        if a.message.startswith(LISTED):
            for message in a.message.split(LISTED)[1:]:
                if left[a.check, message]:
                    left[a.check, message] -= 1
                else:
                    placed.append(Alert(a.line, a.check, message))
    return sorted(placed)


def run_vale(lines: list[str], keep: set[int]) -> list[Alert]:
    binary = vale_binary()
    if not keep:
        return []
    # Vale also takes settings from VALE_ variables, which could point it at other styles.
    env = {k: v for k, v in os.environ.items() if not k.upper().startswith("VALE_")}
    proc = _run(
        [
            binary,
            "--no-global",
            f"--config={CONFIG.as_posix()}",
            "--ext=.md",
            "--output=JSON",
            "--no-wrap",
        ],
        input=blank_outside(lines, keep).replace("$", DOLLAR).encode("utf-8"),
        env=env,
        timeout=VALE_TIMEOUT,
    )
    stdout = proc.stdout.decode("utf-8", errors="replace").replace(DOLLAR, "$")
    stdout = stdout.translate({ord(v): chr(k) for k, v in LOOK_ALIKE.items()})
    if proc.returncode not in (0, 1):
        said = proc.stderr.decode("utf-8", errors="replace").strip() or stdout.strip()
        raise CannotCheck(f"Vale exited {proc.returncode}: {said[:400]}")
    alerts = parse(stdout)
    if proc.returncode == 1 and not alerts:
        raise CannotCheck("Vale exited 1 but reported nothing")
    return alerts


def lint_text(text: str, picked: set[int] | None = None, name: str = "<text>") -> Result:
    """Check `text`, or only its lines numbered in `picked`. Fences are read over all of it, since
    a line outside `picked` can open one. `name` is what a refusal calls the text."""
    lines = split_lines(text)
    if lines and lines[0].rstrip(" \t") in ("---", "+++"):
        lines[0] = "***"  # still a rule across the page, and Vale skips no front matter
    if picked is None:
        picked = set(range(1, len(lines) + 1))
    reader = Reader()
    prose, blocks, groups = set(), [], []
    for n, line in enumerate(lines, 1):
        if "\r" in line:
            raise CannotCheck(f"{name}:{n}: a carriage return inside a line, which ends it in Vale")
        kind = reader.feed(line)[0]
        if kind == "prose":
            prose.add(n)
        if reader.too_deep:
            raise CannotCheck(f"{name}:{n}: too many quotes and lists inside each other to read")
        blocks.append(reader.block if kind == "prose" else kind)
        if reader.goes_on or blocks[-2:] == ["html", "html"]:
            groups[-1][1].append(n - 1)
        else:
            groups.append((blocks[-1], [n - 1]))
    math, broken = display_math(lines, blocks)
    if found := picked & broken.keys():
        raise CannotCheck(
            f"{name}:{broken[min(found)]}: `$$` opens math here, and nothing ends it or text "
            "follows its end. Put the `$$` in inline code, or end the math on a line of its own"
        )
    keep = (picked & prose) - math
    for n in sorted(keep):
        if _LONG_TICKS.search(lines[n - 1]):
            raise CannotCheck(
                f"{name}:{n}: Vale drops findings after three backticks inside a line. "
                "Use one or two"
            )
    sent = blank_outside(lines, keep).split("\n")[:-1]
    # Vale skips code, so a picked line of text must not turn into code once the rest is emptied.
    again = Reader()
    for n, line in enumerate(sent, 1):
        code = again.feed(line)[0] != "prose" or again.block == "indented"
        if code and n in keep and blocks[n - 1] != "indented":
            raise CannotCheck(
                f"{name}:{n}: reads as code without the lines around it. Check the whole file"
            )
    refuse_hidden(sent, groups, name)
    # Vale still gets indented code, for the rules that read code. The rest of them skip it.
    read = sum(blocks[n - 1] != "indented" for n in keep)
    alerts = run_vale(mark_look_alikes(sent, groups), keep)
    return Result(alerts, read, len(picked) - read, reader.open)


def _decode(data: bytes, name: str) -> str:
    try:
        # A byte order mark left in would hide a fence on the first line.
        return data.decode("utf-8-sig")
    except UnicodeDecodeError as exc:
        raise CannotCheck(f"{name} is not UTF-8: {exc}") from exc


def read_file(path: str) -> str:
    try:
        return _decode(Path(path).read_bytes(), path)
    except OSError as exc:
        raise CannotCheck(f"can't read {path}: {exc}") from exc


def _checked(proc: subprocess.CompletedProcess, path: str, command: str) -> str:
    if proc.returncode != 0:
        said = proc.stderr.decode("utf-8", errors="replace").strip()
        raise CannotCheck(f"{path}: git {command} failed: {said}")
    return _decode(proc.stdout, path)


def _git_binary(path: str) -> str:
    if found := _on_path("git"):
        return found
    raise CannotCheck(f"{path}: git is not on PATH")


def _git(path: str, *args: str) -> str:
    # Without the option, git reads a path as a pattern: `[id].md` also means `i.md`.
    return _checked(_run([_git_binary(path), "--literal-pathspecs", *args]), path, args[0])


def comment_mark(path: str) -> str:
    """What git starts its own lines in a commit message with: `#`, unless a setting changes it."""
    proc = _run(
        [_git_binary(path), "config", "-z", "--get-regexp", r"^core\.comment(char|string)$"]
    )
    if proc.returncode == 1:
        return "#"  # not set
    said = _checked(proc, path, "config")
    mark = said.split("\0")[-2].partition("\n")[2]  # the two names are one setting, last one wins
    if mark.lower() in ("", "auto"):
        raise CannotCheck(
            f"{path}: git's core.commentChar is {mark!r}, which doesn't say what git's own lines "
            "start with. Set it to one mark, such as `#`"
        )
    return mark


def commit_message(text: str, mark: str = "#") -> tuple[str, set[int]]:
    """The message without the diff `git commit -v` puts under it, and the numbers of the author's
    own lines, trailers included, without git's notes. Those start with one `mark`. A line with two
    or more is taken for the author's, since `##` is a heading. The diff goes first, so a code
    fence in it is not taken for one in the message."""
    lines = split_lines(text)
    if f"{mark} {_SCISSORS}" in lines:
        lines = lines[: lines.index(f"{mark} {_SCISSORS}")]
    picked = {
        n
        for n, line in enumerate(lines, 1)
        if not line.startswith(mark) or line.startswith(mark * 2)
    }
    return "\n".join([*lines, ""]), picked


def staged(path: str) -> tuple[str, set[int]]:
    """The staged content of `path`, and the numbers of the lines the commit adds to it."""
    try:
        here = Path(os.path.relpath(path)).as_posix()
    except ValueError as error:  # another drive on Windows, or no path at all
        raise CannotCheck(f"{path}: {error}") from None
    whole = _git(path, "cat-file", "blob", f":./{here}")
    diff = _git(path, "diff", "--cached", *_DIFF_FLAGS, "--", here)
    added, in_hunk = set(), False
    for line in diff.split("\n"):
        if hunk := _HUNK.match(line):
            n, in_hunk = int(hunk.group(1)), True
        elif in_hunk and line.startswith("+"):
            added.add(n)
            n += 1
        elif in_hunk and not line.startswith(("-", "\\")):
            n += 1  # a line of context, which GIT_DIFF_OPTS can ask for over -U0
    return whole, added


def inputs(args: argparse.Namespace):
    """Each input as (name, its whole text, the line numbers to check or None for all)."""
    if args.stdin:
        yield "<stdin>", _decode(sys.stdin.buffer.read(), "<stdin>"), None
    for path in args.paths:
        if args.staged:
            yield (path, *staged(path))
        else:
            text = read_file(path)
            message = args.commit_msg and commit_message(text, comment_mark(path))
            yield (path, *(message or (text, None)))


def main(argv: list[str] | None = None) -> int:
    # A finding can quote a character this console can't print.
    for stream in (sys.stdout, sys.stderr):
        with contextlib.suppress(AttributeError, ValueError):
            stream.reconfigure(errors="replace")
    parser = argparse.ArgumentParser(description="Check text against the ship-text Vale style.")
    parser.add_argument("paths", nargs="*", help="files to check")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--staged", action="store_true", help="only the lines the commit adds")
    mode.add_argument("--commit-msg", action="store_true", help="each path is a commit message")
    mode.add_argument("--stdin", action="store_true", help="read the text from stdin")
    args = parser.parse_args(argv)
    try:
        if args.stdin == bool(args.paths):
            raise CannotCheck("give either file paths or --stdin")
        results = [(name, lint_text(text, picked, name)) for name, text, picked in inputs(args)]
    except CannotCheck as exc:
        print(f"CANNOT CHECK: {exc}", file=sys.stderr)
        return 2
    for name, result in results:
        for alert in result.alerts:
            print(f"{name}:{alert.line}: {alert.check} {alert.message}")
        print(
            f"{name}: read {result.read} line(s), skipped {result.skipped} as code or math",
            file=sys.stderr,
        )
        if result.fence_left_open:
            print(
                f"CANNOT CHECK: {name} opens a code fence that never closes, so nothing after it "
                "was read",
                file=sys.stderr,
            )
    if any(result.alerts for _, result in results):
        return 1
    return 2 if any(result.fence_left_open for _, result in results) else 0


if __name__ == "__main__":
    sys.exit(main())
