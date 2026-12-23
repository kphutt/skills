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
home_cache = measure.CACHE  # the tests below use another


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


def rate(prs):
    return measure.one_pr_rate(measure.changes(prs, SINCE))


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


@pytest.mark.parametrize(
    ("state", "reviews", "ending"),
    [
        ("closed", [review(1), review(2), broken("```review-verdict\n{}\n```")], "unreadable"),
        ("closed", [*CAPPED, broken("```review-verdict\n{}\n```")], "missed"),
        ("merged", [broken("```review-verdict\n{}\n```")], "unreadable"),
        ("merged", [review(1), broken("```review-verdict\n{}\n```")], "merged"),
        ("open", [broken("```review-verdict\n{}\n```")], "open"),
        ("closed", [review(1)], "skipped"),
    ],
)
def test_a_change_whose_deciding_review_cannot_be_read_is_listed_as_that(state, reviews, ending):
    good = [pull(n, f"b{n}", "merged", [review(1)]) for n in range(1, 12)]
    result = measure.changes([*good, pull(12, "last", state, reviews)], SINCE)
    assert [k for k in measure.ENDINGS if any(c["branch"] == "last" for c in result[k])] == [ending]


def test_a_closed_change_goes_by_its_last_pull_request():
    prs = [pull(1, "x", "closed", CAPPED), pull(2, "x", "closed", [review(1)])]
    result = measure.changes(prs, SINCE)
    assert [c["prs"] for c in result["skipped"]] == [[1, 2]]
    assert [c["rounds"] for c in result["skipped"]] == [4]


