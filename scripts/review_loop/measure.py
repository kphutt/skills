"""Print two numbers about how one GitHub repo's pull requests get through review.

The one-PR rate: of the changes that finished, how many merged from their first pull request.
A change is every PR opened from one head branch, up to the merge. It finished when a PR merged,
or when its last PR was closed at the round cap and none is open. The second kind is a miss.

The fix-made share: of the findings posted in round 2 or later, how many sit on a line that
changed since the round before. A high share says the fixes bring in the next findings.

Both read the `review-verdict` JSON block that the reviewer ends each review with. Anyone can post
on a public repo, so only blocks from its owner, members and collaborators count. The script only
reads: `gh api` GET calls, and `git diff` in a clone you name. Each PR it reads costs three calls,
so it keeps the answers in `~/.cache/review-loop` and asks again only about a PR that has changed.

    git clone --bare https://github.com/OWNER/NAME.git CLONE
    git -C CLONE fetch origin "+refs/pull/*/head:refs/pull/*/head"
    python scripts/review_loop/measure.py --repo OWNER/NAME --since 2026-12-07 --git-dir CLONE

`--repo` is the repo on GitHub, as OWNER/NAME. `--since` is a UTC date: only changes whose first
PR was opened on or after it count. `--last N` reads and measures only the newest N of them that
finished. `--fresh` reads every PR again. Without `--git-dir`, a clone that holds the PR heads,
the fix-made share is not measured.

Exit codes: 0 measured, 2 the data could not be read well enough to trust the numbers.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from functools import partial
from pathlib import Path

VERDICT = re.compile(r"```review-verdict\s*\n(.*?)\n```", re.S)
FINDING = re.compile(r"(?:>.*\n|\s)*(?:\*\*)?(P[123])\b")  # a quoted header may come first
PLACE = re.compile(r"(?!PR-body:)(.+):([0-9]+)")  # "PR-body:7" is a line of the description
HUNK = re.compile(r"^@@ -\S+ \+(\d+)(?:,(\d+))? @@", re.M)
SHA = re.compile(r"[0-9a-f]{40}")
TRUSTED = {"OWNER", "MEMBER", "COLLABORATOR"}  # a stranger's block must not move the numbers
CACHE = Path.home() / ".cache" / "review-loop"
ENDINGS = ("merged", "missed", "unreadable", "skipped", "open", "unreviewed")
FINISHED = ENDINGS[:3]  # the ones that fill `--last N`
MAX_UNPARSED = 0.10  # more unreadable reviews than this share: print nothing
MAX_UNPLACED = 0.50  # more late findings without a line than this: print nothing


class Unreadable(Exception):
    """The data broke an assumption the numbers rest on."""


def gh(path: str) -> list:
    """Every item of a paged GitHub API answer."""
    run = subprocess.run(
        ["gh", "api", "--paginate", "--slurp", path],
        capture_output=True,
        encoding="utf-8",
    )
    if run.returncode:
        raise Unreadable(f"gh api {path}: {run.stderr.strip()}")
    return [item for page in json.loads(run.stdout) for item in page]


def load_cache(path: Path) -> dict:
    """What an earlier run kept, or nothing if it can't be read."""
    try:
        kept = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}
    return kept if isinstance(kept, dict) else {}


