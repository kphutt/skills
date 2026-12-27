import copy
import json
import re
import subprocess
import sys
import tempfile
import time
from pathlib import Path

import pytest

import cases
import judge
import memory
import run

CONTROL = run.control  # the real one; the tests below replace it
TEST = {
    "helper": "sut:catalyst",
    "ask": "/sut:catalyst plan.md",
    "version": "2",
    "skills": ["loop"],
    "agents": ["Plan"],
    "adds": ["sut:catalyst"],
}
BLOCK = {"project": "o/c00", "name": False, "also": [], "sites": []}
ABOUT = {"project": "o/c00", "date": "2024-05-31", "block": {k: BLOCK[k] for k in ("name", "also", "sites")}}
PLANNED = run.planned  # kept, since most tests below put a stand-in there
CASES = {f"c{i:02}": {"group": "flawed" if i < 40 else "fine"} for i in range(60)}


def events(side="plain"):
    skill = side == "skill"
    start = {
        "type": "system",
        "subtype": "init",
        "mcp_servers": [],
        "apiKeySource": "none",
        "model": run.MODEL,
        "tools": ["Read", "Task", *run.WEB],
        "plugins": [{"name": "sut" if skill else "empty"}, {"name": "cc-plugin-agents-md"}],
        "skills": ["loop", "sut:catalyst"] if skill else ["loop"],
        "agents": ["Plan", "sut:catalyst"] if skill else ["Plan"],
        "claude_code_version": "2",
    }
    use = {"type": "tool_use", "name": "Agent", "input": {"subagent_type": "sut:catalyst"}}
    said = {"type": "assistant", "message": {"model": run.MODEL, "content": [use] if skill else []}}
    usage = {run.MODEL: {"inputTokens": 3, "outputTokens": 4}, "small": {"outputTokens": 5}}
    end = {
        "type": "result",
        "subtype": "success",
        "result": "Change it.",
        "modelUsage": usage,
        "duration_ms": 1500,
        "total_cost_usd": 0.1,
    }
    return [start, said, end]


@pytest.mark.parametrize("side", run.SIDES)
def test_a_clean_run_is_fair_and_counts_every_models_tokens(side):
    got = run.read(events(side), side, TEST)
    assert got["fault"] is None
    assert (got["answer"], got["tokens"], got["seconds"]) == ("Change it.", 12, 2)


@pytest.mark.parametrize(
    ("at", "key", "value", "says"),
    [
        (0, "mcp_servers", [{"name": "mail"}], "connected services"),
        (0, "apiKeySource", "env", "an API key"),
        (0, "model", "other", "model other"),
        (0, "tools", ["Read", "WebFetch"], "no web"),
        (0, "tools", None, "no web"),
        (0, "plugins", [{"name": "empty"}, {"name": "mine"}], "plugins"),
        (0, "plugins", [], "plugins"),
        (0, "skills", ["loop", "mine:catalyst"], "skills differ"),
        (0, "skills", ["loop", "a-personal-one"], "skills differ"),
        (0, "skills", [], "skills differ"),
        (0, "agents", ["Plan", "sut:catalyst"], "agents differ"),
        (0, "memory_paths", {"auto": "x"}, "memory"),
        (0, "claude_code_version", "3", "version 3, not 2"),
        (1, "message", {"model": "small", "content": []}, "answered by"),
        (2, "subtype", "error_max_turns", "ended with error_max_turns"),
        (2, "is_error", True, "ended with"),
        (2, "result", " ", "an empty answer"),
    ],
)
def test_what_makes_a_run_unfair(at, key, value, says):
    made = copy.deepcopy(events())
    made[at][key] = value
    assert says in run.read(made, "plain", TEST)["fault"]


def web_call(back, seen=()):
    made = events()
    made[1]["message"]["content"] = [{"type": "tool_use", "id": "w", "name": "WebSearch", "input": {}}]
    result = {"type": "tool_result", "tool_use_id": "w", "content": "x", **back}
    made.insert(2, {"type": "user", "message": {"content": [result]}})
    return run.read(made, "plain", TEST, seen=seen)


def test_a_call_the_block_saw_and_let_through_is_fair():
    got = web_call({}, [{"id": "w", "refused": None, "at": "now"}, {"id": "w", "held": None}])
    assert got["fault"] is None
    assert [(x["text"], x["at"], x["error"]) for x in got["web"]] == [("x", "now", False)]


@pytest.mark.parametrize(
    "seen",
    [
        [],
        [{"id": "other", "refused": None}, {"id": "w", "held": None}],
        [{"id": "w", "refused": "project"}, {"id": "w", "held": None}],
        [{"id": "w", "refused": None}],
        [{"id": "w", "refused": None}, {"id": "other", "held": None}],
    ],
)
def test_an_answer_that_went_past_the_block_is_no_fair_run(seen):
    got = web_call({}, seen)
    assert got["outside"] is True and "past the block" in got["fault"]


