"""Print two numbers about how one GitHub repo's pull requests get through review.

The one-PR rate: of the changes that finished, how many merged from their first pull request.
A change is every PR opened from one head branch, up to the merge. It finished when a PR merged,
or when its last PR was closed at the round cap and none is open. The second kind is a miss.

The fix-made share: of the findings posted in round 2 or later, how many sit on a line that
changed since the round before. A high share says the fixes bring in the next findings.

Both read the `review-verdict` JSON block that the reviewer ends each review with. Anyone can post
on a public repo, so only blocks from its owner, members and collaborators count. The script only
reads: `gh api` GET calls, and `git diff` in a clone you name.

    git clone --bare https://github.com/OWNER/NAME.git CLONE
    git -C CLONE fetch origin "+refs/pull/*/head:refs/pull/*/head"
    python scripts/review_loop/measure.py --repo OWNER/NAME --since 2026-12-07 --git-dir CLONE

`--repo` is the repo on GitHub, as OWNER/NAME. `--since` is a UTC date: only changes whose first
PR was opened on or after it count. `--last N` also gives the one-PR rate of the newest N finished
changes. Without `--git-dir`, a clone that holds the PR heads, the fix-made share is not measured.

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

VERDICT = re.compile(r"```review-verdict\s*\n(.*?)\n```", re.S)
FINDING = re.compile(r"(?:>.*\n|\s)*(?:\*\*)?(P[123])\b")  # a quoted header may come first
HUNK = re.compile(r"^@@ -\S+ \+(\d+)(?:,(\d+))? @@", re.M)
SHA = re.compile(r"[0-9a-f]{40}")
TRUSTED = {"OWNER", "MEMBER", "COLLABORATOR"}  # a stranger's block must not move the numbers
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


def fetch(repo: str) -> list[dict]:
    """Every PR of the repo with its reviews, comments and inline comments."""
    pulls = gh(f"repos/{repo}/pulls?state=all&per_page=100")

    def one(pull: dict) -> dict:
        n = pull["number"]
        return {
            "number": n,
            "branch": pull["head"]["label"],  # owner:branch, so two forks' `patch-1` differ
            "created": pull["created_at"],
            "closed": pull["closed_at"],
            "merged": pull["merged_at"],
            "state": "merged" if pull["merged_at"] else pull["state"],
            "reviews": gh(f"repos/{repo}/pulls/{n}/reviews?per_page=100"),
            "comments": gh(f"repos/{repo}/issues/{n}/comments?per_page=100"),
            "inline": gh(f"repos/{repo}/pulls/{n}/comments?per_page=100"),
        }

    with ThreadPoolExecutor(6) as pool:
        return list(pool.map(one, pulls))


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


def changes(prs: list[dict], since: str) -> dict:
    """Every change that started in the window, sorted by how it ended."""
    merged, missed, skipped, open_now, unreviewed = [], [], [], [], []
    unparsed = reviews = 0
    caps: set[int] = set()
    for branch, group in one_change_each(prs):
        if group[0]["created"] < since:
            continue
        rounds, last = 0, []
        for pr in group:
            last, bad = full_reviews(pr)
            unparsed += bad
            reviews += len(last) + bad
            rounds += max((r["round"] for r in last), default=0)
            caps.update(r["cap"] for r in last)
        states = {pr["state"] for pr in group}
        row = {
            "branch": branch,
            "prs": [pr["number"] for pr in group],
            "rounds": rounds,
            "done": max(pr["closed"] or "" for pr in group),
        }
        at_cap = bool(last) and max(r["round"] for r in last) >= last[-1]["cap"]
        if "merged" in states:
            (merged if rounds else unreviewed).append(row)
        elif "open" in states:
            open_now.append(row)
        elif at_cap:
            missed.append(row)  # closed at the cap and never came back
        else:
            skipped.append(row)  # closed for another reason: not counted
    if reviews and unparsed / reviews > MAX_UNPARSED:
        raise Unreadable(f"{unparsed} of {reviews} review blocks would not parse")
    if not reviews:
        raise Unreadable("no review-verdict block found in the window")
    return {
        "merged": merged,
        "missed": missed,
        "skipped": skipped,
        "open": open_now,
        "unreviewed": unreviewed,
        "unparsed": unparsed,
        "reviews": reviews,
        "caps": sorted(caps),
    }


def one_pr_rate(result: dict, last: int | None) -> tuple[int, int]:
    """How many finished changes merged from their first PR, and how many finished."""
    done = sorted(result["merged"] + result["missed"], key=lambda c: c["done"])
    if last:
        done = done[-last:]
    missed = {id(c) for c in result["missed"]}
    good = sum(1 for c in done if len(c["prs"]) == 1 and id(c) not in missed)
    return good, len(done)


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
                touched = differ(earlier[-1]["head"], review["head"], note["path"]) if end else None
                if touched is None:
                    out["unplaced"] += 1
                    continue
                kind = "fix" if any(n in touched for n in range(start, end + 1)) else "old"
                out[kind] += 1
                if level.group(1) != "P3":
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
    lines = []
    if last:
        rate = share(*one_pr_rate(result, last))
        lines.append(f"one-PR rate, newest {last} finished changes: {rate}")
    lines += [
        f"one-PR rate, all changes since {since}: {share(*one_pr_rate(result, None))}",
        f"everything below covers all changes since {since}",
        f"  merged {len(merged)}, of which {len(second)} needed a second PR;"
        f" closed at the cap and never merged {len(result['missed'])}",
        f"  not counted: {len(result['open'])} open, {len(result['skipped'])} closed for another"
        f" reason, {len(result['unreviewed'])} merged with no review",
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
        f" place: {late['unplaced']} inline, {late['not_inline']} not read as inline",
    ]
    return "\n".join(lines)


def day(text: str) -> str:
    """`text`, if it is a date as YYYY-MM-DD: the only form that sorts like GitHub's times."""
    if datetime.strptime(text, "%Y-%m-%d").strftime("%Y-%m-%d") != text:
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
    parser.add_argument("--repo", required=True)
    parser.add_argument("--since", required=True, type=day)
    parser.add_argument("--last", type=positive)
    parser.add_argument("--git-dir")
    args = parser.parse_args(argv)
    differ = partial(changed_lines, args.git_dir) if args.git_dir else None
    try:
        print(report(fetch(args.repo), args.since, differ, args.last))
    except Unreadable as problem:
        print(f"cannot measure: {problem}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
