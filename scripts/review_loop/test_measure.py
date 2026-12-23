"""Tests for measure.py. Run: python -m pytest scripts/review_loop

The diff tests build a real git repo in a temp folder. Only the `gh` calls are faked.
"""

import json
import subprocess
import sys
from pathlib import Path
from types import SimpleNamespace

import measure
import pytest

SINCE = "2030-01-02"


def sha(name):
    return (name * 40)[:40]


def verdict(n, head="0", counts=(0, 0, 0), cap=3, kind="full"):
    p1, p2, p3 = counts
    block = {"kind": kind, "round": n, "cap": cap, "head": sha(head)}
    return json.dumps(block | {"counts": {"p1": p1, "p2": p2, "p3": p3}})


def review(n, head="0", counts=(0, 0, 0), cap=3, kind="full"):
    body = f"text\n```review-verdict\n{verdict(n, head, counts, cap, kind)}\n```\n"
    posted = {"submitted_at": f"2030-01-0{n}T00:00:00Z", "author_association": "OWNER"}
    return posted | {"id": n, "body": body}


def pull(number, branch, state, reviews=(), inline=(), day=2, comments=()):
    end = f"2030-01-{day:02}T12:00:00Z"
    return {
        "number": number,
        "branch": branch,
        "created": f"2030-01-{day:02}T00:00:{number:02}Z",
        "closed": None if state == "open" else end,
        "merged": end if state == "merged" else None,
        "state": state,
        "reviews": list(reviews),
        "comments": list(comments),
        "inline": list(inline),
    }


def note(line, level="P3", review_id=2, **more):
    base = {"pull_request_review_id": review_id, "path": "f.md", "original_line": line}
    return base | {"body": f"**{level}** text"} | more


def rate(prs, last=None):
    return measure.one_pr_rate(measure.changes(prs, SINCE), last)


CAPPED = [review(1), review(2), review(3)]


# The one-PR rate


def test_a_change_closed_at_the_cap_and_reopened_under_a_new_name_is_a_miss():
    prs = [pull(1, "x", "closed", CAPPED), pull(2, "x-again", "merged", [review(1)])]
    assert rate(prs) == (1, 2)


def test_a_second_pr_from_the_same_branch_is_one_change_and_a_miss():
    prs = [pull(2, "x", "merged", [review(1)]), pull(1, "x", "closed", CAPPED)]
    result = measure.changes(prs, SINCE)
    assert [(c["prs"], c["rounds"]) for c in result["merged"]] == [([1, 2], 4)]
    assert rate(prs) == (0, 1)


def test_a_branch_name_used_again_after_a_merge_is_a_new_change():
    prs = [pull(1, "x", "merged", [review(1)]), pull(2, "x", "merged", [review(1)])]
    assert rate(prs) == (2, 2)
    prs = [
        pull(1, "x", "merged", [review(1)]),
        pull(2, "x", "closed", CAPPED),
        pull(3, "x", "merged", [review(1)]),
        pull(4, "x", "merged", [review(1)]),
    ]
    assert [c["prs"] for c in measure.changes(prs, SINCE)["merged"]] == [[1], [2, 3], [4]]


def test_a_pr_still_open_does_not_make_its_change_the_newest():
    prs = [
        pull(1, "x", "open", day=3),
        pull(2, "x", "merged", [review(1)], day=3),
        pull(3, "y", "merged", [review(1)], day=5),
    ]
    assert rate(prs, 1) == (1, 1)


def test_the_cap_that_counts_is_the_newest_reviews():
    raised = [review(1), review(2), review(3, cap=4)]
    assert rate([pull(1, "x", "closed", raised)]) == (0, 0)


def test_changes_that_did_not_finish_are_not_counted():
    prs = [
        pull(1, "early", "closed", [review(1), review(2)]),
        pull(2, "never-reviewed", "closed"),
        pull(3, "working", "closed", CAPPED),
        pull(4, "working", "open"),
        pull(5, "no-review", "merged"),
        pull(6, "good", "merged", [review(1)]),
    ]
    result = measure.changes(prs, SINCE)
    assert [c["branch"] for c in result["skipped"]] == ["early", "never-reviewed"]
    assert [c["branch"] for c in result["open"]] == ["working"]
    assert [c["branch"] for c in result["unreviewed"]] == ["no-review"]
    assert rate(prs) == (1, 1)


