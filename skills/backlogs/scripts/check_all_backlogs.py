"""Check every backlog in a repo that keeps more than one. Exit 0 clean, 1 on a finding, 2 on error.

Usage: check_all_backlogs.py <project> [root] [--merged-prs [FILE]] [-- CHECK_BACKLOG_OPTIONS...]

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
`-backlog.md` in any case. Each one must be in the registry or in the templates list. Each
registry row must name a backlog that exists, each template row a file that exists, and no
prefix, project or path may appear twice. Then it runs `check_backlog.py`, from this script's
folder, on each registered backlog's folder with that row's project and prefix. Everything after
`--` is passed to every run unchanged, for example `--private-file PATH`. The
`CHECK_BACKLOG_PRIVATE_FILE` variable reaches each run through the environment.

With `--merged-prs`, the script also flags a done row that is still open. It reads merged pull
requests as the JSON that `gh pr list --state merged --limit 1000 --json number,body` prints,
from FILE, or by running that `gh` command when no FILE is given. A bare `--merged-prs` takes the
next argument as FILE, so write it after `[root]`. For each PR, the last body line that starts
with `Closes:` is its trailer: comma-separated IDs, or `none, <reason>`. An ID whose prefix is in
the registry and that is still a row in its backlog is a finding, which names the ID and the PR
number only. Whole IDs match, so `BL-1` never matches `BL-16`.

A row can stay open on purpose after a PR closed it: name that PR in the row as `#N`, and the row is
not a finding. In In progress the newest PR a row names is the one it waits for, so that PR still
counts.

A missing or unreadable FILE, bad JSON, the wrong shape, no `gh`, a failing `gh`, or a `gh` list
that fills the limit (so it may be cut short) is a finding, never a silent pass. The script can't
tell whether a FILE was cut short, so it prints how many PRs it read. `gh` runs in `[root]`.
Without the option the script makes no `gh` call. Between a merge and the next sync a merged row is
rightly still open, so run it in the backlog step, not in CI.

A missing or misshapen registry is a finding, never a skip. A missing notes file, a missing
`check_backlog.py`, a file that is not UTF-8 or a bad argument exits 2. The exit code is the
worst of the registry check and every run: 2 if any run exits 2 (or exits with any code other
than 0 or 1), else 1 if anything found a problem, else 0.

`main` takes the full argv, program name first, so tests can call it directly. The script is
lint-clean under ruff's default rules plus E, B, F, SIM, UP and I, and `ruff format --check`, all
at 100 columns.
"""

import contextlib
import json
import os
import re
import subprocess
import sys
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
CHECKER = Path(__file__).with_name("check_backlog.py")
USAGE = (
    "usage: check_all_backlogs.py <project> [root] [--merged-prs [FILE]]"
    " [-- CHECK_BACKLOG_OPTIONS...]"
)
ROW_ID = re.compile(r"([A-Z]{2,3})-[0-9]+")
CLOSES = re.compile(r"^Closes:[ \t]*(.*?)[ \t\r]*$", re.MULTILINE)
PR_REF = re.compile(r"#([0-9]+)")
GH_LIMIT = 1000
GH_COMMAND = [
    "gh",
    "pr",
    "list",
    "--state",
    "merged",
    "--limit",
    str(GH_LIMIT),
    "--json",
    "number,body",
]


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

    A row in In progress links the PR that will finish it, so there the newest one is left out.
    """
    found: dict[str, tuple[str, set[int]]] = {}
    for path in paths:
        text = (root / path).read_text(encoding="utf-8", errors="replace")
        heading = ""
        for line in text.splitlines():
            if line.startswith("## "):
                heading = line.rstrip()
            if line.startswith("|"):  # a table's header line has no ID, so no PR ever closes it
                named = set(map(int, PR_REF.findall(line)))
                if named and heading == "## In progress":
                    named.remove(max(named))
                found[split_cells(line)[0]] = (path, named)
    return found


def load_merged_prs(
    source: str | None, root: Path, problems: list[str]
) -> list[tuple[int, str]] | None:
    """Merged PRs as (number, body), from FILE or `gh`, or None after a finding."""
    if source is None:
        try:
            r = subprocess.run(
                GH_COMMAND,
                check=False,
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
                timeout=120,
                cwd=root,
            )
        except (OSError, subprocess.SubprocessError):
            problems.append("--merged-prs: no FILE given and `gh` could not run")
            return None
        if r.returncode != 0:
            problems.append(f"--merged-prs: `gh pr list` failed with exit {r.returncode}")
            return None
        raw, where = r.stdout, "`gh pr list`"
    else:
        try:
            raw = Path(source).read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError):
            problems.append(f"--merged-prs: cannot read {source!r} as UTF-8 text")
            return None
        where = repr(source)
    try:
        data = json.loads(raw)
    except ValueError:
        problems.append(f"--merged-prs: {where} is not JSON")
        return None
    if not isinstance(data, list) or not all(
        isinstance(d, dict) and type(d.get("number")) is int and isinstance(d.get("body"), str)
        for d in data
    ):
        problems.append(
            f"--merged-prs: {where} is not a JSON list of objects with an integer 'number'"
            " and a string 'body'"
        )
        return None
    if source is None and len(data) >= GH_LIMIT:
        problems.append(
            f"--merged-prs: `gh` returned {len(data)} PRs, so the list may be cut short"
        )
        return None
    return [(d["number"], d["body"]) for d in data]


def closed_but_open(
    prs: list[tuple[int, str]], rows: dict[str, tuple[str, set[int]]], prefixes: set[str]
) -> list[str]:
    """The merged PRs whose `Closes:` line names a row that is still open."""
    out = set()
    for number, body in prs:
        for item in (CLOSES.findall(body) or [""])[-1].split(","):
            row_id = item.strip()
            match = ROW_ID.fullmatch(row_id)
            if not match or match.group(1) not in prefixes or row_id not in rows:
                continue
            path, named = rows[row_id]
            if number not in named:
                out.add(f"PR #{number} closes {row_id}, which is still open in {path}")
    return sorted(out)


def parse_args(argv: list[str]):
    args, forwarded = argv[1:], []
    if "--" in args:
        cut = args.index("--")
        args, forwarded = args[:cut], args[cut + 1 :]
    if args in (["-h"], ["--help"]) and not forwarded:
        return "help"
    merged: str | None | bool = False  # False: option absent, None: use `gh`, str: FILE
    for i, a in enumerate(args):
        option, equals, value = a.partition("=")
        if option == "--merged-prs":
            before, after = args[:i], args[i + 1 :]
            if equals:
                merged = value
            elif after and not after[0].startswith("-"):
                merged = after.pop(0)
            else:
                merged = None
            args = before + after
            break  # given twice, the second one is left over and refused below
    if not 1 <= len(args) <= 2 or any(a.startswith("-") for a in args):
        return None
    return args[0], (args[1] if len(args) > 1 else "."), forwarded, merged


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
    project, root_arg, forwarded, merged = parsed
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
        if path not in known:
            problems.append(f"{path} is not in the registry or the templates list")
    for path in sorted(known):
        if not (root / path).is_file():
            problems.append(f"{path} is registered but does not exist")

    if merged is not False:
        prs = load_merged_prs(merged, root, problems)
        if prs is not None:
            print(f"merged PRs read: {len(prs)}")
            paths = [r[2] for r in registry if (root / r[2]).is_file()]
            prefixes = {r[1] for r in registry}
            problems.extend(closed_but_open(prs, open_rows(root, paths), prefixes))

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
