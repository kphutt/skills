"""Check every backlog in a repo that keeps more than one. Exit 0 clean, 1 on a finding, 2 on error.

Usage: check_all_backlogs.py <project> [root] [--merged] [--due] [--today DATE]
           [-- CHECK_BACKLOG_OPTIONS...]

`<project>` is the root project: its notes file, `<project>-notes.md` in `[root]`, holds the
prefix registry, a `## Prefix registry` section with one table:

    | Project | Prefix | Backlog |
    |---|---|---|
    | repo | RP | [repo-backlog.md](repo-backlog.md) |
    | tool | TL | [tools/tool/tool-backlog.md](tools/tool/tool-backlog.md) |

Each Backlog cell is one link whose text and target are the same repo-relative path, with `/`
separators, ending in `<Project>-backlog.md`. The root project's row points at
`<project>-backlog.md` in `[root]` itself.

An optional `## Backlog templates` section lists, in a one-column `| Template |` table of the same
links, files that are named like a backlog but are templates a kit ships, not boards. A template
must sit under an `assets/` folder. A real board under `assets/` can still be listed there to skip
its check; the script can't tell, so review catches it.

The script walks `[root]`, skipping only `.git`, and finds every file whose name ends in
`-backlog.md` in any case. Each one must be in the registry or in the templates list. One in a
`.claude` or `.agents` folder, where an AI tool keeps copied skills and worktrees, gets a note
instead of a finding when it is in neither, and is still checked when it is registered. Each
registry row must name a backlog that exists, each template row a file that exists, and no
prefix, project or path may appear twice. Then it runs `check_backlog.py`, from this script's
folder, on each registered backlog's folder with that row's project and prefix. Everything after
`--` is passed to every run unchanged, for example `--private-file PATH`. The
`CHECK_BACKLOG_PRIVATE_FILE` variable reaches each run through the environment.

With `--merged`, the script also flags a done row that is still open. It reads the commits of the
branch checked out in `[root]` from git, following only the first parent of a merge. In each one,
the last line that starts with `Closes:`, in any letter case, is its trailer, along with any
indented lines right under it. If no line starts that way, a `Closes:` at the very end of the
message with only row IDs after it is the trailer. A trailer that starts with `none` closes nothing.
In any other, each row ID counts, whatever stands between them. An ID that is still a row in a
registered backlog is a finding, which names the ID and the merged PR. The PR number comes from the
subject, `... (#40)` or `Merge pull request #40`; without one, the commit hash is shown. Whole IDs
match, so `BL-1` never matches `BL-16`. An old ID from a table of moved rows is not followed to its
new ID, so look those up by hand.

A row can stay open on purpose after a PR closed it: name that PR in the row as `#N`, and the row is
not a finding. In In progress the highest `#N` in a row is taken for the PR it waits for, so that PR
still counts. The script can't tell a PR from an issue, so a higher issue number in such a row hides
a merged PR it names.

The script prints how many commits it read and how many had a trailer. It also prints a note for
each trailer that names neither an ID nor `none`, for text beside an ID that only looks like one,
such as `on-1` or `ON1`, and for each ID that only an earlier `Closes:` line names. A note is not a
finding, because a commit on the main branch can't be corrected, so the check could never pass
again. If git can't run or fails, or the clone is shallow, that is a finding. Between a merge and
the next sync a merged row is rightly still open, so run this in the backlog step, on a fresh main
branch, not in CI.

With `--due`, the script also flags a decision whose time to look again has come. It reads two kinds
of line in each registered project's notes file, as a `- ` bullet or not, with any indented lines
under them. HTML comments and code fences are left out, and a code fence that is never closed is a
finding. So is a decision that goes on in a line with no indent.

    2026-11-01. Decision: <what>. Data: <source>. Cost accepted: <cost>. Revisit: <when>.
    2026-11-01. Deferred: <what>. Reopens: <trigger or date>. Collect: <data>.

The text from `Revisit:` or `Reopens:` to the next of the fields shown, or to the end, is the
trigger. It has come due when a date in it, such as 2026-12-27, is today or earlier, or when a row
ID in it is in its project's archive. Any such date or ID counts, whatever the words around it say,
but not one in a link's address. A field name in `code` is only text.
Today is the date in UTC, or DATE with `--today DATE`, so a test can fix it. A trigger in words
alone, such as "at the next sync" or "in May", is not judged. After acting on a line, give it a new
trigger, or start the text with `closed`, as in `Revisit: closed, kept as it is`, and it is not
read again.

These are findings too, because each could hide a trigger that has come due:

- `Revisit:` or `Reopens:` anywhere outside a decision this reads, such as one written another way
- a decision with no such field or only a placeholder in it, such as `<when>`
- a trigger with a year that is not in a real YYYY-MM-DD date
- an ID with a registered prefix that is mistyped, is part of a longer word, or is neither an open
  row nor in the archive

A line in another shape that has neither field is not noticed. The script prints how many lines it
read. A `Dial` line is not read. A date passes, and a sync archives a row, with no change to the
notes, so run this in the backlog step too, not in CI.

A missing or misshapen registry is a finding, never a skip. A missing notes file, a missing
`check_backlog.py`, a file that is not UTF-8 or a bad argument exits 2. The exit code is the
worst of the registry check and every run: 2 if any run exits 2 (or exits with any code other
than 0 or 1), else 1 if anything found a problem, else 0.

`main` takes the full argv, program name first, so tests can call it directly. The script is
lint-clean under ruff's default rules plus E, B, F, SIM, UP and I, and `ruff format --check`, all
at 100 columns.
"""