def fetch(repo: str, since: str, last: int | None, fresh: bool = False) -> list[dict]:
    """The PRs to measure, with their reviews, comments and inline comments.

    Without `last`, they are the PRs of every change that started in the window. With it, they are
    those of the newest `last` changes that finished, and of any newer one that merged with no
    review, so the report can count it. Finding them may also read newer changes that did not
    finish. A PR that has not changed since it was kept is not read again.
    """
    path = CACHE / (repo.replace("/", "__") + ".json")
    kept = {} if fresh else load_cache(path)

    def fill(pr: dict) -> None:
        n, old = str(pr["number"]), kept.get(str(pr["number"]))
        if not old or old["updated"] != pr["updated"]:
            kept[n] = {
                "updated": pr["updated"],
                "reviews": gh(f"repos/{repo}/pulls/{n}/reviews?per_page=100"),
                "comments": gh(f"repos/{repo}/issues/{n}/comments?per_page=100"),
                "inline": gh(f"repos/{repo}/pulls/{n}/comments?per_page=100"),
            }
        pr.update(kept[n])

    prs = [
        {
            "number": pull["number"],
            "branch": pull["head"]["label"],  # owner:branch, so two forks' `patch-1` differ
            "created": pull["created_at"],
            "updated": pull["updated_at"],
            "closed": pull["closed_at"],
            "merged": pull["merged_at"],
            "state": "merged" if pull["merged_at"] else pull["state"],
        }
        for pull in gh(f"repos/{repo}/pulls?state=all&per_page=100")
    ]
    groups = [group for _, group in one_change_each(prs) if group[0]["created"] >= since]
    if last:
        groups = [g for g in groups if g[-1]["state"] != "open"]
        groups.sort(key=finished_at, reverse=True)
    finished: list[list[dict]] = []
    unreviewed: list[list[dict]] = []  # kept, so the report can say how many there were
    try:
        with ThreadPoolExecutor(6) as pool:
            while groups and (not last or len(finished) < last):
                size = last - len(finished) if last else len(groups)
                batch, groups = groups[:size], groups[size:]
                list(pool.map(fill, [pr for group in batch for pr in group]))
                finished += [g for g in batch if not last or how_it_ended(g) in FINISHED]
                unreviewed += [g for g in batch if last and how_it_ended(g) == "unreviewed"]
    finally:  # a run that stops half way keeps what it has read
        path.parent.mkdir(parents=True, exist_ok=True)
        part = path.with_suffix(".part")
        part.write_text(json.dumps(kept), encoding="utf-8")
        part.replace(path)  # so a run that is stopped here never leaves half a file
    return [pr for group in finished + unreviewed for pr in group]


def listed(verdict: dict) -> list[tuple[str, int]]:
    """The file and line of each P3 that a last-round review lists but does not post."""
    entries = verdict.get("cap_p3")
    places = [
        PLACE.fullmatch(str(entry.get("loc")))
        for entry in (entries if isinstance(entries, list) else [])
        if isinstance(entry, dict)
    ]
    return [(place[1], int(place[2])) for place in places if place]


def full_reviews(pr: dict) -> tuple[list[dict], int]:
    """The PR's full reviews in time order, and how many blocks would not parse."""
    posts = [(r.get("submitted_at"), r["id"], r) for r in pr["reviews"]]
    posts += [(c["created_at"], None, c) for c in pr["comments"]]
    # A review you have not submitted yet has no time.
    posts = [p for p in posts if p[0] and p[2]["author_association"] in TRUSTED]
    found, bad = [], 0
    for _, review_id, post in sorted(posts, key=lambda p: p[0]):
        body = post.get("body") or ""
        if "```review-verdict" not in body:
            continue
        match = VERDICT.search(body)
        try:
            verdict = json.loads(match.group(1))
            if verdict["kind"] != "full":
                continue
            counts = verdict["counts"]
            row = {
                "review_id": review_id,
                "round": int(verdict["round"]),
                "cap": int(verdict["cap"]),
                "head": SHA.fullmatch(verdict["head"]).group(),
                "p1": int(counts["p1"]),
                "p2": int(counts["p2"]),
                "p3": int(counts["p3"]),
                "listed": listed(verdict),
            }
        except (AttributeError, KeyError, TypeError, ValueError):
            bad += 1
            continue
        found.append(row)
    return found, bad


def one_change_each(prs: list[dict]) -> list[tuple[str, list[dict]]]:
    """The PRs of each branch in time order, split after each merge, so a reused name is new."""
    by_branch = defaultdict(list)
    for pr in sorted(prs, key=lambda p: p["created"]):
        groups = by_branch[pr["branch"]]
        if not groups or groups[-1][-1]["state"] == "merged":
            groups.append([])
        groups[-1].append(pr)
    return [(branch, group) for branch, groups in by_branch.items() for group in groups]


def finished_at(group: list[dict]) -> str:
    return max(pr["closed"] or "" for pr in group)


def how_it_ended(group: list[dict]) -> str:
    """How one change ended. The rate counts only a "merged" or a "missed" one."""
    read = [full_reviews(pr) for pr in group]
    states = {pr["state"] for pr in group}
    if "merged" in states:
        if any(full for full, _ in read):
            return "merged"
        return "unreadable" if any(bad for _, bad in read) else "unreviewed"
    if "open" in states:
        return "open"
    last, bad = read[-1]
    if last and max(r["round"] for r in last) >= last[-1]["cap"]:
        return "missed"  # closed at the cap and never came back
    # Closed for another reason, unless the review that would show the cap can't be read.
    return "unreadable" if bad else "skipped"