def test_the_window_starts_with_the_first_pr_of_a_change():
    prs = [
        pull(1, "old", "closed", CAPPED, day=1),
        pull(2, "old", "merged", [review(1)]),
        pull(3, "new", "merged", [review(1)]),
    ]
    assert [c["branch"] for c in measure.changes(prs, SINCE)["merged"]] == ["new"]
    assert rate([pull(1, "x", "merged", [review(1)]) | {"created": SINCE}]) == (1, 1)


def test_the_newest_n_are_picked_by_when_they_finished():
    prs = [
        pull(1, "late", "merged", [review(1)], day=9),
        pull(2, "miss", "closed", CAPPED, day=8),
        pull(3, "early", "merged", [review(1)], day=3),
    ]
    assert rate(prs, 2) == (1, 2)
    assert rate(prs, 1) == (1, 1)
    assert rate(prs) == (2, 3)


def test_a_change_finishes_when_its_last_pr_does():
    prs = [
        pull(1, "x", "closed", CAPPED, day=3),
        pull(2, "x", "merged", [review(1)], day=9),
        pull(3, "y", "merged", [review(1)], day=5),
    ]
    assert rate(prs, 1) == (0, 1)


# Reading the review blocks


def broken(body):
    return review(1) | {"id": 9, "body": body}


@pytest.mark.parametrize(
    "body",
    [
        "```review-verdict\n{not json}\n```",
        "```review-verdict\n[]\n```",
        "```review-verdict\n{}\n```",
        "```review-verdict without an end",
        f"```review-verdict\n{verdict('one')}\n```",
    ],
)
def test_a_block_that_does_not_parse_is_counted_and_stops_the_run(body):
    assert measure.full_reviews(pull(1, "x", "merged", [broken(body)])) == ([], 1)
    with pytest.raises(measure.Unreadable, match="1 of 2 review blocks would not parse"):
        measure.changes([pull(1, "x", "merged", [broken(body), review(1)])], SINCE)


def test_one_unreadable_block_in_ten_is_still_measured():
    good = [pull(n, f"b{n}", "merged", [review(1)]) for n in range(1, 10)]
    bad = pull(10, "b10", "merged", [broken("```review-verdict\n{}\n```")])
    result = measure.changes([*good, bad], SINCE)
    assert (result["unparsed"], result["reviews"]) == (1, 10)


def test_every_unreadable_block_counts():
    bad = broken("```review-verdict\n{}\n```")
    assert measure.full_reviews(pull(1, "x", "merged", [bad, bad])) == ([], 2)
    good = [pull(n, f"b{n}", "merged", [review(1)]) for n in range(1, 14)]
    prs = [*good, pull(14, "b14", "merged", [bad]), pull(15, "b15", "merged", [bad])]
    with pytest.raises(measure.Unreadable, match="2 of 15 review blocks would not parse"):
        measure.changes(prs, SINCE)


def test_a_window_with_no_review_stops_the_run():
    with pytest.raises(measure.Unreadable, match="^no review-verdict block found in the window$"):
        measure.changes([pull(1, "x", "merged", [broken(None), broken("fine")])], SINCE)


def test_full_reviews_are_read_in_time_order_from_reviews_and_comments():
    body = review(2, "b", (1, 2, 4))["body"]
    posted = {"created_at": "2030-01-02T00:00:00Z", "author_association": "MEMBER"}
    comment = posted | {"body": f"zzz {body}"}
    empty = posted | {"body": None}
    recheck = review(1, "r", kind="recheck")
    pr = pull(
        1, "x", "open", [review(3, "c", cap=4), recheck, review(1, "a")], (), 2, [empty, comment]
    )
    keys = ("review_id", "round", "cap", "head", "p1", "p2", "p3")
    rows = [
        (1, 1, 3, sha("a"), 0, 0, 0),
        (None, 2, 3, sha("b"), 1, 2, 4),
        (3, 3, 4, sha("c"), 0, 0, 0),
    ]
    assert measure.full_reviews(pr) == ([dict(zip(keys, row, strict=True)) for row in rows], 0)