import contextlib
import os
import re
import subprocess
import sys
from datetime import date, datetime, timezone
from pathlib import Path

PROJECT = re.compile(r"[A-Za-z0-9][A-Za-z0-9._-]*")  # the same form check_backlog.py accepts
PREFIX = re.compile(r"[A-Z]{2,3}")
REGISTRY = "Prefix registry"
TEMPLATES = "Backlog templates"
REGISTRY_COLUMNS = ["Project", "Prefix", "Backlog"]
TEMPLATE_COLUMNS = ["Template"]
LINK = re.compile(r"\[([^\]]+)\]\(([^)\s]+)\)")
DELIMITER_CELL = re.compile(r":?-+:?")
SUFFIX = "-backlog.md"
SKIP_DIRS = {".git"}
# Where an AI tool keeps copied skills and worktrees, each with backlogs of its own.
TOOL_DIRS = {".claude", ".agents"}
CHECKER = Path(__file__).with_name("check_backlog.py")
USAGE = (
    "usage: check_all_backlogs.py <project> [root] [--merged] [--due] [--today DATE] "
    "[-- CHECK_BACKLOG_OPTIONS...]"
)
# An underscore may stand beside an ID or a date: `_ON-1_` is ON-1 in italics.
ROW_ID = re.compile(r"(?<![A-Za-z0-9-])[A-Z]{2,3}-[0-9]+(?![A-Za-z0-9-])")
# Like git, takes a following line that starts with a space or a tab as part of the same trailer.
CLOSES = re.compile(r"^closes:(.*(?:\n[ \t]+\S.*)*)", re.MULTILINE | re.IGNORECASE)
# A squash can also join the trailer to the end of the last paragraph.
CLOSES_AT_END = re.compile(r"\bcloses:((?:[ ,]*[A-Z]{2,3}-[0-9]+)+)\s*\Z", re.IGNORECASE)
NEAR_ID = re.compile(r"(?<![\w-])[A-Za-z]{2,3}-?[0-9]+(?![\w-])")  # `on-1`, `ON1`, `ON-1`
ANCHOR = re.compile(r'^<a id="[^"]*"></a>')  # an open row's ID may carry one
CLOSES_NONE = re.compile(r"\s*none\b", re.IGNORECASE)
PR_REF = re.compile(r"(?<![\w./-])#([0-9]+)\b")  # not another repo's `tool#40` or a link's `/a#40`
SUBJECT_PR = re.compile(r"\(#([0-9]+)\)$|^Merge pull request #([0-9]+)\b")

