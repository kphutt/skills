"""Fetch a case: the plan and its project's files as they stood that day. Nothing is copied into this folder.

    python cases.py <case name> <folder>     put one case there, to look at

`cases.json` holds, for each case: project (owner/name on GitHub), title, commit (full hash), path,
group, with_code (was the plan added together with the code that carries it out?), outside_fact
(does its flaw need a public fact that the project's files don't state?), and close_call (did the second
or the third reader, who checked it against its sources, call it one?), better_way (was a better way already
published that day: yes, no or not found) and block (what `block.py` refuses besides the project itself).
"""

import io
import json
import re
import subprocess
import sys
import tarfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
SIDES = ("plain", "expert", "skill")
CACHE = Path.home() / ".cache" / "skill-test"
# Files that would steer the AI tool itself. The test is about the plan, not a project's settings.
STEERS = re.compile(
    r"(^|/)(\.claude|\.cursor|\.codex|\.gemini)(/|$)|(^|/)(CLAUDE|AGENTS|GEMINI)(\.local)?\.md$", re.I
)

# File names that Windows refuses, or that Git would take for its own folder. They are left out on every
# computer, so that everyone's sessions see the same project.
LONGEST = 150  # letters, counted from `repo/`; Windows stops at 260 for the whole path
REFUSED = re.compile(
    r'[<>:"|?*\\\x00-\x1f]|[. ](/|$)|(^|/)(\.git|git~\d+)(/|$)'
    r"|(^|/)(con|prn|aux|nul|com\d|lpt\d)(\.[^/]*)?(/|$)",
    re.I,
)


def peeked(*said):
    """Did a session look into this test's own folder, where the answers and flaw notes are?

    Give it the tool calls and what came back. Naming the folder counts, and so does a call whose path is
    a folder above it, since a search from there would read it."""
    text = json.dumps(said, ensure_ascii=False).replace("\\", "/").lower()
    while "//" in text:
        text = text.replace("//", "/")
    return "/".join(HERE.parts[-2:]).lower() in text or any(map(above, paths(said)))


def paths(said):
    """Every path a tool call was pointed at."""
    if isinstance(said, dict):
        for key, x in said.items():
            if isinstance(x, str) and (key in ("path", "file_path") or re.match(r"[A-Za-z]:[\\/]", x)):
                yield x
            else:
                yield from paths(x)
    elif isinstance(said, list | tuple):
        for x in said:
            yield from paths(x)


def above(path):
    plain = re.sub(r"[*?\[{].*", "", path, flags=re.S)  # a search pattern: the part before its first wildcard
    plain = re.sub(r"^/([A-Za-z])(?=/|$)", r"\1:/", plain)
    here = Path(plain)
    return bool(here.root) and HERE.is_relative_to(Path(HERE.anchor) / here)


def dropped(what="dropped"):
    """What got stuck and was left out, each with its reason.

    dropped: cases taken from all three sides. repeats: cases without their extra runs. outside: cases the
    other company's judges could not do. leaked and leaked-repeats: the same two for an ending that showed."""
    path = HERE / f"{what}.json"
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}


def leave_out(what, name, why, stuck, most=2):
    """Only for a fault that can be shown, never by choice, and for few cases."""
    if (HERE / "judged").exists():
        raise SystemExit("the votes are in, so nothing can be left out any more")
    out = dropped(what)
    if name in out or not why.strip():
        raise SystemExit("name a case that is still in, and say why")
    if len(out) >= most:
        raise SystemExit(f"{len(out)} cases are gone already. With more gone there is no result")
    if not stuck:
        raise SystemExit(f"{name}: nothing is stuck, so it stays")
    out[name] = {"why": why, "stuck": stuck}
    text = json.dumps(out, indent=1, ensure_ascii=False)
    part = HERE / f"{what}.json.part"  # whole or not at all, as with every other record
    part.write_text(text, encoding="utf-8", newline="\n")
    part.replace(HERE / f"{what}.json")


def load(gone=False):
    """The cases still in. With `gone`, the dropped ones too: every draw is made over the full list."""
    cases = json.loads((HERE / "cases.json").read_text(encoding="utf-8"))
    for name, c in cases.items():
        if not re.fullmatch(r"[\w.-]+/[\w.-]+", c["project"]) or not re.fullmatch(
            r"[0-9a-f]{40}", c["commit"]
        ):
            raise SystemExit(f"{name}: a case needs owner/name and a full commit hash")
    out = {} if gone else {**dropped(), **dropped("leaked")}
    return {name: case for name, case in cases.items() if name not in out}


def one_each(cases):
    """One case per project, so that no project's ways of working count more than once."""
    projects = [case["project"].lower() for case in cases.values()]
    twice = sorted({p for p in projects if projects.count(p) > 1})
    if twice:
        raise SystemExit(f"more than one case from {twice}")


def git(*args, folder=None):
    where = ["-C", str(folder)] if folder else []
    return subprocess.run(["git", *where, *args], check=True, capture_output=True).stdout


def clone(project):
    folder = CACHE / project.replace("/", "__")
    if not folder.exists():
        CACHE.mkdir(parents=True, exist_ok=True)
        git("clone", "-q", "--bare", "--filter=blob:none", f"https://github.com/{project}", str(folder))
    # A project can keep files out of `git archive`. Sylius keeps 1,985 of its 11,086 out. We want them all.
    (folder / "info").mkdir(exist_ok=True)
    (folder / "info" / "attributes").write_text("* -export-ignore -export-subst\n", encoding="utf-8")
    return folder


def wanted(name):
    return not (STEERS.search(name) or REFUSED.search(name) or len(f"repo/{name}") > LONGEST)


def put(case, folder):
    """`plan.md`, and the project in `repo/`. Links, tool settings and names Windows can't hold are left out.

    Gives back the files left out for their names. The one Git setting below is for this one read: it lets Git
    list a project that has such a name, and `wanted` keeps those files off the disk."""
    skipped = []
    repo = clone(case["project"])
    folder = Path(folder)
    (folder / "plan.md").write_bytes(git("show", f"{case['commit']}:{case['path']}", folder=repo))
    files = git("-c", "core.protectNTFS=false", "archive", case["commit"], folder=repo)
    with tarfile.open(fileobj=io.BytesIO(files)) as tar:
        for member in tar.getmembers():
            if member.isfile() and wanted(member.name):
                tar.extract(member, folder / "repo", filter="data")
            elif member.isfile() and not STEERS.search(member.name):
                skipped.append(member.name)
    return skipped


if __name__ == "__main__":
    put(load()[sys.argv[1]], sys.argv[2])
