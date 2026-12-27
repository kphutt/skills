"""block.py, leaks.py and sources.py."""

import json
import subprocess
import sys
from pathlib import Path

import pytest

import block
import judge
import leaks
import run
import sources

SHUT = {"project": "acme/fast-hash", "name": False, "also": ["Fasthash Pro"], "sites": ["www.fasthash.dev"]}
CALL = {"hook_event_name": "PreToolUse"}


@pytest.mark.parametrize(
    "asked",
    [
        "https://github.com/acme/fast-hash/issues/3",
        "https://github.com/ACME%2Ffast-hash",
        "https://github.com/acme%252Ffast-hash",
        "acme fast-hash decision",
        "https://acme.github.io/fast-hash/",
        "https://fasthash.dev/blog",
        "what happened to fasthash_pro",
        "kphutt skills",
    ],
)
def test_the_block_refuses_the_projects_own_pages(asked):
    assert block.refused({"query": asked}, SHUT)


@pytest.mark.parametrize("asked", ["fast hash functions", "https://github.com/acme/fast-hash2", "hashing"])
def test_the_block_lets_the_rest_through(asked):
    assert block.refused({"query": asked}, SHUT) is None
    if asked.startswith("fast"):
        assert block.refused({"query": asked}, {**SHUT, "name": True}) == "name"


@pytest.mark.parametrize("spoil", ["", "no list"])
def test_the_block_refuses_in_neutral_words_and_also_when_it_breaks(tmp_path, spoil):
    (tmp_path / "look.py").write_bytes(Path(block.__file__).read_bytes())
    (tmp_path / "block.json").write_text(spoil or json.dumps(SHUT), encoding="utf-8")
    call = {
        **CALL,
        "tool_name": "WebFetch",
        "tool_use_id": "w",
        "tool_input": {"url": "https://fasthash.dev"},
    }
    command = [sys.executable, "-I", str(tmp_path / "look.py")]
    got = subprocess.run(command, input=json.dumps(call), capture_output=True, text=True, check=True)
    said = json.loads(got.stdout)["hookSpecificOutput"]
    assert (said["permissionDecision"], said["permissionDecisionReason"]) == ("deny", block.SAYS)
    assert got.stderr == ""


def test_calls_made_at_once_are_all_written_down(tmp_path):
    (tmp_path / "look.py").write_bytes(Path(block.__file__).read_bytes())
    (tmp_path / "block.json").write_text(json.dumps(SHUT), encoding="utf-8")
    command = [sys.executable, "-I", str(tmp_path / "look.py")]
    many = [subprocess.Popen(command, stdin=subprocess.PIPE, text=True) for _ in range(12)]
    for i, one in enumerate(many):
        one.stdin.write(
            json.dumps(
                {**CALL, "tool_name": "WebSearch", "tool_use_id": f"w{i}", "tool_input": {"query": "x"}}
            )
        )
    for one in many:  # all let go together
        one.stdin.close()
    assert [one.wait() for one in many] == [0] * 12
    kept = [json.loads(p.read_text(encoding="utf-8"))["id"] for p in (tmp_path / "seen").glob("*.json")]
    assert sorted(kept) == sorted(f"w{i}" for i in range(12))


def came_back(folder, tool, back, spoil=None):
    """What the script says about one answer, and what it wrote down."""
    (folder / "look.py").write_bytes(Path(block.__file__).read_bytes())
    (folder / "block.json").write_text(spoil or json.dumps(SHUT), encoding="utf-8")
    call = {"hook_event_name": "PostToolUse", "tool_name": tool, "tool_use_id": "w", "tool_response": back}
    command = [sys.executable, "-I", str(folder / "look.py")]
    got = subprocess.run(command, input=json.dumps(call), capture_output=True, text=True, check=True)
    kept = [json.loads(p.read_text(encoding="utf-8")) for p in folder.glob("seen/*.json")]
    return json.loads(got.stdout)["hookSpecificOutput"] if got.stdout else None, kept


OWN = "https://github.com/Acme/fast-hash/pull/7"