# A decision line in a notes file, with the indented lines under it, after a blank line too.
CHOICE = re.compile(
    r"^(?:- )?([0-9]{4}-[0-9]{2}-[0-9]{2})\. (Decision|Deferred):"
    r"(.*(?:\n(?:[ \t]*\n)*[ \t]+\S.*)*)",
    re.MULTILINE,
)
# A line right under a decision that Markdown joins to it: no blank line, indent or new block.
GOES_ON = re.compile(
    r"\n(?!\s|\Z|[-*+][ \t]|1[.)][ \t]|#{1,6}[ \t]|[>|<]|[-*_=]+[ \t]*$)", re.MULTILINE
)
# A trigger ends at the next field, such as ` Collect:`, or at the end of the decision.
TRIGGER = re.compile(
    r"\b(Revisit|Reopens):(.*?)(?=\s(?:Data|Cost\s+accepted|Revisit|Reopens|Collect):|\Z)",
    re.DOTALL,
)
# Either field's name as someone may write it.
FIELD_NAME = re.compile(r"(?<![A-Za-z0-9])(?:revisit|reopens?)[*_ ]*:", re.IGNORECASE)
TRIGGER_FIELD = {"Decision": "Revisit", "Deferred": "Reopens"}
PLACEHOLDER = re.compile(r"<[^<>:]*>")  # `<when>`, copied from the template and never filled in
TRIGGER_CLOSED = re.compile(r"[\s*_`]*closed[*_`]*(?:[,.:;]|\s*\Z)", re.IGNORECASE)
DATE = re.compile(r"(?<![A-Za-z0-9-])[0-9]{4}-[0-9]{2}-[0-9]{2}(?![A-Za-z0-9-])")
YEAR = re.compile(r"(?<![0-9])20[0-9]{2}(?![0-9])")
ADDRESS = re.compile(r"\]\([^)\s]*\)|https?://\S+")  # a link's target, or a bare web address
# A word that holds a row ID, however it is joined or mistyped: a prefix, then a digit. With a space
# between them the prefix must be in capitals, or "on 5 May" would be one. So must one right after a
# small letter or a digit, as in `afterON-1`. `{0}` is every prefix.
NEAR_ROW_ID = (
    r"(?<![A-Za-z0-9-])(?:[A-Za-z0-9-]*(?:-|[a-z0-9](?={0})))?"
    r"(?:(?:{0})[\W_]{{0,3}}|(?i:{0})(?:-+|[^\w\s]|_)?)"
    r"[0-9][A-Za-z0-9-]*"
)


def split_cells(line: str) -> list[str]:
    body = line.strip()
    body = body.removeprefix("|").removesuffix("|")
    return [c.strip() for c in body.split("|")]


def section_lines(text: str, title: str, notes_name: str, problems: list[str]):
    """The lines under `## <title>`, up to the next `## ` heading, or None if it is absent."""
    lines = text.split("\n")
    starts = [i for i, line in enumerate(lines) if line.rstrip() == f"## {title}"]
    if not starts:
        return None
    if len(starts) > 1:
        problems.append(f"{notes_name}: section '{title}' appears {len(starts)} times")
    start = starts[0] + 1
    end = next((i for i in range(start, len(lines)) if lines[i].startswith("## ")), len(lines))
    return [(n + 1, lines[n]) for n in range(start, end)]


