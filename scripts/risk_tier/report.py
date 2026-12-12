"""Print a risk-tier record for every PR merged in the last N days. Report only.

Usage: python scripts/risk_tier/report.py OWNER/REPO [OWNER/REPO ...] [--days N]

One JSON record per PR goes to stdout, then a count by tier per repo goes to stderr. The
command only reads from GitHub: `gh pr list` and one bare clone per repo, which also holds
`refs/pull/*/head`. The diff of a PR is read from git, from the merge-base of the merge
commit's first parent and the PR head, to the PR head. GitHub lists no merge commit for a PR
once the commit is gone from the repo; the base commit it recorded stands in. The tier map is
the file beside this script. The requirements are docs/designs/risk-tier-classifier.md.

An error on one PR gives that PR a T2 record whose reason says what failed. The run goes on
and exits 1, and lists those PRs on stderr. A repo that cannot be listed or cloned stops the
run with exit 2.

The backlog check runs each repo's own check script, as it stood at the PR's base commit, so
name only repos you trust.
"""

from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import os
import re
import shutil
import stat
import subprocess
import sys
import tempfile
from datetime import UTC, datetime, timedelta
from pathlib import Path

import tiers
from tiers import ChangedFile

HERE = Path(__file__).resolve().parent
MAP_PATH = HERE / "tier_map.toml"
BACKLOG_SCRIPTS = HERE.parents[1] / "skills" / "backlogs" / "scripts"
LIMIT = 500
FIELDS = "number,title,author,labels,headRefOid,baseRefOid,mergeCommit,mergedAt"
MAINTAINER = "kphutt"
SPECIAL_MODES = ("120000", "160000")
EXECUTABLE = "100755"
BACKLOG = "-backlog.md"
BACKLOG_SUFFIXES = (BACKLOG, "-archive.md", "-notes.md")
PREFIX = re.compile(r"^Next ID: ([A-Z]{2,3})-\d+", re.MULTILINE)
SCRIPT_ERROR = "report error"


class RunError(Exception):
    """A command failed."""


def run(cmd: list, cwd=None) -> subprocess.CompletedProcess:
    env = {**os.environ, "GIT_TERMINAL_PROMPT": "0"}
    return subprocess.run(cmd, cwd=cwd, env=env, capture_output=True, check=False)


def run_ok(cmd: list, cwd=None) -> bytes:
    done = run(cmd, cwd)
    if done.returncode != 0:
        err = done.stderr.decode("utf-8", "replace").strip()
        raise RunError(f"{' '.join(map(str, cmd[:3]))} failed ({done.returncode}): {err}")
    return done.stdout


def git(git_dir, *args: str) -> bytes:
    return run_ok(["git", "-C", str(git_dir), *args])


def show(git_dir, sha: str, path: str) -> bytes | None:
    done = run(["git", "-C", str(git_dir), "cat-file", "blob", f"{sha}:{path}"])
    return done.stdout if done.returncode == 0 else None


# Talking to GitHub


def gh_json(args: list[str]) -> list:
    return json.loads(run_ok(["gh", *args]))


def clone(repo: str, dest: Path) -> None:
    run_ok(["gh", "repo", "clone", repo, str(dest), "--", "--bare"])


def open_repo(repo: str, dest: Path) -> None:
    clone(repo, dest)
    git(dest, "fetch", "--quiet", "origin", "+refs/pull/*/head:refs/pull/*/head")


def list_prs(repo: str, days: int, now: datetime) -> list[dict]:
    since = now - timedelta(days=days)
    prs = gh_json(
        [
            *("pr", "list", "-R", repo, "--state", "merged"),
            *("--search", f"merged:>={since:%Y-%m-%d}"),
            *("--limit", str(LIMIT), "--json", FIELDS),
        ]
    )
    if len(prs) >= LIMIT:
        raise RunError(f"{repo}: the list reached its limit of {LIMIT}, so it may be cut short")
    return [pr for pr in prs if pr["mergedAt"] >= f"{since:%Y-%m-%dT%H:%M:%SZ}"]


def author_kind(login: str | None) -> str:
    login = (login or "").removeprefix("app/")
    if login == MAINTAINER:
        return "maintainer"
    return "dependabot" if login == "dependabot" else "other"


# Reading the diff


def blob_lines(git_dir, sha: str) -> tuple[str, ...] | None:
    data = git(git_dir, "cat-file", "blob", sha)
    if b"\0" in data[:8000]:
        return None
    text = data.decode("utf-8", "replace")
    return tuple(text.removesuffix("\n").split("\n")) if text else ()