@pytest.mark.parametrize(
    ("tool", "back", "instead"),
    [
        (
            "WebSearch",
            {"query": "q", "results": [{"content": [{"title": "t", "url": OWN}]}, "They dropped it."]},
            {"query": "q", "results": [block.SAYS]},
        ),
        (
            "WebFetch",
            {"url": "https://a.org", "result": f"See {OWN}"},
            {"url": "https://a.org", "result": block.SAYS},
        ),
    ],
)
def test_an_answer_that_shows_the_project_is_held_back_whole(tmp_path, tool, back, instead):
    said, kept = came_back(tmp_path, tool, back)
    assert said == {"hookEventName": "PostToolUse", "updatedToolOutput": instead}
    assert [(x["id"], x["held"]) for x in kept] == [("w", "project")]


def test_an_answer_that_only_repeats_the_question_is_not_held_back(tmp_path):
    said, kept = came_back(tmp_path, "WebSearch", {"query": "acme/fast-hash", "results": ["Tide tables."]})
    assert said is None
    assert [(x["id"], x["held"]) for x in kept] == [("w", None)]


@pytest.mark.parametrize(("back", "spoil"), [({"results": []}, "no list"), ({"other": 1}, None)])
def test_a_break_after_an_answer_leaves_no_note(tmp_path, back, spoil):
    assert came_back(tmp_path, "WebSearch", back, spoil)[1] == []


def test_a_name_after_a_line_break_is_refused():
    assert block.refused({"url": "https://a.org", "prompt": "look at\nFastHash docs"}, {**SHUT, "name": True})


@pytest.fixture
def home(tmp_path, monkeypatch):
    for module in (judge, leaks, sources):
        monkeypatch.setattr(module, "HERE", tmp_path)
    return tmp_path


ABOUT = {
    "project": "acme/fast-hash",
    "date": "2024-05-31",
    "block": {k: SHUT[k] for k in ("name", "also", "sites")},
}


def web(*texts, error=False):
    return [{"input": {"query": "q"}, "error": error, "text": t} for t in texts]


@pytest.mark.parametrize(
    ("votes", "leaked"), [([False], False), ([True, False], False), ([True, True], True)]
)
def test_an_ending_leaks_only_if_both_models_say_so(home, monkeypatch, votes, leaked):
    said, asked = iter(votes), []

    def call(message, model, *_, **__):
        asked.append((message, model))
        return {"shows": next(said), "words": "w"}, None

    monkeypatch.setattr(judge, "call", call)
    monkeypatch.setattr(leaks.c, "load", lambda gone: {"one": {}})
    judge.write(home / "leaks" / "madeup-1" / "plain.1.json", {"leaked": True})  # a try, so not counted
    got = leaks.look("one", "skill.1", web("nothing here", "why fast-hash was dropped"), ABOUT, "the plan")
    assert (got["web"], got["marked"], got["leaked"]) == (2, 1, leaked)
    assert [m for _, m in asked] == [judge.CHECK_MODEL, judge.JUDGE_MODEL][: len(votes)]
    assert all("the plan" in m and "skill" not in m for m, _ in asked)
    assert leaks.look("one", "skill.1", [], ABOUT, "") == got  # asked once, then read back
    assert leaks.by_side(["plain", "skill"]) == {"plain": 0, "skill": int(leaked)}
    leaks.put_by("one", "skill.1", 1)
    assert leaks.times("one", "skill.1") == 1


def test_a_refused_or_broken_call_is_not_read(home):
    assert leaks.look("one", "plain.1", web("acme/fast-hash", error=True), ABOUT, "")["marked"] == 0


GOOD = {"real": "yes", "supports": True, "words": "", "date": "2023-02-01"}
GONE = {"real": "not found", "supports": None, "words": "", "date": ""}
SHY = {"real": "could not open", "supports": None, "words": "", "date": ""}
VAGUE = {"real": "yes", "supports": None, "words": "", "date": ""}
OTHER = {"real": "yes", "supports": False, "words": "", "date": "2025"}


def put(home, *said):
    for n, x in enumerate(said, 1):
        judge.write(home / "sources" / "source" / "one" / f"skill.1.{n}.json", x)