def read_table(section, columns, where: str, problems: list[str]) -> list[tuple[int, list[str]]]:
    """The rows of the one table in `section`, each checked against `columns`."""
    tables: list[list[tuple[int, str]]] = []
    previous = False
    for n, line in section:
        is_row = line.startswith("|")
        if not is_row and line.lstrip().startswith("|"):
            problems.append(f"{where}: line {n} is an indented table line")
        if is_row and not previous:
            tables.append([])
        if is_row:
            tables[-1].append((n, line))
        previous = is_row
    if len(tables) != 1:
        problems.append(f"{where} has {len(tables)} tables, expected 1")
        return []
    table = tables[0]
    header = split_cells(table[0][1])
    if header != columns:
        problems.append(f"{where} has columns {header}, expected {columns}")
        return []
    if (
        len(table) < 2
        or not all(DELIMITER_CELL.fullmatch(c) for c in split_cells(table[1][1]))
        or len(split_cells(table[1][1])) != len(columns)
    ):
        problems.append(f"{where}: the table has no separator row under its header")
        return []
    rows = []
    for n, line in table[2:]:
        cells = split_cells(line)
        if len(cells) != len(columns):
            problems.append(f"{where}: line {n} has {len(cells)} cells, expected {len(columns)}")
            continue
        rows.append((n, cells))
    if not rows:
        problems.append(f"{where}: the table has no rows")
    return rows


def link_path(cell: str, where: str, problems: list[str]) -> str | None:
    """The repo-relative path a `[path](path)` cell names, or None after a finding."""
    m = LINK.fullmatch(cell)
    if m is None or m.group(1) != m.group(2):
        problems.append(f"{where}: {cell!r} is not one link whose text and target are its path")
        return None
    path = m.group(2)
    parts = path.split("/")
    if "\\" in path or ":" in path or any(p in ("", ".", "..") for p in parts):
        problems.append(f"{where}: {path!r} is not a plain repo-relative path with '/' separators")
        return None
    return path


def find_backlogs(root: Path) -> list[str]:
    """Every file under `root` whose name ends in `-backlog.md`, in any case, as a POSIX path."""
    found = []
    for folder, dirs, files in os.walk(root):
        dirs[:] = sorted(d for d in dirs if d not in SKIP_DIRS)
        for name in files:
            if name.lower().endswith(SUFFIX):
                found.append((Path(folder) / name).relative_to(root).as_posix())
    return sorted(found)


def open_rows(root: Path, paths: list[str]) -> dict[str, tuple[str, set[int]]]:
    """Each open row's ID, with its file and the PRs it names as `#N`.

    A row in In progress links the PR that will finish it, so there the highest number is left out.
    """
    found: dict[str, tuple[str, set[int]]] = {}
    for path in paths:
        text = (root / path).read_text(encoding="utf-8", errors="replace")
        heading = ""
        for line in text.split("\n"):  # not splitlines(): it also splits on form feeds and U+2028
            if line.startswith("## "):
                heading = line.rstrip()
            if line.startswith("|"):  # a table's header line has no ID, so no PR ever closes it
                named = set(map(int, PR_REF.findall(line)))
                if named and heading == "## In progress":
                    named.remove(max(named))
                row_id = ANCHOR.sub("", split_cells(line)[0])
                found[row_id] = (path, named)
    return found


def merged_commits(root: Path, problems: list[str]) -> list[str]:
    """Each commit of the branch checked out in `root`: its short hash, then its message."""
    outputs = []
    for command in (
        ["rev-parse", "--is-shallow-repository"],
        ["log", "--first-parent", "--no-show-signature", "-z", "--format=%h%n%B"],
    ):
        try:
            r = subprocess.run(
                ["git", *command],
                check=False,
                capture_output=True,
                encoding="utf-8",
                errors="replace",
                cwd=root,
            )
        except OSError:
            problems.append("--merged: `git` could not run")
            return []
        if r.returncode != 0:
            problems.append(f"--merged: `git {command[0]}` failed with exit {r.returncode}")
            return []
        outputs.append(r.stdout)
    if outputs[0].strip() != "false":
        problems.append("--merged: this clone is shallow, so older commits are missing")
        return []
    return [c for c in outputs[1].split("\0") if c]