def changes(prs: list[dict], since: str) -> dict:
    """Every change that started in the window, sorted by how it ended."""
    result: dict = {k: [] for k in ENDINGS}
    unparsed = reviews = 0
    caps: set[int] = set()
    for branch, group in one_change_each(prs):
        if group[0]["created"] < since:
            continue
        rounds = 0
        for pr in group:
            full, bad = full_reviews(pr)
            unparsed += bad
            reviews += len(full) + bad
            rounds += max((r["round"] for r in full), default=0)
            caps.update(r["cap"] for r in full)
        row = {
            "branch": branch,
            "prs": [pr["number"] for pr in group],
            "rounds": rounds,
        }
        result[how_it_ended(group)].append(row)
    if reviews and unparsed / reviews > MAX_UNPARSED:
        raise Unreadable(f"{unparsed} of {reviews} review blocks would not parse")
    if not reviews:
        raise Unreadable("no review-verdict block found in the window")
    return result | {"unparsed": unparsed, "reviews": reviews, "caps": sorted(caps)}


def one_pr_rate(result: dict) -> tuple[int, int]:
    """How many finished changes merged from their first PR, and how many finished."""
    good = sum(1 for c in result["merged"] if len(c["prs"]) == 1)
    return good, len(result["merged"]) + len(result["missed"])


def git_diff(git_dir: str, *options: str) -> str | None:
    """The output of `git diff`, or None if it fails. The reader's own setup must not change it."""
    run = subprocess.run(
        ["git", "-C", git_dir, "diff", "--no-ext-diff", "--no-textconv", "--no-color"]
        + ["--no-relative", "--text", "--find-renames", "-l1000", "--indent-heuristic"]
        + ["--diff-algorithm=default", *options],
        capture_output=True,
        encoding="utf-8",
        errors="replace",
        # GIT_DIFF_OPTS beats -U0, and GIT_DIR beats -C.
        env={name: value for name, value in os.environ.items() if not name.startswith("GIT_")},
    )
    return None if run.returncode else run.stdout


def changed_lines(git_dir: str, old: str, new: str, path: str) -> set[int] | None:
    """The line numbers of `path` at `new` that `old` did not have, or None if git can't tell.

    A renamed file is compared with the file it came from, when git sees the two as one.
    """
    # A commit or a path that starts with "-" must not be read as an option.
    commits = ("--end-of-options", old, new, "--")
    names = git_diff(git_dir, "--name-status", "-z", *commits)
    if names is None:
        return None
    # git writes a rename as R<likeness>, the old name and the new name, each ended by a NUL.
    renamed = re.search(rf"(?:^|\0)R[0-9]+\0([^\0]+)\0{re.escape(path)}\0", names)
    paths = [f":(top,literal){name}" for name in [path, *(renamed.groups() if renamed else ())]]
    out = git_diff(git_dir, "-U0", "--inter-hunk-context=0", *commits, *paths)
    if out is None:
        return None
    lines: set[int] = set()
    for match in HUNK.finditer(out):
        start, length = int(match.group(1)), int(match.group(2) or 1)
        lines.update(range(start, start + length))
    return lines


def fix_made(prs: list[dict], since: str, differ) -> dict:
    """Sort each round 2+ finding: on a line changed since the round before, or not."""
    out = {"fix": 0, "old": 0, "unplaced": 0, "serious_fix": 0, "serious_old": 0, "late_rounds": 0}
    counted = 0
    groups = [group for _, group in one_change_each(prs) if group[0]["created"] >= since]
    for pr in (pr for group in groups for pr in group):
        full, _ = full_reviews(pr)
        for i, review in enumerate(full):
            earlier = [r for r in full[:i] if r["round"] < review["round"]]
            if not earlier:
                continue
            out["late_rounds"] += 1
            counted += review["p1"] + review["p2"] + review["p3"]
            findings = [("P3", path, line, line) for path, line in review["listed"]]
            for note in pr["inline"]:
                if (
                    note.get("in_reply_to_id")
                    or note["pull_request_review_id"] != review["review_id"]
                ):
                    continue
                level = FINDING.match(note["body"])
                if not level:
                    continue
                end = note.get("original_line") or note.get("line")
                start = note.get("original_start_line") or note.get("start_line") or end
                if note.get("side") == "LEFT":
                    end = None  # on a deleted line, which is numbered in the old file
                elif note.get("start_side") == "LEFT":
                    start = end
                findings.append((level.group(1), note["path"], start, end))
            for level, path, start, end in findings:
                touched = differ(earlier[-1]["head"], review["head"], path) if end else None
                if touched is None:
                    out["unplaced"] += 1
                    continue
                kind = "fix" if any(n in touched for n in range(start, end + 1)) else "old"
                out[kind] += 1
                if level != "P3":
                    out["serious_" + kind] += 1
    placed = out["fix"] + out["old"]
    out["not_inline"] = max(counted - placed - out["unplaced"], 0)
    if counted and (counted - placed) / counted > MAX_UNPLACED:
        raise Unreadable(f"only {placed} of {counted} late findings could be placed on a line")
    return out