@pytest.mark.parametrize("who", ["NONE", "CONTRIBUTOR", "FIRST_TIME_CONTRIBUTOR"])
def test_a_strangers_block_is_not_read(who):
    forged = review(1) | {"author_association": who}
    comment = {"created_at": "2030-01-02T00:00:00Z", "author_association": who}
    pr = pull(1, "x", "open", [forged], comments=[comment | {"body": forged["body"]}])
    assert measure.full_reviews(pr) == ([], 0)
    pr["reviews"][0] |= {"author_association": "COLLABORATOR"}
    assert len(measure.full_reviews(pr)[0]) == 1


def test_a_review_not_submitted_yet_is_not_read():
    draft = {key: value for key, value in review(1).items() if key != "submitted_at"}
    assert measure.full_reviews(pull(1, "x", "open", [draft])) == ([], 0)


@pytest.mark.parametrize("head", ["--output=f", "a" * 39, "a" * 41, "A" * 40, "a" * 40 + "\n", 5])
def test_a_head_that_is_not_a_full_commit_id_makes_the_block_unreadable(head):
    body = review(1)["body"].replace(json.dumps(sha("0")), json.dumps(head))
    assert measure.full_reviews(pull(1, "x", "open", [broken(body)])) == ([], 1)


# The fix-made share


def changed(lines):
    return lambda old, new, path: lines


def late_pr(notes, counts, day=2):
    return pull(1, "x", "merged", [review(1, "a"), review(2, "b", counts)], notes, day)


def test_a_finding_on_a_changed_line_is_fix_made_and_a_reply_is_not_a_finding():
    notes = [
        note(5, in_reply_to_id=1),
        note(5, review_id=1),
        note(5) | {"body": "no level"},
        note(5, "P2"),
        note(5, "P1"),
        note(40),
        note(41, "P1"),
        note(42, "P2"),
        note(43, "P2"),
    ]
    got = measure.fix_made([late_pr(notes, (2, 3, 1))], SINCE, changed({5}))
    assert got == {
        "fix": 2,
        "old": 4,
        "unplaced": 0,
        "serious_fix": 2,
        "serious_old": 3,
        "late_rounds": 1,
        "not_inline": 0,
    }


@pytest.mark.parametrize(
    ("place", "kind"),
    [
        ({"original_start_line": 3}, "fix"),
        ({"original_start_line": 5}, "old"),
        ({"original_line": None, "line": 4}, "fix"),
        ({"original_line": None, "line": 6, "start_line": 4}, "fix"),
        ({"original_line": 4}, "fix"),
        ({"original_line": 3}, "old"),
        ({}, "old"),
    ],
)
def test_a_finding_covers_every_line_from_its_start_to_its_end(place, kind):
    got = measure.fix_made([late_pr([note(6) | place], (0, 0, 1))], SINCE, changed({4}))
    assert (got["fix"], got["old"]) == ((1, 0) if kind == "fix" else (0, 1))


def test_the_heads_compared_are_this_round_and_the_newest_one_of_an_earlier_round():
    asked = []

    def differ(old, new, path):
        asked.append((old, new, path))
        return {5}

    again = review(3, "c2", (0, 0, 1)) | {"id": 33, "submitted_at": "2030-01-04T00:00:00Z"}
    reviews = [review(1, "a"), review(2, "b"), review(3, "c"), again]
    measure.fix_made([pull(1, "x", "open", reviews, [note(5, review_id=33)])], SINCE, differ)
    assert asked == [(sha("b"), sha("c2"), "f.md")]