def test_an_answer_held_back_is_fair_and_written_down():
    got = web_call({}, [{"id": "w", "refused": None, "at": "now"}, {"id": "w", "held": "project"}])
    assert (got["fault"], got["web"][0]["held"], got["web"][0]["refused"]) == (None, "project", None)


def test_a_refused_call_is_no_fault_and_no_broken_search():
    got = web_call({"is_error": True}, [{"id": "w", "refused": "name", "at": "now"}])
    assert (got["fault"], got["search_broke"]) == (None, False)
    assert web_call({"is_error": True})["search_broke"] is True


@pytest.mark.parametrize("up", [True, False])
def test_a_broken_search_is_the_sides_own_only_if_searching_works(monkeypatch, up):
    broke = web_call({"is_error": True})
    monkeypatch.setattr(run, "made_once", lambda *_: dict(broke))
    monkeypatch.setattr(run, "searches", lambda: up)
    got = run.once("plain", TEST, None, BLOCK)
    assert got["outside"] is not up
    assert got["fault"] == (None if up else "the search tool was down")


def test_a_skill_run_needs_its_skill_and_its_helper():
    made = events("skill")
    made[1]["message"]["content"] = []
    assert "helper did not start" in run.read(made, "skill", TEST)["fault"]
    made = events("skill")
    made[0]["skills"], made[0]["agents"] = [], []
    assert "skills differ" in run.read(made, "skill", TEST)["fault"]


def test_no_events_is_a_fault():
    assert "never started" in run.read([], "plain", TEST)["fault"]


def test_the_plan_of_runs_is_240_mixed_and_the_same_every_time():
    runs = run.plan(CASES)
    assert len(runs) == len(set(runs)) == 240
    assert sum(k == 1 for *_, k in runs) == 180
    assert {side: sum(s == side for _, s, _ in runs) for side in run.SIDES} == dict.fromkeys(run.SIDES, 80)
    assert runs == run.plan(dict(reversed(CASES.items())))
    assert runs != sorted(runs)
    again = {n for n, _, k in runs if k > 1}
    assert sum(CASES[n]["group"] == "flawed" for n in again) == 6
    assert len(again) == 10


def test_a_broken_run_is_done_once_more_and_every_try_is_kept(tmp_path, monkeypatch):
    faults = iter(["ended early", None, "ended early", "ended early"])
    monkeypatch.setattr(
        run,
        "once",
        lambda *_: {
            "answer": "a",
            "fault": next(faults),
            "outside": False,
            "seconds": 1,
            "dollars": 0,
            "web": [],
        },
    )
    first = run.fair("c", "plain", 1, TEST, None, tmp_path / "a", tmp_path / "t", ABOUT)
    second = run.fair("c", "skill", 1, TEST, None, tmp_path / "a", tmp_path / "t", ABOUT)
    assert (first["failed"], second["failed"]) == (False, True)
    assert len(list((tmp_path / "t").iterdir())) == 4
    assert json.loads((tmp_path / "a" / "c" / "skill.1.json").read_text())["failed"] is True


@pytest.fixture(autouse=True)
def reached(monkeypatch):
    """No test makes a real control run, or a real leak check."""
    said = {"now": True, "leaks": 0}

    def look(case, which, *_):
        said["leaks"] -= 1
        run.keep({}, f"{which}.json", run.leaks.HERE / "leaks" / case)
        return {"leaked": said["leaks"] >= 0}

    monkeypatch.setattr(run.leaks, "HERE", Path(tempfile.mkdtemp(prefix="eval-test-")))
    monkeypatch.setattr(run.leaks, "look", look)
    monkeypatch.setattr(run, "planned", lambda _: "a plan")
    monkeypatch.setattr(run, "control", lambda *_: {"fault": None if said["now"] else "x"})
    return said


def test_a_stop_says_whether_the_model_could_be_reached(tmp_path, monkeypatch, reached):
    monkeypatch.setattr(run, "once", lambda *_: run.crashed("x"))
    for now in (True, False):
        reached["now"] = now
        if now:  # only this run is at fault: it is set aside, and the others go on
            assert run.fair("c", "plain", 1, TEST, None, tmp_path / "a", tmp_path / "t", ABOUT) is None
        else:
            with pytest.raises(run.Down):
                run.fair("c", "plain", 1, TEST, None, tmp_path / "a", tmp_path / "t", ABOUT)
    kept = [json.loads(p.read_text())["reached"] for p in sorted((tmp_path / "t").iterdir())]
    assert kept == [True, False]


def test_a_usage_limit_is_waited_out_and_costs_no_try(tmp_path, monkeypatch, reached):
    made = events()
    made[2].update(is_error=True, result="You've hit your limit, resets 10am")
    limit = run.read(made, "plain", TEST)
    assert limit["outside"] is True
    plenty = iter([limit, limit, run.read(events(), "plain", TEST)])
    monkeypatch.setattr(run, "once", lambda *_: next(plenty))
    reached["now"] = False
    waits = []
    monkeypatch.setattr(run.time, "sleep", waits.append)
    got = run.patiently(lambda: run.fair("c", "plain", 1, TEST, None, tmp_path / "a", tmp_path / "t", ABOUT))
    assert got["failed"] is False
    assert waits == [run.WAIT] * 2
    kept = sorted(p.name for p in (tmp_path / "t").iterdir())
    assert kept == ["c.plain.1.stop1.json", "c.plain.1.stop2.json", "c.plain.1.try1.json"]