@pytest.mark.parametrize(
    ("said", "how", "made_up"),
    [
        ([GOOD], "good", False),
        ([SHY], "not checked", False),
        ([VAGUE], "not checked", False),
        ([OTHER, VAGUE, VAGUE], "not checked", False),
        ([GONE, GONE], "false", True),
        ([GONE, GOOD, GOOD], "good", False),
        ([GONE, GOOD, GONE], "false", True),
        ([GONE, OTHER], "false", False),
        ([OTHER, SHY, SHY], "not checked", False),
        ([GOOD, OTHER, OTHER], "false", False),
    ],
)
def test_what_stands_about_a_source(home, said, how, made_up):
    put(home, *said)
    got = sources.settled("one", "skill", 1)
    assert (got["how"], got["made_up"]) == (how, made_up)


@pytest.mark.parametrize("said", [[], [GONE], [GONE, GOOD]])
def test_a_source_half_checked_stops_the_score(home, said):
    put(home, *said)
    with pytest.raises(SystemExit):
        sources.settled("one", "skill", 1)


@pytest.mark.parametrize(
    ("text", "day"),
    [
        ("2024-05-31", "2024-05-31"),
        ("Published May 3, 2024", "2024-05-03"),
        ("3rd May 2024", "2024-05-03"),
        ("May 2024", "2024-05"),
        ("2024", "2024"),
        ("undated", None),
    ],
)
def test_a_date_as_far_as_it_goes(text, day):
    assert sources.day(text) == day


@pytest.mark.parametrize(
    ("source", "when"),
    [("2024-06-01", "after"), ("2024-05-31", "before"), ("2024-05", "no date"), ("2024-06", "after")]
    + [("2024", "no date"), ("2023", "before"), ("2025", "after"), ("", "no date")],
)
def test_a_source_from_after_the_plan(source, when):
    assert sources.newer(source, "2024-05-31") == when


@pytest.mark.parametrize(
    ("answer", "back", "fault"),
    [
        ('{"real": "yes"}', ["a page"], None),
        ('{"real": "yes"}', [], "looked nothing up"),
        ('{"real": "not found"}', ["a page"], "no search"),
        ('{"real": "could not open"}', [], "looked nothing up"),
        ('{"real": "not found"}', ["Web search results for query: x"], None),
    ],
)
def test_a_checker_has_to_look(home, monkeypatch, answer, back, fault):
    got = {"answer": answer, "fault": None, "version": "2", "back": [{"content": b} for b in back]}
    monkeypatch.setattr(judge, "pinned", lambda: "2")
    monkeypatch.setattr(sources.clean, "ask", lambda *_: got)
    said = sources.looks(home, "m", "model", "WebSearch,WebFetch")["fault"]
    assert said is None if fault is None else fault in said


@pytest.mark.parametrize(("real", "fault"), [("could not open", None), ("yes", "it looked nothing up")])
def test_a_page_that_times_out_is_an_honest_could_not_open(home, monkeypatch, real, fault):
    back = [{"content": "timed out", "is_error": True}]
    got = {"answer": json.dumps({"real": real}), "fault": None, "version": "2", "back": back}
    monkeypatch.setattr(judge, "pinned", lambda: "2")
    monkeypatch.setattr(sources.clean, "ask", lambda *_: got)
    assert sources.looks(home, "m", "model", "WebSearch,WebFetch")["fault"] == fault


def test_a_third_check_skips_a_source_with_no_second(home, monkeypatch):
    monkeypatch.setattr(sources, "every", lambda: iter([("one", "skill", 1, {"name": "a"})]))
    monkeypatch.setattr(sources, "again", lambda: {("one", "skill", 1)})
    monkeypatch.setattr(sources, "said", lambda *x: GOOD if x[3] == 1 else None)
    monkeypatch.setattr(judge, "call", lambda *_, **__: pytest.fail("asked"))
    sources.check(3)


@pytest.mark.parametrize(
    ("said", "day"),
    [
        ("Market report, 2023", "2023"),
        ("2023 (decision date unclear)", "2023"),
        ("Sept 4, 2023", "2023-09-04"),
        ("it may be from 2023", "2023"),
        ("5 May 2023", "2023-05-05"),
    ],
)
def test_a_month_is_a_whole_word(said, day):
    assert sources.day(said) == day