def test_only_reviews_after_the_first_round_in_the_window_are_read():
    first = pull(1, "x", "merged", [review(1, counts=(0, 0, 9))], [note(5, review_id=1)])
    alone = pull(2, "y", "merged", [review(2, counts=(0, 0, 9))], [note(5)])
    old = late_pr([note(5)], (0, 0, 9), day=1)
    got = measure.fix_made([old, first, alone, late_pr([note(5)], (0, 0, 1))], SINCE, changed({5}))
    assert (got["late_rounds"], got["fix"], got["not_inline"]) == (1, 1, 0)
    on_the_day = late_pr([note(5)], (0, 0, 1)) | {"created": SINCE}
    assert measure.fix_made([on_the_day], SINCE, changed({5}))["fix"] == 1


def test_a_later_pr_of_a_change_that_started_before_the_window_is_not_read():
    first = pull(3, "x", "closed", CAPPED, day=1)
    got = measure.fix_made([first, late_pr([note(5)], (0, 0, 1))], SINCE, changed({5}))
    assert got["late_rounds"] == 0


@pytest.mark.parametrize(
    ("body", "found"),
    [
        ("**P2** text", 1),
        ("> [!NOTE]\n> **AI** wrote this.\n\n**P2** text", 1),
        ("> [!NOTE]\r\n> note\r\n\r\nP2 behaviour. text", 1),
        ("text, then **P2**", 0),
        ("P4 text", 0),
        ("P25 text", 0),
    ],
)
def test_a_finding_opens_with_its_level_after_any_quoted_header(body, found):
    notes = [note(5) | {"body": body}, note(6)]
    got = measure.fix_made([late_pr(notes, (0, 1, 0))], SINCE, changed({5}))
    assert got["serious_fix"] == found


def test_findings_without_a_line_are_left_out_and_reported():
    notes = [note(None), note(None), note(5), note(6), note(5)]
    got = measure.fix_made([late_pr(notes, (0, 0, 6))], SINCE, changed({5}))
    assert (got["fix"], got["old"], got["unplaced"], got["not_inline"]) == (2, 1, 2, 1)


def test_more_inline_findings_than_the_review_counted_leaves_none_over():
    got = measure.fix_made([late_pr([note(5), note(6)], (0, 0, 1))], SINCE, changed({5}))
    assert (got["fix"], got["old"], got["not_inline"]) == (1, 1, 0)


def test_no_line_for_more_than_half_the_findings_stops_the_run():
    with pytest.raises(measure.Unreadable, match="only 1 of 3 late findings could be placed"):
        measure.fix_made([late_pr([note(5)], (1, 1, 1))], SINCE, changed({5}))
    with pytest.raises(measure.Unreadable, match="only 0 of 1 "):
        measure.fix_made([late_pr([note(5)], (0, 0, 1))], SINCE, changed(None))


# The lines git changed


@pytest.fixture
def clone(tmp_path):
    def git(*args):
        run = ["git", "-C", str(tmp_path), "-c", "user.name=T", "-c", "user.email=t@example.com"]
        return subprocess.run(
            [*run, *args], check=True, capture_output=True, text=True
        ).stdout.strip()

    def save(text, encoding="utf-8"):
        (tmp_path / "f.md").write_text(text, encoding=encoding, newline="\n")
        (tmp_path / "other.md").write_text(text * 2, encoding="utf-8", newline="\n")
        git("add", ".")
        tree = git("write-tree")
        return git("commit-tree", tree, "-m", "x")

    git("init", "-q")
    return SimpleNamespace(path=str(tmp_path), save=save, git=git)


def test_changed_lines_are_the_new_files_line_numbers(clone):
    old = clone.save("1\n2\n3\n4\n5\n6\n7\n")
    new = clone.save("1\ntwo\n3\n4\nx\ny\n5\n7\n")
    assert measure.changed_lines(clone.path, old, new, "f.md") == {2, 5, 6}


def test_a_line_that_is_not_utf8_is_still_counted(clone):
    old, new = clone.save("1\n"), clone.save("1\n\xff\n", "latin-1")
    assert measure.changed_lines(clone.path, old, new, "f.md") == {2}


def test_a_head_the_clone_does_not_have_gives_no_answer(clone):
    old = clone.save("1\n")
    assert measure.changed_lines(clone.path, old, "0" * 40, "f.md") is None