def test_a_try_made_before_a_stop_still_counts(tmp_path, monkeypatch):
    broken = {"answer": "", "fault": "ended early", "outside": False, "seconds": 1, "dollars": 0, "web": []}
    said = iter([broken, run.crashed("nothing left"), broken])
    monkeypatch.setattr(run, "once", lambda *_: next(said))
    assert run.fair("c", "plain", 1, TEST, None, tmp_path / "a", tmp_path / "t", ABOUT) is None
    assert run.fair("c", "plain", 1, TEST, None, tmp_path / "a", tmp_path / "t", ABOUT)["failed"] is True


def test_an_answer_that_talks_about_limits_is_no_stop():
    made = events()
    made[2]["result"] = "Add a rate limit and handle network errors."
    assert run.read(made, "plain", TEST)["outside"] is False


def test_a_changed_added_or_missing_file_stops_every_step(tmp_path, monkeypatch):
    monkeypatch.setattr(run, "HERE", tmp_path)
    with pytest.raises(SystemExit, match="nothing has been fixed"):
        run.unchanged()
    for name in run.SETTLED:
        (tmp_path / name).write_text("a", encoding="utf-8")
    run.keep(run.settled(), "fixed.json", tmp_path)
    run.unchanged()
    (tmp_path / "what-better-means.md").write_text("b", encoding="utf-8")
    with pytest.raises(SystemExit, match="what-better-means.md"):
        run.unchanged()
    (tmp_path / "what-better-means.md").write_text("a", encoding="utf-8")
    (tmp_path / "flaws").mkdir()
    (tmp_path / "flaws" / "one.md").write_text("a", encoding="utf-8")
    with pytest.raises(SystemExit, match="flaws/one.md"):
        run.unchanged()


def test_fixing_again_after_a_try_is_refused(tmp_path, monkeypatch):
    monkeypatch.setattr(run, "HERE", tmp_path)
    (tmp_path / "test.json").write_text("{}", encoding="utf-8")
    (tmp_path / "tries").mkdir()
    with pytest.raises(SystemExit, match="earlier eval: tries"):
        run.main("fix")


def test_two_cases_from_one_project_are_refused():
    cases.one_each({"a": {"project": "x/y"}, "b": {"project": "x/z"}})
    with pytest.raises(SystemExit):
        cases.one_each({"a": {"project": "x/y"}, "b": {"project": "X/y"}})


@pytest.mark.parametrize(
    "said",
    [
        "Request timed out",
        "Unable to connect to API",
        "Internal server error",
        "Credit balance is too low",
        "OAuth token has expired",
        "socket hang up",
        "You've reached your Opus limit",
        "something nobody has seen before",
    ],
)
def test_an_error_that_is_not_named_stops_the_script(said):
    made = events()
    made[2].update(is_error=True, result=said)
    assert run.read(made, "plain", TEST)["outside"] is True


def test_an_error_in_the_errors_list_stops_the_script():
    made = events()
    made[2].update(subtype="error_during_execution", errors=["529 overloaded"], result=None)
    got = run.read(made, "plain", TEST)
    assert got["outside"] is True
    assert "529" in got["fault"]


@pytest.mark.parametrize(
    ("at", "key", "value"),
    [
        (0, "claude_code_version", "3"),
        (0, "model", "other"),
        (0, "plugins", [{"name": "mine"}]),
        (0, "skills", ["loop", "mine"]),
        (0, "mcp_servers", [{"name": "mail"}]),
        (0, "apiKeySource", "env"),
        (0, "memory_paths", ["x"]),
        (0, "tools", ["Read", "WebSearch"]),
        (1, "message", {"model": "other", "content": []}),
    ],
)
def test_a_wrong_setup_is_never_a_sides_own_failure(at, key, value):
    made = events()
    made[at][key] = value
    assert run.read(made, "plain", TEST)["outside"] is True


def test_no_start_and_no_end_stop_the_script():
    assert run.read([], "plain", TEST)["outside"] is True
    assert run.read(events()[1:], "plain", TEST)["outside"] is True
    assert run.read(events()[:2], "plain", TEST)["outside"] is True


def own(change, error=None):
    made = events("skill")
    change(made)
    got = run.read(made, "skill", TEST, error)
    assert got["fault"]
    assert got["outside"] is False


def test_only_these_ends_count_against_a_side():
    own(lambda m: m[2].update(subtype="error_max_turns", is_error=True, result=None), "exit 1: Reached")
    own(lambda m: m.pop(), "timed out after 1800s")
    own(lambda m: m[2].update(is_error=True, result="Prompt is too long"))
    own(lambda m: m[2].update(result=" "))
    own(lambda m: m[1]["message"].update(content=[]))
    synthetic = {"type": "assistant", "message": {"model": "<synthetic>", "content": []}}
    own(lambda m: (m[2].update(is_error=True, result="Prompt is too long"), m.insert(2, synthetic)))