def share(part: int, whole: int) -> str:
    return f"{part} of {whole}" + (f" ({100 * part // whole}%)" if whole else "")


def report(prs: list[dict], since: str, differ, last: int | None) -> str:
    """The text to print. Each line says which changes it covers."""
    result = changes(prs, since)
    merged = result["merged"]
    second = [c for c in merged if len(c["prs"]) > 1]
    rounds = sum(c["rounds"] for c in merged)
    mixed = " (the cap changed: do not compare the rate with an older one)"
    scope = f"the newest {last} finished changes" if last else "all changes"
    lines = [
        f"one-PR rate: {share(*one_pr_rate(result))}",
        f"this and everything below covers {scope} since {since}",
        f"  merged {len(merged)}, of which {len(second)} needed a second PR;"
        f" closed at the cap and never merged {len(result['missed'])}",
        f"  not counted: {len(result['open'])} open, {len(result['skipped'])} closed for another"
        f" reason, {len(result['unreviewed'])} merged with no review"
        if not last
        else f"  not counted: {len(result['unreviewed'])} merged with no review, and any that are"
        " open or closed for another reason",
        f"  not in the rate, because a review could not be read: {len(result['unreadable'])}",
        f"  review rounds of merged changes: {rounds}"
        + (f" ({rounds / len(merged):.1f} each)" if merged else "")
        + f"; of those that needed a second PR: {sum(c['rounds'] for c in second)}",
        f"  review blocks read {result['reviews']}, unreadable {result['unparsed']};"
        f" round caps seen: {', '.join(map(str, result['caps']))}"
        + (mixed if len(result["caps"]) > 1 else ""),
    ]
    if not differ:
        return "\n".join([*lines, "fix-made share: not measured, no --git-dir given"])
    late = fix_made(prs, since, differ)
    serious = late["serious_fix"] + late["serious_old"]
    lines += [
        f"fix-made share: {share(late['fix'], late['fix'] + late['old'])}",
        f"  P1 and P2 only: {share(late['serious_fix'], serious)}",
        f"  from {late['late_rounds']} reviews at round 2 or later; left out, with no line to"
        f" place: {late['unplaced']} inline, {late['not_inline']} given only in a summary",
    ]
    return "\n".join(lines)


def day(text: str) -> str:
    """`text`, if it is a date as YYYY-MM-DD: the only form that sorts like GitHub's times."""
    if datetime.strptime(text, "%Y-%m-%d").strftime("%Y-%m-%d") != text:
        raise ValueError(text)
    return text


def repo_name(text: str) -> str:
    """`text`, if it is OWNER/NAME: it becomes part of an address and of a file name."""
    if not re.fullmatch(r"[\w-][\w.-]*/[\w.-]+", text, re.ASCII):
        raise ValueError(text)
    return text


def positive(text: str) -> int:
    if int(text) < 1:
        raise ValueError(text)
    return int(text)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument("--repo", required=True, type=repo_name)
    parser.add_argument("--since", required=True, type=day)
    parser.add_argument("--last", type=positive)
    parser.add_argument("--fresh", action="store_true")
    parser.add_argument("--git-dir")
    args = parser.parse_args(argv)
    differ = partial(changed_lines, args.git_dir) if args.git_dir else None
    try:
        prs = fetch(args.repo, args.since, args.last, args.fresh)
        print(report(prs, args.since, differ, args.last))
    except Unreadable as problem:
        print(f"cannot measure: {problem}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