def test_the_readers_git_settings_do_not_change_the_lines(clone):
    old = clone.save("1\n2\n3\n4\n")
    new = clone.save("1\ntwo\n3\nfour\n")
    (Path(clone.path) / ".gitattributes").write_text("*.md diff=quiet\n", encoding="utf-8")
    for setting in (
        ("color.ui", "always"),
        ("diff.external", "echo"),
        ("diff.quiet.textconv", "echo"),
        ("diff.interHunkContext", "9"),
    ):
        clone.git("config", *setting)
        assert measure.changed_lines(clone.path, old, new, "f.md") == {2, 4}, setting
        clone.git("config", "--unset", setting[0])


def test_the_path_is_read_from_the_top_of_the_repo_and_as_typed(clone):
    old, new = clone.save("1\n"), clone.save("1\n2\n")
    inside = Path(clone.path) / "folder"
    inside.mkdir()
    assert measure.changed_lines(str(inside), old, new, "f.md") == {2}
    assert measure.changed_lines(clone.path, old, new, "*.md") == set()


def test_a_file_marked_as_binary_is_still_compared(clone):
    old, new = clone.save("1\n2\n"), clone.save("1\ntwo\n")
    (Path(clone.path) / ".gitattributes").write_text("*.md -diff\n", encoding="utf-8")
    assert measure.changed_lines(clone.path, old, new, "f.md") == {2}


def test_a_clone_named_by_its_subfolder_is_read_whole(clone):
    old, new = clone.save("1\n2\n"), clone.save("1\ntwo\n")
    inside = Path(clone.path) / "folder"
    inside.mkdir()
    clone.git("config", "diff.relative", "true")
    assert measure.changed_lines(str(inside), old, new, "f.md") == {2}


@pytest.mark.parametrize(
    "name, value",
    [
        ("GIT_DIFF_OPTS", "--unified=3"),
        ("GIT_DIR", "nowhere"),
        ("GIT_LITERAL_PATHSPECS", "1"),
    ],
)
def test_the_readers_git_variables_do_not_change_the_lines(clone, monkeypatch, name, value):
    old, new = clone.save("1\n2\n3\n"), clone.save("1\ntwo\n3\n")
    monkeypatch.setenv(name, value)
    assert measure.changed_lines(clone.path, old, new, "f.md") == {2}


def test_a_renamed_file_is_compared_with_the_one_it_came_from(clone):
    before = "".join(f"line {n}\n" for n in range(1, 21))
    after = before.replace("line 10\n", "ten\n")
    old = clone.save(before)
    (Path(clone.path) / "other.md").unlink()
    clone.git("mv", "f.md", "new name.md")
    (Path(clone.path) / "new name.md").write_text(after, encoding="utf-8", newline="\n")
    clone.git("add", "-A")
    new = clone.git("commit-tree", clone.git("write-tree"), "-m", "x")
    clone.git("config", "diff.renames", "false")
    assert measure.changed_lines(clone.path, old, new, "new name.md") == {10}


def test_a_low_rename_limit_does_not_hide_a_rename(clone):
    folder = Path(clone.path)
    files = {name: "".join(f"{name} {n}\n" for n in range(1, 21)) for name in ("a", "b")}
    for name, text in files.items():
        (folder / name).write_text(text, encoding="utf-8", newline="\n")
    old = clone.save("1\n")
    for name, text in files.items():
        (folder / name).unlink()
        edited = text.replace(f"{name} 10\n", "ten\n")
        (folder / f"new {name}").write_text(edited, encoding="utf-8", newline="\n")
    new = clone.save("1\n")
    clone.git("config", "diff.renameLimit", "1")
    assert measure.changed_lines(clone.path, old, new, "new a") == {10}