def closed_but_open(
    commits: list[str], rows: dict[str, tuple[str, set[int]]], problems: list[str]
) -> None:
    """Flag each open row that a commit's `Closes:` line names, and print what was read."""
    trailers, unread = 0, []
    for text in commits:
        commit, _, message = text.partition("\n")
        subject = SUBJECT_PR.search(message.partition("\n")[0].rstrip())
        number = int(subject.group(1) or subject.group(2)) if subject else None
        by = f"PR #{number}" if subject else f"commit {commit}"
        found = CLOSES.findall(message) or CLOSES_AT_END.findall(message)
        if not found:
            continue
        trailers += 1
        *earlier, ids = [
            [] if CLOSES_NONE.match(line) else list(dict.fromkeys(ROW_ID.findall(line)))
            for line in found
        ]
        dropped = [i for line in earlier for i in line if i not in ids]
        if dropped:
            unread.append(f"note: an earlier Closes: line of {by} was not read: {dropped}")
        if not ids and not CLOSES_NONE.match(found[-1]):
            unread.append(f"note: the Closes: line of {by} names no row ID: {found[-1].strip()!r}")
        slips = [text for text in NEAR_ID.findall(found[-1]) if text not in ids]
        if ids and slips:
            unread.append(f"note: the Closes: line of {by} has text like a row ID: {slips}")
        for row_id in ids:
            path, named = rows.get(row_id, ("", {number}))
            if number not in named:
                problems.append(f"{by} closes {row_id}, which is still open in {path}")
    print(f"commits read: {len(commits)}, with a Closes: line: {trailers}")
    for line in unread:
        print(line)


def line_of(text: str, at: int) -> int:
    return text.count("\n", 0, at) + 1


def calendar_date(text: str) -> date | None:
    """The day a `YYYY-MM-DD` names, or None if there is no such day."""
    try:
        return date.fromisoformat(text) if DATE.fullmatch(text) else None
    except ValueError:
        return None