def test_time_lost_on_reaching_the_service_is_not_the_sides_own():
    made = [*events()[:2], {"type": "system", "subtype": "api_retry"}]
    assert run.read(made, "plain", TEST, "timed out after 1800s")["outside"] is True


@pytest.mark.parametrize("folder", [run.HERE.parent, run.HERE.parent.parent, run.HERE.anchor])
@pytest.mark.parametrize("key", ["path", "pattern"])
def test_a_search_from_a_folder_above_the_test_stops_the_script(folder, key):
    made = events()
    look = {"type": "tool_use", "name": "Grep", "input": {key: f"{folder}/**/*.md"}}
    made[1]["message"]["content"] = [look]
    assert run.read(made, "plain", TEST)["outside"] is True


def test_a_look_in_its_own_folder_is_fine(tmp_path):
    assert not cases.peeked([{"path": str(tmp_path)}, {"path": "repo"}, {"pattern": "**/*.md"}])


def test_what_a_tool_gave_back_is_checked_too():
    made = events()
    said = {"type": "tool_result", "content": f"{run.HERE}/flaws/a.md: the flaw"}
    made.insert(2, {"type": "user", "message": {"content": [said]}})
    assert run.read(made, "plain", TEST)["outside"] is True


def test_any_crash_around_a_run_is_kept_as_a_stop(monkeypatch):
    def crash(*_):
        raise OSError("filename or extension is too long")

    monkeypatch.setattr(run, "made_once", crash)
    got = run.once("plain", TEST, None, BLOCK)
    assert got["outside"] is True and "too long" in got["fault"]


def test_a_run_that_looks_in_the_tests_own_folder_stops_the_script():
    made = events()
    look = {"type": "tool_use", "name": "Read", "input": {"file_path": str(run.HERE / "flaws" / "a.md")}}
    made[1]["message"]["content"] = [look]
    assert run.read(made, "plain", TEST)["outside"] is True


@pytest.fixture
def ready(tmp_path, monkeypatch):
    monkeypatch.setattr(run, "HERE", tmp_path)
    monkeypatch.setattr(cases, "HERE", tmp_path)

    def put(_case, folder):
        (folder / "plan.md").write_text("a plan", encoding="utf-8")
        (folder / "repo").mkdir()
        return ["a: b"] if _case["project"] == "o/c00" else []

    monkeypatch.setattr(cases, "put", put)
    full = {
        n: {
            **x,
            **{"project": f"o/{n}", "title": "t", "date": "2024-05-31", "commit": "a" * 40, "path": "p.md"},
            **{"with_code": False, "outside_fact": False, "close_call": False},
            "better_way": "yes" if x["group"] == "flawed" else "not asked",
            "block": ABOUT["block"],
        }
        for n, x in CASES.items()
    }
    (tmp_path / "flaws").mkdir()
    for n, x in full.items():
        if x["group"] == "flawed":
            (tmp_path / "flaws" / f"{n}.md").write_text("why", encoding="utf-8")
    known = {n: {"known": False, "asked": memory.about(n, x)} for n, x in full.items()}
    (tmp_path / "memory.json").write_text(json.dumps(known), encoding="utf-8")
    (tmp_path / "cases.json").write_text(json.dumps(full), encoding="utf-8")
    return full


def test_a_whole_set_of_cases_may_be_fixed(ready):
    run.whole(ready)
    assert json.loads((run.HERE / "skipped.json").read_text(encoding="utf-8")) == {"c00": ["a: b"]}


@pytest.mark.parametrize(
    ("spoil", "says"),
    [
        (lambda f, _: f.popitem(), "19 fine"),
        (lambda f, _: f["c00"].update(group="odd"), "39 flawed"),
        (lambda f, _: f["c00"].update(title=""), "no proper title"),
        (lambda f, _: f["c00"].pop("with_code"), "no proper with_code"),
        (lambda f, _: f["c00"].pop("date"), "no proper date"),
        (lambda f, _: f["c00"].update(date="May 2024"), "c00: the date is not written like"),
        (lambda f, _: f["c00"].pop("outside_fact"), "no proper outside_fact"),
        (lambda f, _: f["c00"].pop("close_call"), "no proper close_call"),
        (lambda f, _: f["c00"].pop("better_way"), "better_way"),
        (lambda f, _: f["c00"].update(better_way="maybe"), "better_way|better way"),
        (lambda f, _: f["c00"].pop("block"), "block"),
        (lambda f, _: f["c59"].update(outside_fact=True), "a fine case has no flaw"),
        (lambda _, h: (h / "flaws" / "c00.md").unlink(), "flaw note"),
        (lambda _, h: (h / "flaws" / "c59.md").write_text("why"), "flaw note"),
        (lambda _, h: (h / "memory.json").write_text("{}"), "memory.json"),
        (lambda _, h: (h / "flaws" / "c00.md").write_text("another why"), "another title or note: c00"),
        (lambda f, _: f["c59"].update(title="another"), "another title or note: c59"),
        (lambda f, _: f["c00"].update(project="O/c01"), "more than one case"),
    ],
)
def test_a_gap_in_the_cases_stops_fix(ready, tmp_path, spoil, says):
    spoil(ready, tmp_path)
    with pytest.raises(SystemExit, match=says):
        run.whole(ready)