def diff_lines(git_dir, old: str, new: str):
    out = git(git_dir, "diff", "-U0", "--no-color", "--no-ext-diff", "--no-textconv", old, new)
    added, removed, in_hunk = [], [], False
    for line in out.decode("utf-8", "replace").split("\n"):
        if line.startswith("Binary files") and not in_hunk:
            return None, None
        if line.startswith("@@"):
            in_hunk = True
        elif in_hunk and line.startswith("+"):
            added.append(line[1:])
        elif in_hunk and line.startswith("-"):
            removed.append(line[1:])
    return tuple(added), tuple(removed)


def file_lines(git_dir, status: str, old_sha: str, new_sha: str):
    if status == "A":
        return blob_lines(git_dir, new_sha), ()
    if status == "D":
        return (), blob_lines(git_dir, old_sha)
    if old_sha == new_sha:
        return (), ()
    return diff_lines(git_dir, old_sha, new_sha)


def changed_files(git_dir, base: str, head: str) -> list[ChangedFile]:
    raw = git(git_dir, "diff", "--raw", "-z", "-M", "--no-abbrev", "--no-ext-diff", base, head)
    fields = iter(raw.decode("utf-8", "surrogateescape").split("\0")[:-1])
    files = []
    for meta in fields:
        old_mode, new_mode, old_sha, new_sha, status = meta[1:].split(" ")
        kind, path, old_path = status[0], next(fields), None
        if kind == "R":
            old_path, path = path, next(fields)
        special = old_mode in SPECIAL_MODES or new_mode in SPECIAL_MODES
        added, removed = ((), ()) if special else file_lines(git_dir, kind, old_sha, new_sha)
        files.append(
            ChangedFile(
                path=path,
                status={"A": "added", "D": "deleted", "R": "renamed"}.get(
                    kind, "mode" if old_sha == new_sha else "modified"
                ),
                old_path=old_path,
                added=len(added or ()),
                removed=len(removed or ()),
                became_executable=new_mode == EXECUTABLE and old_mode != EXECUTABLE,
                special=special,
                added_lines=added,
                removed_lines=removed,
            )
        )
    return files


# The backlog files and their check