def fired_triggers(
    root: Path, registry: list[tuple[str, str, str]], today: date, problems: list[str]
) -> None:
    """Flag each decision whose Revisit or Reopens trigger has come due, and print the count."""
    from check_backlog import (
        fence_roles,
        mask_code_spans,
        outside_fences,
        strip_comments,
    )  # main() has checked it is there

    def written(path: Path) -> str:
        """The file's text with samples blanked. The run of check_backlog.py reports a lost file."""
        if not path.is_file():
            return ""
        text = strip_comments(path.read_text(encoding="utf-8", errors="replace"))
        lines = text.split("\n")
        if fence_roles([*lines, "end"])[-1] != "out":  # a line added at the end is still inside
            line = len(lines) - fence_roles(lines)[::-1].index("open")
            problems.append(
                f"{path.relative_to(root).as_posix()} line {line}: "
                "this code fence is never closed, so nothing below it is read"
            )
        return outside_fences(text)

    def row_ids(path: Path) -> set[str]:
        rows = [line for line in written(path).split("\n") if line.startswith("|")]
        return {ANCHOR.sub("", split_cells(line)[0]) for line in rows}

    boards = [(root / path, name) for name, _, path in registry]
    prefixes = {prefix for _, prefix, _ in registry}
    near_row_id = re.compile(NEAR_ROW_ID.format("|".join(map(re.escape, sorted(prefixes)))))
    opened, archived = set(), set()
    for board, name in boards:
        opened |= row_ids(board)
        archived |= row_ids(board.with_name(f"{name}-archive.md"))
    count = 0
    for board, name in boards:
        notes = board.with_name(f"{name}-notes.md")
        text = written(notes)
        rel = notes.relative_to(root).as_posix()
        masked = mask_code_spans(text)  # a field name in `code` is not one, at the same offsets
        read = set()  # where each field name that is read stands
        for m in CHOICE.finditer(text):
            at = f"{rel} line {line_of(text, m.start())}"
            count += 1
            if GOES_ON.match(text, m.end()):
                problems.append(
                    f"{rel} line {line_of(text, m.end()) + 1}: "
                    "goes on without an indent, so its last lines are not read: indent them"
                )
            field = TRIGGER_FIELD[m.group(2)]
            found = list(TRIGGER.finditer(masked, m.start(3), m.end()))
            read |= {t.start() for t in found}
            triggers = [(t.group(1), text[t.start(2) : t.end(2)]) for t in found]
            if not any(
                f == field and re.search(r"\w", PLACEHOLDER.sub("", t)) for f, t in triggers
            ):
                problems.append(f"{at}: the {m.group(2)} of {m.group(1)} has no {field}: text")
            for field, trigger in triggers:
                if TRIGGER_CLOSED.match(trigger):
                    continue
                trigger = ADDRESS.sub("] ", trigger)
                for named in dict.fromkeys(DATE.findall(trigger)):
                    day = calendar_date(named)
                    if day is None:
                        problems.append(f"{at}: {field} names {named}, which is not a day")
                    elif day <= today:
                        problems.append(f"{at}: {field} has come due: {named} is here")
                trigger = DATE.sub(" ", trigger)
                for year in dict.fromkeys(YEAR.findall(trigger)):
                    problems.append(f"{at}: {field} names {year}, but not in a YYYY-MM-DD date")
                for row_id in dict.fromkeys(ROW_ID.findall(trigger)):
                    if row_id in archived:
                        problems.append(f"{at}: {field} has come due: {row_id} is in the archive")
                    elif row_id not in opened and row_id.split("-")[0] in prefixes:
                        problems.append(f"{at}: {field} names {row_id}, which is not a row")
                for near in dict.fromkeys(near_row_id.findall(trigger)):
                    if not ROW_ID.fullmatch(near):
                        problems.append(f"{at}: {field} names {near}, not written like a row ID")
        stray = [m for m in FIELD_NAME.finditer(masked) if m.start() not in read]
        for line in dict.fromkeys(line_of(text, m.start()) for m in stray):
            problems.append(
                f"{rel} line {line}: this trigger is not read, because its line does not start "
                "'- YYYY-MM-DD. Decision:' or '- YYYY-MM-DD. Deferred:'"
            )
    print(f"decision lines read: {count}")


def parse_args(argv: list[str]):
    args, forwarded = argv[1:], []
    if "--" in args:
        cut = args.index("--")
        args, forwarded = args[:cut], args[cut + 1 :]
    if args in (["-h"], ["--help"]) and not forwarded:
        return "help"
    merged = "--merged" in args
    if merged:
        args.remove("--merged")  # given twice, the second one is refused below
    due = "--due" in args
    if due:
        args.remove("--due")
    today = datetime.now(timezone.utc).date()  # noqa: UP017, `datetime.UTC` needs Python 3.11
    if "--today" in args:
        at = args.index("--today")
        given = calendar_date(args[at + 1]) if at + 1 < len(args) else None
        if given is None or not due:
            return None
        today = given
        del args[at : at + 2]
    if not 1 <= len(args) <= 2 or any(a.startswith("-") for a in args):
        return None
    return args[0], (args[1] if len(args) > 1 else "."), forwarded, merged, (today if due else None)