def test_a_case_that_cannot_be_fetched_stops_fix(ready, monkeypatch):
    monkeypatch.setattr(cases, "put", lambda _, folder: (folder / "plan.md").write_text(""))
    with pytest.raises(SystemExit, match="empty plan"):
        run.whole(ready)


def stop(name, home, n=1, reached=True):
    for k in (1, 2, 3):
        run.keep({"reached": reached}, f"{name}.plain.{n}.stop{k}.json", home / "tries")


def test_only_a_stuck_case_can_be_dropped_and_only_two(ready, tmp_path):
    with pytest.raises(SystemExit, match="nothing is stuck"):
        run.drop("c00", "I do not like it")
    before = run.plan(cases.load(gone=True))
    for name in ("c00", "c01", "c02"):
        stop(name, tmp_path)
    run.drop("c00", "the network")
    run.drop("c01", "the network")
    with pytest.raises(SystemExit, match="gone already"):
        run.drop("c02", "the network")
    assert len(cases.load()) == 58
    assert run.plan(cases.load(gone=True)) == before


def test_stops_in_a_bad_hour_never_make_a_case_stuck(ready, tmp_path):
    stop("c00", tmp_path, reached=False)
    with pytest.raises(SystemExit, match="nothing is stuck"):
        run.drop("c00", "the usage limit")


def test_a_stuck_extra_run_costs_only_the_extra_runs(ready, tmp_path):
    name = next(n for n, _, k in run.plan(ready) if k == 2)
    stop(name, tmp_path, n=2)
    with pytest.raises(SystemExit, match="nothing is stuck"):
        run.drop(name, "stuck")
    run.repeats(name, "stuck")
    assert name in cases.load()
    assert name in cases.dropped("repeats")


def test_a_stuck_counted_run_does_not_cost_the_extra_runs(ready, tmp_path):
    name = next(n for n, _, k in run.plan(ready) if k == 2)
    stop(name, tmp_path)
    with pytest.raises(SystemExit, match="nothing is stuck"):
        run.repeats(name, "stuck")


@pytest.mark.parametrize(
    ("kind", "about", "counted"),
    [
        ("worth", "worth c00 1", True),
        ("same", "same c00 plain", False),
        ("cut", "cut c00 plain.1", True),
        ("cut", "cut c00 plain.2", False),
        ("outside", "outside c00 1", None),
    ],
)
def test_a_judging_step_that_gives_up_counts_for_the_right_part(ready, tmp_path, kind, about, counted):
    line = json.dumps({"kind": kind, "case": "c00", "about": about, "reached": True})
    (tmp_path / "gave-up.jsonl").write_text(f"{line}\n" * 3, encoding="utf-8")
    assert [bool(run.stuck("c00", x)) for x in (True, False)] == [counted is True, counted is False]


def test_a_smaller_set_must_be_named_and_not_too_small(ready, tmp_path):
    del ready["c59"]
    with pytest.raises(SystemExit, match="19 fine"):
        run.whole(ready)
    known = json.loads((tmp_path / "memory.json").read_text(encoding="utf-8"))
    del known["c59"]
    (tmp_path / "memory.json").write_text(json.dumps(known), encoding="utf-8")
    run.whole(ready, {"flawed": 40, "fine": 19})
    with pytest.raises(SystemExit, match="not a number of cases"):
        run.whole(ready, {"flawed": 40, "fine": 9})


def test_a_case_with_an_answer_is_not_stuck(ready, tmp_path):
    stop("c00", tmp_path)
    run.keep({}, "plain.1.json", tmp_path / "answers" / "c00")
    with pytest.raises(SystemExit, match="nothing is stuck"):
        run.drop("c00", "x")


@pytest.mark.parametrize("what", [run.drop, run.repeats])
def test_nothing_is_left_out_once_the_votes_are_in(ready, tmp_path, what):
    stop("c00", tmp_path)
    (tmp_path / "judged").mkdir()
    with pytest.raises(SystemExit, match="votes are in"):
        what("c00", "I saw the votes")


@pytest.mark.parametrize(
    ("about", "made"),
    [
        ("worth c00 1", {"worth/c00.1.json": {}}),
        ("found c00 2", {"found/c00.2.json": {}}),
        ("cut c00 plain.1", {"cut/c00/plain.1.json": {}}),
        ("cut c00 plain.1", {"cut/c00/plain.1.json": {}, "cut-check/c00/plain.1.json": {"same": True}}),
        ("check c00 plain.1", {"cut-check/c00/plain.1.json": {"same": False}}),
    ],
)
def test_a_step_that_worked_in_the_end_leaves_nothing_stuck(ready, tmp_path, about, made):
    line = json.dumps({"kind": about.split()[0], "case": "c00", "about": about, "reached": True})
    (tmp_path / "gave-up.jsonl").write_text(f"{line}\n" * 3, encoding="utf-8")
    assert run.stuck("c00", True)
    for name, what in made.items():
        run.keep(what, Path(name).name, (tmp_path / name).parent)
    assert not run.stuck("c00", True)