@pytest.mark.parametrize(
    ("setting", "value", "old", "new", "lines"),
    [
        (
            "diff.indentHeuristic",
            "false",
            "#\na\n\n#\nc\n\n",
            "#\na\n\n#\nb\n\n#\nc\n\n",
            {4, 5, 6},
        ),
        (
            "diff.algorithm",
            "patience",
            *("\n".join(x) + "\n" for x in ("bacaddu", "uddbada")),
            {1, 2, 3, 7},
        ),
    ],
)
def test_settings_that_place_a_change_do_not_move_it(clone, setting, value, old, new, lines):
    commits = clone.save(old), clone.save(new)
    plain = measure.changed_lines(clone.path, *commits, "f.md")
    clone.git("config", setting, value)
    assert measure.changed_lines(clone.path, *commits, "f.md") == plain == lines


def test_a_new_file_is_changed_on_every_line(clone):
    old = clone.save("1\n")
    (Path(clone.path) / "new.md").write_text("a\nb\n", encoding="utf-8", newline="\n")
    clone.git("add", ".")
    new = clone.git("commit-tree", clone.git("write-tree"), "-m", "x")
    assert measure.changed_lines(clone.path, old, new, "new.md") == {1, 2}


def test_a_head_is_never_read_as_an_option(clone):
    commit = clone.save("1\n")
    target = Path(clone.path) / "written.txt"
    assert measure.changed_lines(clone.path, f"--output={target}", commit, "f.md") is None
    assert not target.exists()


def test_lines_are_unknown_when_git_lists_the_files_and_then_fails(monkeypatch):
    replies = iter(["M\0f.md\0", None])
    monkeypatch.setattr(measure, "git_diff", lambda *_: next(replies))
    assert measure.changed_lines("clone", "a", "b", "f.md") is None


# Reading GitHub


def test_fetch_reads_every_page_of_every_pull_request(monkeypatch):
    raw = {
        "head": {"ref": "x", "label": "o:x"},
        "created_at": "c",
        "closed_at": "d",
        "merged_at": None,
        "state": "closed",
    }
    answers = {
        "repos/o/r/pulls?state=all&per_page=100": [
            [raw | {"number": 1}],
            [raw | {"number": 2, "merged_at": "m"}],
        ]
    }

    def run(command, **options):
        assert command[:4] == ["gh", "api", "--paginate", "--slurp"]
        assert options == {"capture_output": True, "encoding": "utf-8"}
        pages = answers.get(command[4], [[command[4]], []])
        return SimpleNamespace(returncode=0, stdout=json.dumps(pages), stderr="")

    monkeypatch.setattr(measure.subprocess, "run", run)
    first, second = measure.fetch("o/r")
    assert first == {
        "number": 1,
        "branch": "o:x",
        "created": "c",
        "closed": "d",
        "merged": None,
        "state": "closed",
        "reviews": ["repos/o/r/pulls/1/reviews?per_page=100"],
        "comments": ["repos/o/r/issues/1/comments?per_page=100"],
        "inline": ["repos/o/r/pulls/1/comments?per_page=100"],
    }
    assert (second["number"], second["merged"], second["state"]) == (2, "m", "merged")


def test_a_failed_call_stops_the_run(monkeypatch, capsys):
    failed = SimpleNamespace(returncode=1, stdout="", stderr="no access\n")
    monkeypatch.setattr(measure.subprocess, "run", lambda *a, **k: failed)
    assert measure.main(["--repo", "o/r", "--since", SINCE]) == 2
    out, err = capsys.readouterr()
    wanted = "cannot measure: gh api repos/o/r/pulls?state=all&per_page=100: no access\n"
    assert (out, err) == ("", wanted)


# The report


def sample():
    late = [review(1, "a"), review(2, "b", (0, 2, 2), cap=4)]
    return [
        pull(1, "x", "closed", CAPPED, day=3),
        pull(2, "x", "merged", [review(1)], day=4),
        pull(3, "y", "merged", late, [note(5, "P2"), note(8, "P2"), note(9)], day=5),
        pull(4, "z", "closed", CAPPED, day=6),
        pull(5, "w", "open", day=7),
        pull(6, "v", "merged", day=7),
        pull(7, "u", "closed", [review(1)], day=7),
    ]