def registry_module():
    path = BACKLOG_SCRIPTS / "check_all_backlogs.py"
    spec = importlib.util.spec_from_file_location("check_all_backlogs", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def registered_files(git_dir, repo: str, base: str) -> tuple[bool, set[str]]:
    """Whether the repo has a prefix registry at `base`, and the backlog files it registers.
    A repo with no registry but a root `<repo>-backlog.md` registers that file and its two
    siblings."""
    notes_name = f"{repo}-notes.md"
    notes = show(git_dir, base, notes_name)
    if notes is not None:
        mod, problems = registry_module(), []
        section = mod.section_lines(notes.decode("utf-8"), mod.REGISTRY, notes_name, problems)
        if section is not None:
            rows = mod.read_table(section, mod.REGISTRY_COLUMNS, notes_name, problems)
            paths = [mod.link_path(row[2], notes_name, problems) for _, row in rows]
            if problems:
                raise ValueError(f"the prefix registry is misshapen: {problems}")
            return True, {p.removesuffix(BACKLOG) + s for p in paths for s in BACKLOG_SUFFIXES}
    if show(git_dir, base, repo + BACKLOG) is None:
        return False, set()
    return False, {repo + suffix for suffix in BACKLOG_SUFFIXES}


def put(path: Path, data: bytes) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(data)


def backlog_check(git_dir, work, repo, base, head, registry, files, registered):
    """True or False for the check of the PR head's backlog files, run with the check as it
    stood at `base`. None when some changed file is not a registered backlog file, when the
    repo has no such check, or when it gave no verdict."""
    if not all({f.path, f.old_path or f.path} <= registered and not f.special for f in files):
        return None
    names = ("check_all_backlogs.py", "check_backlog.py") if registry else ("check_backlog.py",)
    folder = "skills/backlogs/scripts" if registry else "scripts"
    tool, tree = work / "tool", work / "tree"
    for name in names:
        data = show(git_dir, base, f"{folder}/{name}")
        if data is None:
            return None
        put(tool / name, data)
    entries = git(git_dir, "ls-tree", "-r", "-z", head).decode("utf-8", "surrogateescape")
    for entry in entries.split("\0")[:-1]:
        meta, path = entry.split("\t", 1)
        mode, _, sha = meta.split(" ")
        if mode in ("100644", EXECUTABLE) and path.endswith(BACKLOG_SUFFIXES):
            put(tree / path, git(git_dir, "cat-file", "blob", sha))
    cmd = [sys.executable, "-I", str(tool / names[0]), repo]
    if not registry:
        own = tree / (repo + BACKLOG)
        found = PREFIX.search(own.read_text("utf-8")) if own.is_file() else None
        if found is None:
            return None
        cmd.append(found.group(1))
    return {0: True, 1: False}.get(run([*cmd, str(tree)], cwd=work).returncode)


# One PR


def tier_pr(git_dir, work: Path, repo: str, pr: dict, map_text: str):
    """The result, base commit and changed-line count of one PR."""
    name = repo.rpartition("/")[2]
    merge, head = pr["mergeCommit"], pr["headRefOid"]
    if merge and merge["oid"] == head:
        raise ValueError("the merge commit is the PR head, so git can't show where the PR began")
    target = f"{merge['oid']}^1" if merge else pr["baseRefOid"]
    base = git(git_dir, "merge-base", target, head).decode().strip()
    files = changed_files(git_dir, base, head)
    registry, registered = registered_files(git_dir, name, base)
    passed = backlog_check(git_dir, work, name, base, head, registry, files, registered)
    labels = {label["name"] for label in pr["labels"]}
    login = (pr.get("author") or {}).get("login")
    result = tiers.classify(files, author_kind(login), labels, registered, passed, map_text, name)
    return result, base, sum(f.added + f.removed for f in files)


def record(repo: str, pr: dict, map_version: str, result: tiers.Result, base, changed) -> dict:
    return {
        "repo": repo,
        "pr": pr["number"],
        "title": pr["title"],
        "merged_at": pr["mergedAt"],
        "tier": tiers.tier_name(result.tier),
        "reasons": [{"path": r.path, "rule": r.rule, "tier": r.tier} for r in result.reasons],
        "unmatched": result.unmatched,
        "map_version": map_version,
        "base_sha": base,
        "head_sha": pr["headRefOid"],
        "changed_lines": changed,
    }


def classifier_error(rec: dict) -> str | None:
    for reason in rec["reasons"]:
        if reason["rule"].startswith(("classifier error", SCRIPT_ERROR)):
            return reason["rule"]
    return None


# The run


def rmtree(path: Path) -> None:
    def unlock(func, target, _err):
        os.chmod(target, stat.S_IWRITE)
        func(target)

    shutil.rmtree(path, onexc=unlock)


def report_repo(repo: str, days: int, now: datetime, map_text: str, map_version: str, out):
    """Print the records of one repo. Returns its tier counts and the PRs that failed."""
    counts, failed = {}, []
    prs = list_prs(repo, days, now)
    if not prs:
        return counts, failed
    top = Path(tempfile.mkdtemp(prefix="risk-tier-"))
    try:
        git_dir = top / "repo"
        open_repo(repo, git_dir)
        for pr in prs:
            work = Path(tempfile.mkdtemp(dir=top))
            try:
                rec = record(repo, pr, map_version, *tier_pr(git_dir, work, repo, pr, map_text))
            except Exception as err:
                reason = tiers.Reason("", f"{SCRIPT_ERROR}: {type(err).__name__}: {err}", 2)
                rec = record(repo, pr, map_version, tiers.Result(2, (reason,), 0), None, None)
            if classifier_error(rec):
                failed.append(f"{repo}#{pr['number']}: {classifier_error(rec)}")
            counts[rec["tier"]] = counts.get(rec["tier"], 0) + 1
            print(json.dumps(rec), file=out)
    finally:
        rmtree(top)
    return counts, failed


def read_map() -> tuple[str, str]:
    """The map text, and its version: the map's own version and a short hash of the text."""
    text = MAP_PATH.read_text("utf-8")
    digest = hashlib.sha256(text.encode()).hexdigest()[:8]
    return text, f"{tiers.load_map(text).version}+{digest}"


def main(argv: list[str] | None = None, now: datetime | None = None) -> int:
    parser = argparse.ArgumentParser(description="Print a risk-tier record per merged PR.")
    parser.add_argument("repos", nargs="+", metavar="OWNER/REPO")
    parser.add_argument("--days", type=int, default=30)
    args = parser.parse_args(argv)
    now = now or datetime.now(UTC)
    map_text, map_version = read_map()
    failed = []
    try:
        for repo in args.repos:
            counts, bad = report_repo(repo, args.days, now, map_text, map_version, sys.stdout)
            failed += bad
            tally = " ".join(f"{t}={n}" for t, n in sorted(counts.items())) or "no PRs"
            print(f"{repo}: {tally}", file=sys.stderr)
    except (RunError, OSError, ValueError) as err:
        print(f"stopped: {err}", file=sys.stderr)
        return 2
    for line in failed:
        print(f"error: {line}", file=sys.stderr)
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