def test_a_redo_that_gives_up_is_still_stuck(ready, tmp_path):
    line = json.dumps({"kind": "cut", "case": "c00", "about": "cut c00 plain.1", "reached": True})
    (tmp_path / "gave-up.jsonl").write_text(f"{line}\n" * 3, encoding="utf-8")
    run.keep({}, "plain.1.json", tmp_path / "cut" / "c00")
    run.keep({"same": False}, "plain.1.json", tmp_path / "cut-check" / "c00")
    assert run.stuck("c00", True)


def test_the_control_run_uses_the_same_side_and_any_fault_fails_it(tmp_path, monkeypatch):
    seen = []
    monkeypatch.setattr(run, "once", lambda side, *_: seen.append(side) or {"fault": "version 9, not 8"})
    assert CONTROL("skill", TEST)["fault"]
    assert seen == ["skill"]


def test_a_command_that_hangs_is_ended_with_its_children():
    child = "import subprocess, sys; subprocess.run([sys.executable, '-c', 'import time; time.sleep(60)'])"
    began = time.monotonic()
    with pytest.raises(subprocess.TimeoutExpired):
        run.clean.finish([sys.executable, "-c", child], 3)
    assert time.monotonic() - began < 30


@pytest.mark.parametrize("name", run.MADE)
def test_fix_refuses_among_anything_left_from_an_earlier_eval(tmp_path, monkeypatch, name):
    monkeypatch.setattr(run, "HERE", tmp_path)
    (tmp_path / "test.json").write_text("{}", encoding="utf-8")
    run.keep({}, name, tmp_path) if "." in name else (tmp_path / name).mkdir()
    with pytest.raises(SystemExit, match=f"earlier eval: {name}"):
        run.main("fix")


def test_a_new_copy_has_the_rules_and_nothing_an_eval_made(tmp_path, monkeypatch):
    old, new = tmp_path / "old", tmp_path / "new"
    monkeypatch.setattr(run, "HERE", old)
    for name in ("test.json", "fixed.json", "same.json", "cut/a/plain.1.json", "flaws/a.md", "pool/cut/x.py"):
        run.keep({}, Path(name).name, (old / name).parent)
    run.main("new", str(new))
    left = sorted(p.relative_to(new).as_posix() for p in new.rglob("*") if p.is_file())
    assert left == ["flaws/a.md", "pool/cut/x.py", "test.json"]


def test_every_place_a_result_is_written_is_known_to_fix():
    for script in ("judge.py", "run.py", "cases.py"):
        text = (Path(run.__file__).parent / script).read_text(encoding="utf-8")
        for name in re.findall(r'write\(HERE / "([\w.-]+)"', text):
            assert name in run.MADE


def test_a_refused_tool_call_is_logged_as_plain_text_and_harms_nothing():
    """The shape that stopped the first lock's second run."""
    refused = {
        "type": "system",
        "subtype": "permission_denied",
        "tool_name": "Glob",
        "message": "Permission denied",
    }
    made = events("skill")
    made.insert(2, refused)
    assert run.read(made, "skill", TEST)["fault"] is None
    assert run.clean.parts(refused) == run.parts(refused) == []


def test_a_run_the_tester_never_started_says_why(monkeypatch):
    """What a big project's slow copy looked like: no log, and the reason in the tester's own words."""

    def tester(command, *_, **__):
        out = Path(command[command.index("--output-dir") + 1])
        arm = {"tracePath": "", "error": "scaffold failed (exit null): "}
        run.keep({"cases": [{"arms": {"with": [arm]}}]}, "aggregate-result.json", out)
        return subprocess.CompletedProcess(command, 1, "", "")

    monkeypatch.setattr(run.clean, "finish", tester)
    got = run.once("plain", TEST, lambda to: None, BLOCK)
    assert got["outside"] is True and "scaffold failed" in got["fault"]


def test_a_log_that_was_cut_off_can_still_be_read():
    whole = "\n".join(json.dumps(e) for e in events())
    assert run.logged(whole + '\n{"type": "assis') == events()
    assert run.logged('"a bare text"\n') == []
    with pytest.raises(ValueError):
        run.logged('{"type": \n' + whole)


@pytest.mark.parametrize(
    "odd", ["Permission denied", None, [], {}, {"content": "text"}, {"content": ["text", None]}]
)
@pytest.mark.parametrize("kind", ["system", "user", "assistant"])
def test_an_oddly_shaped_event_never_breaks_the_reader(kind, odd):
    made = events()
    made.insert(2, {"type": kind, "subtype": "permission_denied", "message": odd})
    got = run.read(made, "plain", TEST)
    assert got["outside"] is (kind == "assistant")  # a message without a model can't be vouched for