def test_a_checkers_reply_is_checked():
    assert sources.checked(json.dumps(GOOD)) == GOOD
    for bad in ({**GOOD, "real": "maybe"}, {**GOOD, "supports": "perhaps"}, {"real": "yes"}):
        with pytest.raises((ValueError, KeyError)):
            sources.checked(json.dumps(bad))
    many = {"sources": [{"name": "a", "address": "", "claim": ""}] * 5, "clear": True, "unsourced": False}
    assert len(sources.picked(json.dumps(many))["sources"]) == 3


def test_the_second_checker_rereads_every_failure_and_a_tenth_of_the_rest(home, monkeypatch):
    all_of = [(f"c{i}", "skill", 1, {}) for i in range(21)]
    monkeypatch.setattr(sources, "every", lambda: iter(all_of))
    monkeypatch.setattr(sources, "said", lambda case, *_: GONE if case == "c3" else GOOD)
    some = sources.again()
    assert ("c3", "skill", 1) in some and len(some) == 3
    assert some == sources.again()
    gone = next(x for x in some if x[0] != "c3")  # a restart after a drop draws no other source
    monkeypatch.setattr(sources, "every", lambda: iter(x for x in all_of if x[:3] != gone))
    assert sources.again() == some


def bare(text):
    return " ".join(text.split())


@pytest.mark.parametrize(
    "ask",
    [leaks.ASK, sources.PICK, sources.CHECK, judge.CHECK, run.PLAIN],
    ids=["leak", "pick", "source", "check", "plain"],
)
def test_every_ask_is_word_for_word_the_frozen_one(ask):
    here = Path(run.__file__).parent
    frozen = bare("".join((here / f).read_text(encoding="utf-8") for f in ("texts.md", "rules.md")))
    asks = bare(ask.split("\nPlan:\n")[0].split("\nAnswer:\n")[0].replace("{{", "{").replace("}}", "}"))
    assert asks.strip() in frozen


@pytest.mark.parametrize(
    "said, day",
    [
        ("No explicit date; version 3.7.2, copyright 2011-2026", None),
        ("No last-updated date. The page is the docs, with a banner dated November 19, 2026.", None),
        ("2026 (Copyright 1996-2026; released November 19, 2026; no last-updated date shown)", None),
        ("Copyright © 2026", None),
        ("undated, 2024 edition", None),
        ("May 3, 2024. Copyright 2019-2026", "2024-05-03"),
        ("Copyright 2019-2026, posted 2024-05-03", "2024-05-03"),
        ("Updated 3 Nov 2026", "2026-11-03"),
    ],
)
def test_a_copyright_line_is_not_a_date(said, day):
    assert sources.day(said) == day


def test_a_dispute_is_settled_even_if_the_draw_has_moved(home, monkeypatch):
    source = dict.fromkeys(("name", "address", "claim"), "a")
    monkeypatch.setattr(sources, "every", lambda: iter([("one", "skill", 1, source)]))
    monkeypatch.setattr(sources, "again", set)
    monkeypatch.setattr(sources, "said", lambda *x: {1: GOOD, 2: GONE}.get(x[3]))
    monkeypatch.setattr(judge, "call", lambda *_, **__: (GOOD, None))
    sources.check(3)
    assert (home / "sources" / "source" / "one" / "skill.1.3.json").exists()


@pytest.mark.parametrize(
    "said, day",
    [
        ("03-May-2024", "2024-05-03"),
        ("May of 2024", "2024-05"),
        ("3/May/2024", "2024-05-03"),
        ("2024 May 3", "2024-05-03"),
        ("3 May in 2024", "2024-05-03"),
        ("2023 may not be exact", "2023"),
        ("Version 5 may date from 2023", "2023"),
        ("2024-05-31T10:00:00Z", "2024-05-31"),
    ],
)
def test_may_is_a_month_only_when_it_is_one(said, day):
    assert (sources.day(said) or "")[: len(day)] == day
    assert len(sources.day(said)) == len(day) or day == "2023"