def test_the_report_says_what_each_line_covers(monkeypatch, capsys):
    monkeypatch.setattr(measure, "fetch", lambda repo: sample() if repo == "o/r" else None)
    asked = []

    def lines(git_dir, old, new, path):
        asked.append((git_dir, old, new, path))
        return {5}

    monkeypatch.setattr(measure, "changed_lines", lines)
    options = ["--repo", "o/r", "--since", SINCE, "--last", "2", "--git-dir", "clone"]
    assert measure.main(options) == 0
    assert capsys.readouterr().out.splitlines() == [
        "one-PR rate, newest 2 finished changes: 1 of 2 (50%)",
        "one-PR rate, all changes since 2030-01-02: 1 of 3 (33%)",
        "everything below covers all changes since 2030-01-02",
        "  merged 2, of which 1 needed a second PR; closed at the cap and never merged 1",
        "  not counted: 1 open, 1 closed for another reason, 1 merged with no review",
        "  review rounds of merged changes: 6 (3.0 each); of those that needed a second PR: 4",
        "  review blocks read 10, unreadable 0; round caps seen: 3, 4"
        " (the cap changed: do not compare the rate with an older one)",
        "fix-made share: 1 of 3 (33%)",
        "  P1 and P2 only: 1 of 2 (50%)",
        "  from 5 reviews at round 2 or later; left out, with no line to place:"
        " 0 inline, 1 not read as inline",
    ]
    assert set(asked) == {("clone", sha("a"), sha("b"), "f.md")}


def test_a_share_is_given_in_whole_percent():
    assert [measure.share(*pair) for pair in ((2, 2), (2, 3), (0, 0))] == [
        "2 of 2 (100%)",
        "2 of 3 (66%)",
        "0 of 0",
    ]


def test_without_a_clone_only_the_rate_is_measured(monkeypatch, capsys):
    monkeypatch.setattr(measure, "fetch", lambda repo: [pull(1, "x", "open", [review(1)])])
    assert measure.main(["--repo", "o/r", "--since", SINCE]) == 0
    assert capsys.readouterr().out.splitlines() == [
        "one-PR rate, all changes since 2030-01-02: 0 of 0",
        "everything below covers all changes since 2030-01-02",
        "  merged 0, of which 0 needed a second PR; closed at the cap and never merged 0",
        "  not counted: 1 open, 0 closed for another reason, 0 merged with no review",
        "  review rounds of merged changes: 0; of those that needed a second PR: 0",
        "  review blocks read 1, unreadable 0; round caps seen: 3",
        "fix-made share: not measured, no --git-dir given",
    ]


@pytest.mark.parametrize("options", [[], ["--repo", "o/r"], ["--since", SINCE]])
def test_the_repo_and_the_window_must_be_named(options):
    with pytest.raises(SystemExit) as stop:
        measure.main(options)
    assert stop.value.code == 2


@pytest.mark.parametrize(
    "option",
    [["--since", "01/02/2030"], ["--since", "2030-1-2"], ["--last", "0"], ["--last", "-1"]],
)
def test_a_date_or_a_count_that_would_mislead_is_refused(option, monkeypatch, capsys):
    monkeypatch.setattr(measure, "fetch", lambda repo: sample())
    with pytest.raises(SystemExit) as stop:
        measure.main(["--repo", "o/r", "--since", SINCE, *option])
    assert stop.value.code == 2
    assert (
        f"invalid {'day' if option[0] == '--since' else 'positive'} value"
        in capsys.readouterr().err
    )


def test_the_newest_one_change_can_be_asked_for(monkeypatch, capsys):
    monkeypatch.setattr(measure, "fetch", lambda repo: sample())
    assert measure.main(["--repo", "o/r", "--since", SINCE, "--last", "1"]) == 0
    assert "newest 1 finished changes: 0 of 1" in capsys.readouterr().out


def test_run_as_a_script_its_help_is_the_text_at_the_top():
    command = [sys.executable, measure.__file__, "--help"]
    run = subprocess.run(command, capture_output=True, encoding="utf-8")
    assert run.returncode == 0
    assert measure.__doc__.splitlines()[2:6] == run.stdout.split("Print two")[1].splitlines()[2:6]