@pytest.fixture
def small(ready, tmp_path, monkeypatch):
    """Two flawed cases and one fine, no repeats, and a run that breaks as `breaks` says."""
    names = ("c00", "c01", "c50")
    text = json.dumps({n: ready[n] for n in names})
    (tmp_path / "cases.json").write_text(text, encoding="utf-8")
    monkeypatch.setattr(run, "REPEATS", {})
    breaks, made = {}, []

    def once(side, _test, fill, _block):
        case = fill(None)
        made.append((case, side))
        if breaks.get((case, side), 0):
            breaks[case, side] -= 1
            return run.crashed("KeyError: 'a script fault'")
        return run.read(events(side), side, TEST)

    monkeypatch.setattr(cases, "put", lambda case, _to: case["project"][2:])
    monkeypatch.setattr(run, "once", once)
    return breaks, made


@pytest.mark.parametrize("side", run.SIDES)
def test_a_script_fault_sets_one_run_aside_and_the_others_go_on(small, side, tmp_path):
    breaks, made = small
    breaks["c01", side] = 2
    run.every(TEST)
    assert run.left() == [] and cases.dropped() == {}
    assert len(made) == 9 + 2
    assert made[-1] == ("c01", side)
    assert json.loads((tmp_path / "answers" / "c01" / f"{side}.1.json").read_text())["failed"] is False


@pytest.mark.parametrize("side", run.SIDES)
def test_after_three_script_faults_the_case_goes_for_every_side(small, side):
    breaks, _ = small
    breaks["c01", side] = 9
    run.every(TEST)
    assert run.left() == []
    assert list(cases.dropped()) == ["c01"]
    assert breaks["c01", side] == 6


def test_a_third_stuck_case_ends_it_because_there_is_no_result_left(small):
    breaks, _ = small
    breaks.update({(n, "plain"): 9 for n in ("c00", "c01", "c50")})
    with pytest.raises(SystemExit, match="there is no result"):
        run.every(TEST)


def test_a_day_of_waiting_ends_the_script(monkeypatch):
    monkeypatch.setattr(run.time, "sleep", lambda _: None)
    tried = []

    def down():
        tried.append(1)
        raise run.Down("no service")

    with pytest.raises(run.Down):
        run.patiently(down)
    assert len(tried) == run.WAITS


def test_a_run_that_shows_the_ending_is_made_again_once(tmp_path, monkeypatch, reached):
    monkeypatch.setattr(run, "once", lambda *_: run.read(events(), "plain", TEST))
    reached["leaks"] = 1
    where = (tmp_path / "a", tmp_path / "t", ABOUT)
    assert run.fair("c", "plain", 1, TEST, None, *where)["failed"] is False
    assert sorted(p.name for p in (tmp_path / "t").iterdir()) == [
        "c.plain.1.leak1.try1.json",
        "c.plain.1.try1.json",
    ]
    assert run.leaks.times("c", "plain.1") == 1


def test_a_run_that_shows_it_twice_leaves_no_answer(tmp_path, monkeypatch, reached):
    monkeypatch.setattr(run, "once", lambda *_: run.read(events(), "plain", TEST))
    reached["leaks"] = 2
    assert run.fair("c", "plain", 1, TEST, None, tmp_path / "a", tmp_path / "t", ABOUT) == run.LEAKED
    assert not (tmp_path / "a" / "c").exists()


def test_a_leak_check_that_breaks_sets_the_run_aside_and_keeps_it(tmp_path, monkeypatch):
    made = []
    monkeypatch.setattr(run, "once", lambda *_: made.append(1) or run.read(events(), "plain", TEST))
    good = run.leaks.look

    def broke(*_):
        raise SystemExit("gave up")

    monkeypatch.setattr(run.leaks, "look", broke)
    where = (tmp_path / "a", tmp_path / "t", ABOUT)
    assert run.fair("c", "plain", 1, TEST, None, *where) is None
    monkeypatch.setattr(run.leaks, "look", good)
    assert run.fair("c", "plain", 1, TEST, None, *where)["failed"] is False
    assert made == [1]


def test_a_case_that_leaks_twice_goes_for_every_side_and_a_fifth_ends_it(small, monkeypatch):
    monkeypatch.setattr(run, "fair", lambda case, *_: run.LEAKED if case == "c01" else {})
    runs = [("c00", "plain", 1), ("c01", "skill", 1), ("c01", "plain", 1)]
    monkeypatch.setattr(run, "left", lambda: [r for r in runs if r[0] in cases.load()])
    run.every(TEST, 3)
    assert list(json.loads((run.HERE / "leaked.json").read_text())) == ["c01"]
    assert "c01" not in cases.load()
    monkeypatch.setattr(run, "MOST_LEAKED", 0)
    (run.HERE / "leaked.json").unlink()
    with pytest.raises(run.TooManyLeaks):
        run.every(TEST, 3)