def main(argv: list[str]) -> int:
    with contextlib.suppress(AttributeError, OSError, ValueError):
        sys.stdout.reconfigure(encoding="utf-8", errors="backslashreplace")
    parsed = parse_args(argv)
    if parsed == "help":
        print(__doc__)
        return 0
    if parsed is None:
        print(USAGE)
        return 2
    project, root_arg, forwarded, merged, today = parsed
    if not PROJECT.fullmatch(project):
        print(f"project must be ASCII letters, digits, '.', '_' and '-', got {project!r}")
        return 2
    root = Path(root_arg)
    if not root_arg or not root.is_dir():
        print(f"root must be an existing directory, got {root_arg!r}")
        return 2
    if not CHECKER.is_file():
        print(f"check_backlog.py is missing from {CHECKER.parent}")
        return 2
    notes = root / f"{project}-notes.md"
    if not notes.is_file():
        print(f"missing: {notes}")
        return 2
    try:
        text = notes.read_text(encoding="utf-8")
    except UnicodeDecodeError:
        print(f"{notes.name} is not valid UTF-8")
        return 2

    problems: list[str] = []
    registry: list[tuple[str, str, str]] = []  # (project, prefix, path)
    section = section_lines(text, REGISTRY, notes.name, problems)
    if section is None:
        problems.append(f"{notes.name} has no '## {REGISTRY}' section")
        section = []
    else:
        where = f"{notes.name} '{REGISTRY}'"
        for n, (name, prefix, cell) in read_table(section, REGISTRY_COLUMNS, where, problems):
            at = f"{notes.name} line {n}"
            ok = True
            if not PROJECT.fullmatch(name):
                problems.append(f"{at}: project {name!r} is not a project name")
                ok = False
            if not PREFIX.fullmatch(prefix):
                problems.append(f"{at}: prefix {prefix!r} is not two or three capital letters")
                ok = False
            path = link_path(cell, at, problems)
            if path is None:
                continue
            if path.split("/")[-1] != f"{name}{SUFFIX}":
                problems.append(f"{at}: {path!r} is not named {name}{SUFFIX}")
                ok = False
            if ok:
                registry.append((name, prefix, path))
    templates: list[str] = []
    section = section_lines(text, TEMPLATES, notes.name, problems)
    if section is not None:
        where = f"{notes.name} '{TEMPLATES}'"
        for n, (cell,) in read_table(section, TEMPLATE_COLUMNS, where, problems):
            path = link_path(cell, f"{notes.name} line {n}", problems)
            if path is not None and "assets" not in path.split("/"):
                problems.append(
                    f"{notes.name} line {n}: template {path!r} is not under an assets/ folder"
                )
            elif path is not None:
                templates.append(path)

    for label, values in (
        ("project", [r[0] for r in registry]),
        ("prefix", [r[1] for r in registry]),
        ("backlog", [r[2] for r in registry]),
        ("template", templates),
    ):
        for value in sorted({v for v in values if values.count(v) > 1}):
            problems.append(f"the registry names {label} {value!r} more than once")
    if (project, f"{project}{SUFFIX}") not in {(r[0], r[2]) for r in registry}:
        problems.append(f"the registry has no row for the root project {project!r}")
    for path in sorted({r[2] for r in registry} & set(templates)):
        problems.append(f"{path!r} is listed both as a backlog and as a template")

    found = find_backlogs(root)
    known = {r[2] for r in registry} | set(templates)
    for path in found:
        if path in known:
            continue
        if TOOL_DIRS.intersection(path.split("/")):
            print(f"note: {path} is not registered, so not checked; add a row if it is yours")
        else:
            problems.append(f"{path} is not in the registry or the templates list")
    for path in sorted(known):
        if not (root / path).is_file():
            problems.append(f"{path} is registered but does not exist")

    if merged:
        commits = merged_commits(root, problems)
        if commits:
            rows = open_rows(root, [path for _, _, path in registry if (root / path).is_file()])
            closed_but_open(commits, rows, problems)
    if today is not None:
        fired_triggers(root, registry, today, problems)

    worst = 1 if problems else 0
    for p in problems:
        print(p)
    for name, prefix, path in registry:
        if not (root / path).is_file():
            continue
        folder = (root / path).parent
        print(f"== {name} ({prefix}): {path}")
        r = subprocess.run(
            [sys.executable, str(CHECKER), name, prefix, str(folder), *forwarded],
            check=False,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="backslashreplace",
        )
        print((r.stdout + r.stderr).rstrip())
        if r.returncode not in (0, 1):
            worst = 2
        elif r.returncode == 1:
            worst = max(worst, 1)
    print("all clean" if worst == 0 else "the backlogs have findings or errors")
    return worst


if __name__ == "__main__":
    sys.exit(main(sys.argv))