def test_a_change_with_no_review_has_no_rounds():
    prs = [pull(1, "x", "merged", [review(1)]), pull(2, "y", "merged")]
    assert [c["rounds"] for c in measure.changes(prs, SINCE)["unreviewed"]] == [0]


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
    keys = ("review_id", "round", "cap", "head", "p1", "p2", "p3", "listed")
    rows = [
        (1, 1, 3, sha("a"), 0, 0, 0, []),
        (None, 2, 3, sha("b"), 1, 2, 4, []),
        (3, 3, 4, sha("c"), 0, 0, 0, []),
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


@pytest.mark.parametrize(
    ("place", "got"),
    [
        ({"side": "LEFT"}, (0, 0, 1)),
        ({"side": "RIGHT"}, (1, 0, 0)),
        ({"original_line": 6, "original_start_line": 5, "start_side": "LEFT"}, (0, 1, 0)),
        ({"original_line": 6, "original_start_line": 5, "start_side": "RIGHT"}, (1, 0, 0)),
    ],
)
def test_a_line_number_from_the_old_file_is_not_looked_up_in_the_new_one(place, got):
    notes = [note(5) | place, note(9), note(9)]
    late = measure.fix_made([late_pr(notes, (0, 0, 3))], SINCE, changed({5}))
    assert (late["fix"], late["old"] - 2, late["unplaced"]) == got


def test_a_p3_listed_only_in_the_verdict_is_placed_by_its_file_and_line():
    places = ["a.md:5", "b:c.md:6", "PR-body:5", "a.md", "a.md:x", None]
    entries = [{"kind": "prose", "loc": place} for place in places]
    asked = []

    def differ(old, new, path):
        asked.append((old, new, path))
        return {5}

    def late(cap_p3):
        block = json.loads(verdict(2, "b", (0, 0, 7))) | {"cap_p3": cap_p3}
        body = f"```review-verdict\n{json.dumps(block)}\n```"
        last = review(2) | {"body": body}
        notes = [note(5), note(5), note(5)]
        prs = [pull(1, "x", "merged", [review(1, "a"), last], notes)]
        found = measure.fix_made(prs, SINCE, differ)
        return found["fix"], found["old"], found["not_inline"], found["serious_fix"]

    with pytest.raises(measure.Unreadable, match="only 3 of 7 "):
        late([])
    assert late([*entries, "a.md:5"]) == (4, 1, 2, 0)
    assert {(sha("a"), sha("b"), "a.md"), (sha("a"), sha("b"), "b:c.md")} < set(asked)
    for odd in (None, 5, {"loc": "a.md:5"}):
        with pytest.raises(measure.Unreadable, match="only 3 of 7 "):
            late(odd)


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


def test_the_cache_is_in_the_home_folder():
    assert home_cache == Path.home() / ".cache" / "review-loop"


@pytest.fixture(autouse=True)
def cache(tmp_path, monkeypatch):
    """No test reads or writes the cache in the home folder."""
    monkeypatch.setattr(measure, "CACHE", tmp_path / "cache" / "review-loop")
    return tmp_path / "cache" / "review-loop"


@pytest.fixture
def github(monkeypatch):
    """A fake GitHub. `prs` is what it holds, `calls` every path it was asked for."""
    fake = SimpleNamespace(prs=[], calls=[])

    def run(command, **options):
        assert command[:4] == ["gh", "api", "--paginate", "--slurp"]
        assert options == {"capture_output": True, "encoding": "utf-8"}
        path = command[4]
        fake.calls.append(path)
        if path == "repos/o/r/pulls?state=all&per_page=100":
            items = [
                {
                    "number": p["number"],
                    "head": {"ref": "not this", "label": p["branch"]},
                    "created_at": p["created"],
                    "updated_at": p.get("updated", "then"),
                    "closed_at": p["closed"],
                    "merged_at": p["merged"],
                    "state": "open" if p["state"] == "open" else "closed",
                }
                for p in fake.prs
            ]
        else:
            kinds = {"pulls/{}/reviews": "reviews", "issues/{}/comments": "comments"}
            kinds["pulls/{}/comments"] = "inline"
            (items,) = (
                p[kind]
                for p in fake.prs
                for form, kind in kinds.items()
                if path == f"repos/o/r/{form.format(p['number'])}?per_page=100"
            )
        pages = [[item] for item in items] + [[]]  # one item a page
        return SimpleNamespace(returncode=0, stdout=json.dumps(pages), stderr="")

    monkeypatch.setattr(measure.subprocess, "run", run)
    return fake


def read(github, last=None, **options):
    """The numbers of the PRs that one run measures, and how many calls it made."""
    github.calls.clear()
    prs = measure.fetch("o/r", SINCE, last, **options)
    return sorted(pr["number"] for pr in prs), len(github.calls)


def test_fetch_reads_every_page_of_every_pull_request(github):
    said = {"created_at": "2030-01-02T00:00:00Z", "body": "a"}
    github.prs = [
        pull(1, "o:x", "closed", CAPPED, [note(1), note(2)], comments=[said, said]),
        pull(2, "o:x", "merged", [review(1)]),
    ]
    assert measure.fetch("o/r", SINCE, None) == [pr | {"updated": "then"} for pr in github.prs]


def test_only_the_newest_n_finished_changes_are_read(github):
    github.prs = [pull(n, f"b{n}", "merged", [review(1)], day=n) for n in range(2, 31)]
    assert read(github, 3) == ([28, 29, 30], 1 + 3 * 3)


def test_a_change_outside_the_window_is_not_read(github):
    github.prs = [
        pull(1, "old", "closed", CAPPED, day=1),
        pull(2, "old", "merged", [review(1)]),
        pull(3, "new", "open"),
    ]
    assert read(github) == ([3], 1 + 3)
    github.prs[2]["created"] = SINCE
    assert read(github)[0] == [3]


def test_a_change_that_does_not_count_makes_room_for_an_older_one(github):
    github.prs = [
        pull(1, "good", "merged", [review(1)], day=3),
        pull(2, "older", "merged", [review(1)], day=2),
        pull(3, "miss", "closed", CAPPED, day=4),
        pull(4, "early", "closed", [review(1)], day=5),
        pull(5, "no-review", "merged", day=6),
        pull(6, "working", "open", day=7),
    ]
    # Two rounds of reading: 5 and 4 do not count, so 3 and 1 are read next.
    # 5 is kept for the report, because it merged with no review.
    assert read(github, 2) == ([1, 3, 5], 1 + 4 * 3)


def test_reading_on_keeps_what_counted_and_reads_no_more_than_it_needs(github):
    github.prs = [pull(n, f"b{n}", "merged", [review(1)], day=n) for n in range(2, 9)]
    github.prs.append(pull(9, "no-review", "merged", day=9))
    assert read(github, 2) == ([7, 8, 9], 1 + 3 * 3)
    assert read(github, 1) == ([8, 9], 1)


def test_newer_changes_merged_with_no_review_are_counted_in_the_report(github, capsys):
    renamed = {**review(1), "body": "```another-name\n{}\n```"}
    github.prs = [pull(n, f"b{n}", "merged", [review(1)], day=n) for n in range(2, 7)]
    github.prs += [pull(n, f"b{n}", "merged", [renamed], day=n) for n in range(7, 12)]
    assert measure.main(["--repo", "o/r", "--since", SINCE, "--last", "5"]) == 0
    printed = capsys.readouterr().out.splitlines()
    assert printed[0] == "one-PR rate: 5 of 5 (100%)"
    assert printed[3].startswith("  not counted: 5 merged with no review, and any")


def test_an_open_change_is_not_read_when_the_newest_are_asked_for(github):
    github.prs = [
        pull(1, "x", "merged", [review(1)], day=3),
        pull(2, "y", "closed", CAPPED, day=4),
        pull(3, "y", "open", day=5),
    ]
    assert read(github, 2) == ([1], 1 + 3)


def test_a_change_with_a_pull_request_left_open_goes_by_the_one_that_closed(github):
    github.prs = [
        pull(1, "x", "open", day=2),
        pull(2, "x", "merged", [review(1)], day=3),
        pull(3, "y", "merged", [review(1)], day=5),
    ]
    assert read(github, 1)[0] == [3]


def test_a_finished_change_with_an_unreadable_review_is_kept_and_shown(github, capsys):
    good = [pull(n, f"b{n}", "merged", [review(1)], day=n) for n in range(2, 20)]
    bad = broken("```review-verdict\n{}\n```")
    github.prs = [*good, pull(20, "bad", "closed", [review(1), bad], day=20)]
    assert measure.main(["--repo", "o/r", "--since", SINCE, "--last", "12"]) == 0
    printed = capsys.readouterr().out.splitlines()
    assert printed[0] == "one-PR rate: 11 of 11 (100%)"
    assert "  not in the rate, because a review could not be read: 1" in printed


def test_the_newest_changes_go_by_when_their_last_pr_closed(github):
    github.prs = [
        pull(1, "x", "closed", CAPPED, day=3),
        pull(2, "x", "merged", [review(1)], day=9),
        pull(3, "y", "merged", [review(1)], day=5),
        pull(4, "z", "open", day=4),
    ]
    assert read(github, 1)[0] == [1, 2]
    assert read(github, 9)[0] == [1, 2, 3]


def test_a_second_run_reads_only_what_changed(github):
    github.prs = [pull(n, f"b{n}", "merged", [review(1)]) for n in (1, 2, 3)]
    assert read(github) == ([1, 2, 3], 1 + 3 * 3)
    assert read(github) == ([1, 2, 3], 1)
    github.prs[1] |= {"updated": "now", "reviews": [review(1), review(2)]}
    assert read(github) == ([1, 2, 3], 1 + 3)
    assert github.calls[0] == "repos/o/r/pulls?state=all&per_page=100"
    again = measure.fetch("o/r", SINCE, None)
    assert [len(pr["reviews"]) for pr in again] == [1, 2, 1]
    assert read(github, fresh=True) == ([1, 2, 3], 1 + 3 * 3)
    assert read(github) == ([1, 2, 3], 1)


@pytest.mark.parametrize("text", ["{", "[]", b"\xff"])
def test_a_cache_that_cannot_be_read_is_replaced(github, cache, text):
    github.prs = [pull(1, "x", "merged", [review(1)])]
    cache.mkdir(parents=True)
    file = cache / "o__r.json"
    file.write_bytes(text if isinstance(text, bytes) else text.encode())
    assert read(github) == ([1], 1 + 3)
    assert read(github) == ([1], 1)
    assert [f.name for f in cache.iterdir()] == ["o__r.json"]


def test_a_run_that_stops_half_way_keeps_what_it_read(github, monkeypatch):
    github.prs = [pull(1, "x", "merged", [review(1)]), pull(2, "y", "merged", [review(1)])]
    whole = measure.gh

    def limited(path):
        if "/2/" in path:
            raise measure.Unreadable("rate limit")
        return whole(path)

    monkeypatch.setattr(measure, "gh", limited)
    with pytest.raises(measure.Unreadable):
        measure.fetch("o/r", SINCE, None)
    monkeypatch.setattr(measure, "gh", whole)
    assert read(github) == ([1, 2], 1 + 3)


@pytest.mark.parametrize("name", ["o", "o/r/s", "../r", "-o/r?x", "o/r\n", "o\\p/r"])
def test_a_repo_that_is_not_owner_and_name_is_refused(name, capsys):
    with pytest.raises(SystemExit) as stop:
        measure.main([f"--repo={name}", "--since", SINCE])
    assert stop.value.code == 2
    assert "invalid repo_name value" in capsys.readouterr().err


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
    fetched = []
    monkeypatch.setattr(measure, "fetch", lambda *args: fetched.append(args) or sample())
    asked = []

    def lines(git_dir, old, new, path):
        asked.append((git_dir, old, new, path))
        return {5}

    monkeypatch.setattr(measure, "changed_lines", lines)
    options = ["--repo", "o/r", "--since", SINCE, "--git-dir", "clone"]
    assert measure.main(options) == 0
    assert capsys.readouterr().out.splitlines() == [
        "one-PR rate: 1 of 3 (33%)",
        "this and everything below covers all changes since 2030-01-02",
        "  merged 2, of which 1 needed a second PR; closed at the cap and never merged 1",
        "  not counted: 1 open, 1 closed for another reason, 1 merged with no review",
        "  not in the rate, because a review could not be read: 0",
        "  review rounds of merged changes: 6 (3.0 each); of those that needed a second PR: 4",
        "  review blocks read 10, unreadable 0; round caps seen: 3, 4"
        " (the cap changed: do not compare the rate with an older one)",
        "fix-made share: 1 of 3 (33%)",
        "  P1 and P2 only: 1 of 2 (50%)",
        "  from 5 reviews at round 2 or later; left out, with no line to place:"
        " 0 inline, 1 given only in a summary",
    ]
    assert set(asked) == {("clone", sha("a"), sha("b"), "f.md")}
    assert measure.main([*options, "--last", "2", "--fresh"]) == 0
    printed = capsys.readouterr().out.splitlines()
    assert printed[1] == (
        "this and everything below covers the newest 2 finished changes since 2030-01-02"
    )
    assert printed[3] == (
        "  not counted: 1 merged with no review, and any that are open or closed for another reason"
    )
    assert fetched == [("o/r", SINCE, None, False), ("o/r", SINCE, 2, True)]


def test_the_newest_one_change_can_be_asked_for():
    assert measure.positive("1") == 1


def test_a_share_is_given_in_whole_percent():
    assert [measure.share(*pair) for pair in ((2, 2), (2, 3), (0, 0))] == [
        "2 of 2 (100%)",
        "2 of 3 (66%)",
        "0 of 0",
    ]


def test_without_a_clone_only_the_rate_is_measured(monkeypatch, capsys):
    monkeypatch.setattr(measure, "fetch", lambda *args: [pull(1, "x", "open", [review(1)])])
    assert measure.main(["--repo", "o/r", "--since", SINCE]) == 0
    assert capsys.readouterr().out.splitlines() == [
        "one-PR rate: 0 of 0",
        "this and everything below covers all changes since 2030-01-02",
        "  merged 0, of which 0 needed a second PR; closed at the cap and never merged 0",
        "  not counted: 1 open, 0 closed for another reason, 0 merged with no review",
        "  not in the rate, because a review could not be read: 0",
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
    monkeypatch.setattr(measure, "fetch", lambda *args: sample())
    with pytest.raises(SystemExit) as stop:
        measure.main(["--repo", "o/r", "--since", SINCE, *option])
    assert stop.value.code == 2
    assert (
        f"invalid {'day' if option[0] == '--since' else 'positive'} value"
        in capsys.readouterr().err
    )


def test_run_as_a_script_its_help_is_the_text_at_the_top():
    command = [sys.executable, measure.__file__, "--help"]
    run = subprocess.run(command, capture_output=True, encoding="utf-8")
    assert run.returncode == 0
    assert measure.__doc__.splitlines()[2:6] == run.stdout.split("Print two")[1].splitlines()[2:6]