def test_the_block_goes_into_every_sides_plugin(tmp_path, monkeypatch):
    monkeypatch.setattr(run.c, "clone", lambda _: tmp_path)
    monkeypatch.setattr(run.c, "git", lambda *_, **__: b"x")
    texts = set()
    for side in run.SIDES:
        test = {**TEST, "project": "o/skills", "commit": "a", "files": {"s": "skills/x/SKILL.md"}}
        run.set_up(side, test, tmp_path / side, lambda to: None, BLOCK)
        texts.add((tmp_path / side / "hooks" / "hooks.json").read_text())
        assert json.loads((tmp_path / side / "block.json").read_text()) == BLOCK
        assert (tmp_path / side / run.HOOK).read_bytes() == (
            Path(run.__file__).parent / "block.py"
        ).read_bytes()
    (text,) = texts
    hooks = json.loads(text)["hooks"]
    assert set(hooks) == {"PreToolUse", "PostToolUse"}
    assert all(h["matcher"] == "WebSearch|WebFetch" for (h,) in hooks.values())


def test_odd_signs_in_a_page_are_read_and_saved(tmp_path):
    odd = '{"text": "a\u2028b\u0085c cut \\ud83d"}'
    (got,) = run.logged(odd + "\n")
    assert got == {"text": "a\u2028b\u0085c cut ?"}
    run.keep({"text": "cut \ud83d"}, "one.json", tmp_path)
    assert json.loads((tmp_path / "one.json").read_text(encoding="utf-8"))["text"] == "cut \ud83d"
    assert [p.name for p in tmp_path.iterdir()] == ["one.json"]


def test_a_disk_that_stumbles_gets_two_more_goes():
    goes = []

    def fill(to):
        goes.append(to)
        if len(goes) % 3:
            raise OSError("disk")
        (to / "plan.md").write_text("a plan", encoding="utf-8")

    assert PLANNED(fill, wait=0) == "a plan"
    with pytest.raises(OSError, match="disk"):
        PLANNED(lambda to: (_ for _ in ()).throw(OSError("disk")), wait=0)


def test_a_restart_after_too_many_leaks_makes_no_run(monkeypatch):
    monkeypatch.setattr(run.c, "dropped", lambda what="stuck": dict.fromkeys("abcde", {}))
    with pytest.raises(run.TooManyLeaks):
        run.every({})


def test_a_message_goes_in_as_it_is():
    child = "import sys; print(ascii(sys.stdin.buffer.read()))"
    got = run.clean.finish([sys.executable, "-c", child], 30, input="a\nb \ud83d")
    assert got.stdout.strip() == ascii(b"a\nb ?")
    with pytest.raises(subprocess.TimeoutExpired):  # it never reads, and the time limit still holds
        run.clean.finish([sys.executable, "-c", "import time; time.sleep(60)"], 1, input="x" * 100_000)


def test_a_refused_reply_with_an_odd_sign_still_reads(tmp_path, monkeypatch):
    """U+2028 looks like a line end to `splitlines`, and half an emoji can't be written as it is."""
    monkeypatch.setattr(run, "HERE", tmp_path)
    monkeypatch.setattr(judge, "HERE", tmp_path)
    monkeypatch.setattr(run, "worked", lambda about: False)
    judge.log("m", "ask", {"answer": "a\u2028b\x85c \ud83d"})
    (tmp_path / "replies.jsonl").rename(tmp_path / "gave-up.jsonl")
    line = json.loads((tmp_path / "gave-up.jsonl").read_text(encoding="utf-8"))
    assert line["reply"] == "a\u2028b\x85c \ud83d"
    line |= {"about": "worth c1", "reached": True, "case": "c1", "kind": "worth"}
    line["reply"] = line["reply"][:-1]
    text = json.dumps(line, ensure_ascii=False) + "\n"
    (tmp_path / "gave-up.jsonl").write_text(text, encoding="utf-8")
    (tmp_path / "gave-up.jsonl").write_text(text + '{"at": "20', encoding="utf-8")
    with (tmp_path / "gave-up.jsonl").open("ab") as f:
        f.write("→".encode()[:2])  # the PC went down
    assert run.gave_up({"worth"}, "c1") == {"worth c1": 1}


@pytest.mark.parametrize(
    "name",
    ["tool/clean/__init__.py", "statistics.pyw", "statistics.pyc", "statistics/__init__.pyc", "new.py"],
)
def test_a_file_that_could_stand_in_for_a_script_breaks_the_lock(tmp_path, monkeypatch, name):
    monkeypatch.setattr(run, "HERE", tmp_path)
    for one in run.SETTLED:
        (tmp_path / one).write_text("a", encoding="utf-8")
    run.keep(run.settled(), "fixed.json", tmp_path)
    run.unchanged()
    (tmp_path / name).parent.mkdir(parents=True, exist_ok=True)
    (tmp_path / name).write_text("x = 1", encoding="utf-8")
    with pytest.raises(SystemExit, match="changed after it was fixed"):
        run.unchanged()
