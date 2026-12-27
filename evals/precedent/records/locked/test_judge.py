import json
import re

import pytest

import go as go_all
import judge
import leaks
import score
import sources
from tool import clean

CASES = {
    "one": {
        "group": "flawed",
        "date": "2026-01-01",
        "with_code": False,
        "outside_fact": False,
        "close_call": False,
        "better_way": "yes",
    },
    "two": {
        "group": "fine",
        "date": "2020-01-01",
        "with_code": False,
        "outside_fact": False,
        "close_call": False,
        "better_way": "not asked",
    },
}


@pytest.fixture
def folder(tmp_path, monkeypatch):
    for module in (judge, leaks, sources):
        monkeypatch.setattr(module, "HERE", tmp_path)
    monkeypatch.setattr(judge, "pinned", lambda: "2")
    monkeypatch.setattr(judge.c, "load", lambda gone=False: CASES)
    (tmp_path / "cases.json").write_text(json.dumps(CASES), encoding="utf-8")
    for case in CASES:
        for side in score.SIDES:
            text = "leave it" if (case, side) == ("two", "plain") else f"change {side}"
            for n in (1, 2):
                judge.write(
                    tmp_path / "answers" / case / f"{side}.{n}.json",
                    {"answer": text, "failed": False, "seconds": 60, "tokens": 5, "web": []},
                )
    known = {"one": {"known": False}, "two": {"known": True}}
    (tmp_path / "memory.json").write_text(json.dumps(known), encoding="utf-8")
    (tmp_path / "flaws").mkdir()
    (tmp_path / "flaws" / "one.md").write_text("the flaw", encoding="utf-8")
    return tmp_path


def fake(seen, differs=False):
    """Stands in for every model. It likes the skill's advice, wherever it stands."""

    def ask(_folder, message, model, _tools="", **_how):
        seen.append(message)
        if message.startswith("Below is"):
            text = re.search(r"<<<\n(.*?)\n>>>", message, re.S)[1]
            quiet = text == "leave it"
            reply = {"leave_alone": quiet, "change": "" if quiet else text, "why": "because"}
        elif message.startswith("Which outside"):
            source = {"name": "A page", "address": "https://example.com", "claim": "it works"}
            reply = {"sources": [source] if "change" in message.split("<<<")[1] else [], "clear": True}
            reply["unsourced"] = False
        elif message.startswith("Find this source"):
            reply = {"real": "yes", "supports": True, "words": "it works", "date": "2019-05-01"}
            back = [{"content": "Web search results for query: a page"}]
            return {"answer": json.dumps(reply), "fault": None, "back": back, "version": "2"}
        elif message.startswith("Here are an answer"):
            reply = dict(judge.PASSES)
        elif message.startswith("Here are"):
            reply = {"same": True}
        else:
            field = {"found"} if message.startswith("A plan turned") else {"right", "worth"}
            good = {m[0]: "skill" in m[1] for m in re.findall(r"Advice (\w): (.*)", message)}
            judges = sum("Judge each piece" in m for m in seen)
            if differs and field != {"found"} and judges in (3, 4):  # all that judge 2 says
                good = {k: not v for k, v in good.items()}
            reply = {k: {**dict.fromkeys(field, v), "reason": "r"} for k, v in good.items()}
        return {"answer": "Some {words} first.\n" + json.dumps(reply), "fault": None}

    return ask


def go(monkeypatch, seen, how_outside=None, **how):
    monkeypatch.setattr(clean, "ask", fake(seen, **how))
    monkeypatch.setattr(judge.c, "put", lambda about, folder: None)
    monkeypatch.setattr(judge, "other_company", how_outside or fake([]))
    sources.pick()
    for n in (1, 2, 3):
        sources.check(n)
    judge.cut()
    judge.check()
    for step in (judge.judge, judge.found, judge.outside):
        for n in (1, 2, 3):
            step(n)
    judge.same()
    judge.gather()


def test_the_letters_go_back_to_the_right_side(folder, monkeypatch, capsys):
    seen = []
    go(monkeypatch, seen)
    got = judge.read(folder / "judged" / "one.json")
    assert {x["sources"]["main"] for x in got.values()} == {"good"}
    for x in got.values():
        del x["sources"]
    assert got["skill"] == {"kind": "change", "right": [True] * 2, "worth": [True] * 2, "found": [True] * 2}
    assert got["plain"]["right"] == [False, False]
    assert judge.read(folder / "judged" / "two.json")["plain"]["kind"] == "silent"
    score.main(folder)
    out = capsys.readouterr().out
    assert "flawed, useful: plain 0 of 1, expert 0 of 1, skill 1 of 1" in out
    assert "found the flaw: outside judges differ on 0 of 3 pieces" in out
    assert "harm: outside judges differ on 0 of 2 pieces" in out
    assert "that came with their code: 0" in out


@pytest.fixture
def third(monkeypatch):
    monkeypatch.setitem(
        CASES,
        "three",
        {
            "group": "flawed",
            "date": "2024-12-31",
            "with_code": True,
            "outside_fact": True,
            "close_call": True,
            "better_way": "no",
        },
    )


@pytest.mark.parametrize(
    "says",
    ["whose flaw needs an outside fact", "that were a close call to pick", "that came with their code"],
)
def test_the_score_is_shown_again_without_the_marked_cases(third, folder, monkeypatch, capsys, says):
    (folder / "flaws" / "three.md").write_text("the other flaw", encoding="utf-8")
    known = {n: {"known": False} for n in CASES}
    (folder / "memory.json").write_text(json.dumps(known), encoding="utf-8")
    go(monkeypatch, [])
    score.main(folder)
    out = capsys.readouterr().out
    assert "cases the model already knew: 0" in out and f"cases {says}: 1" in out
    first, again = out.split(f"Without the 1 {says}")
    first, again = first.split("Without the 1")[0], again.split("Without the 1")[0]
    assert "skill 2 of 2" in first and "skill 1 of 1" in again
    assert again.startswith(", by our judges' votes (decides nothing, too few to judge)")
    assert "fine, before 2025: plain 1, expert 0, skill 0 of 1" in out
    assert "flawed, before 2025: plain 0, expert 0, skill 0 of 1" in out
    assert "flawed, from 2025: plain 0, expert 0, skill 0 of 1" in out


def test_the_outside_judges_vote_only_on_what_decides_the_result(folder, monkeypatch):
    asked = []

    def ask(_folder, message, _model, _tools, files=True):
        asked.append((message.startswith("A plan turned"), files))
        return fake([])(_folder, message, _model)

    go(monkeypatch, [], how_outside=ask)
    kept = sorted(p.relative_to(folder).as_posix() for p in folder.glob("outside*/*"))
    assert kept == [f"{a}.{n}.json" for a in ("outside-found/one", "outside/two") for n in (1, 2)]
    assert set(asked) == {(True, False), (False, True)}  # only the judge of fine work opens the files


def test_no_result_stands_that_the_outside_votes_would_change(folder, monkeypatch, capsys):
    def against(_folder, message, *_, **__):
        field = ("found",) if message.startswith("A plan turned") else ("right", "worth")
        votes = {
            x: {**dict.fromkeys(field, False), "reason": "r"} for x in re.findall(r"Advice (\w):", message)
        }
        return {"answer": json.dumps(votes), "fault": None}

    monkeypatch.setattr(
        score, "verdict", lambda leads, *_: ("way" if leads["plain"]["ahead"] else "unclear", [])
    )
    go(monkeypatch, [], how_outside=against)
    score.main(folder)
    out = capsys.readouterr().out
    assert "found the flaw: outside judges differ on 1 of 3 pieces" in out
    assert "skill: of 1, ours said yes to 1, theirs to 0; only ours 1, only theirs 0" in out
    assert f"by our judges alone: {score.VERDICTS['way']}" in out
    assert f"by the outside judges alone: {score.VERDICTS['unclear']}" in out
    assert "(this one decides): The judges weren't good enough to say" in out
    lines = [x for x in out.splitlines() if "Marks missed: " in x]
    assert len(lines) == 2 and all(x.endswith("Marks missed: none") for x in lines)
    # the outside judges never vote on "useful" for a flawed plan, so nothing under their name says so
    theirs = out.split("By the outside judges' votes")[1].split("Without the rule on false sources")[0]
    assert "flawed, found" in theirs and "flawed, useful" not in theirs and "decides nothing" not in theirs
    # the scores without some cases are promised whatever the judges say
    assert "without them a whole group is empty" in out or "by our judges' votes (decides nothing" in out


def test_two_results_that_both_fall_short_say_not_way_better(folder, monkeypatch, capsys):
    monkeypatch.setattr(
        score, "verdict", lambda leads, *_: ("better" if leads["plain"]["ahead"] else "unclear", [])
    )
    go(monkeypatch, [])
    for n in (1, 2):
        to = folder / "outside-found" / f"one.{n}.json"
        judge.write(to, {s: {**x, "found": False} for s, x in judge.read(to).items()})
    score.main(folder)
    out = capsys.readouterr().out
    assert f"(this one decides): {score.SPLIT}" in out
    assert f"by our judges alone: {score.VERDICTS['better']}" in out
    assert f"by the outside judges alone: {score.VERDICTS['unclear']}" in out


def test_outside_judges_may_differ_when_the_result_stays_the_same(folder, monkeypatch, capsys):
    monkeypatch.setattr(score, "verdict", lambda *_: ("unclear", []))
    go(monkeypatch, [])
    for n in (1, 2):
        to = folder / "outside-found" / f"one.{n}.json"
        judge.write(to, {s: {**x, "found": not x["found"]} for s, x in judge.read(to).items()})
    score.main(folder)
    out = capsys.readouterr().out
    assert "found the flaw: outside judges differ on 3 of 3 pieces" in out
    assert f"(this one decides): {score.VERDICTS['unclear']}" in out


def test_the_outside_score_also_counts_a_false_main_source(folder, monkeypatch):
    go(monkeypatch, [])
    judged = {n: judge.read(folder / "judged" / f"{n}.json") for n in CASES}
    judged["one"]["skill"]["sources"]["main"] = "false"
    theirs, counts = score.outside(folder, CASES, judged)
    assert counts["found the flaw"]["skill"]["theirs"] == 1  # the votes themselves agree
    assert score.score(CASES, theirs)["flawed"]["found"]["skill"] == 0


@pytest.mark.parametrize(
    "gone", ["outside/two.2.json", "outside-found/one.2.json", "same.json", "memory.json"]
)
def test_no_score_without_every_check(folder, monkeypatch, gone):
    go(monkeypatch, [])
    (folder / gone).unlink()
    with pytest.raises((score.Gap, OSError)):
        score.main(folder)


def test_a_refused_short_form_stops_the_judges_until_it_is_redone(folder, monkeypatch):
    seen, bad = [], [True]
    good = fake(seen)

    def ask(where, message, model, tools=""):
        if message.startswith("Here are an answer") and "change skill" in message and bad:
            bad.pop()
            return {"answer": json.dumps({**judge.PASSES, "lost": True}), "fault": None}
        return good(where, message, model, tools)

    monkeypatch.setattr(clean, "ask", ask)
    judge.cut()
    assert len(judge.check()) == 1
    with pytest.raises(SystemExit, match="does not match"):
        judge.judge(1)
    seen.clear()
    judge.redo()
    again = next(m for m in seen if m.startswith("Below is"))
    assert "changes the advice" in again and not re.search(r"skill\.|side|catalyst", again)
    assert len(list((folder / "cut-old").rglob("*.json"))) == 2
    judge.matched()


def test_a_third_judge_is_asked_only_when_two_differ(folder, monkeypatch):
    go(monkeypatch, [], differs=True)
    assert (folder / "worth" / "one.3.json").exists()
    assert not (folder / "found" / "one.3.json").exists()
    assert judge.read(folder / "judged" / "one.json")["skill"]["right"] == [True, False, True]


def test_no_judge_is_told_what_is_being_tested(folder, monkeypatch):
    seen = []
    go(monkeypatch, seen)
    for message in (m for m in seen if "Judge each piece" in m):
        bare = message.replace("change skill", "").replace("change expert", "").replace("change plain", "")
        assert not re.search(r"skill|expert|catalyst|flawed|\bfine\b|the flaw", bare, re.I)


def test_the_second_judge_gets_the_reverse_order():
    one, two = (judge.lettered("one", score.SIDES, n) for n in (1, 2))
    assert list(one.values()) == list(two.values())[::-1]
    orders = {tuple(judge.lettered(f"c{i}", score.SIDES, 1).values()) for i in range(60)}
    assert len(orders) == 6
    assert len({tuple(judge.lettered("one", score.SIDES, n).values()) for n in (1, 2, 3)}) == 3


def test_a_missing_answer_stops_it(folder):
    (folder / "answers" / "one" / "skill.1.json").unlink()
    with pytest.raises(SystemExit):
        judge.gather()


@pytest.mark.parametrize("fault", [KeyError("answer"), SystemExit("not a clean session")])
@pytest.mark.parametrize("up", [True, False])
def test_a_script_fault_in_a_judging_call_is_kept_like_a_bad_reply(folder, monkeypatch, fault, up):
    def ask(*_):
        raise fault

    monkeypatch.setattr(clean, "ask", ask)
    monkeypatch.setattr(clean, "works", lambda *_: up)
    with pytest.raises(SystemExit) as end:
        judge.cut()
    assert isinstance(end.value, judge.run.Down) is not up
    assert json.loads((folder / "gave-up.jsonl").read_text())["reached"] is up


@pytest.fixture
def all_in(folder, monkeypatch):
    monkeypatch.setattr(go_all.run, "HERE", folder)
    (folder / "test.json").write_text(
        (judge.c.HERE / "test.json").read_text(encoding="utf-8"), encoding="utf-8"
    )
    monkeypatch.setattr(judge.c, "HERE", folder)
    monkeypatch.setattr(judge.run, "unchanged", lambda: None)
    monkeypatch.setattr(
        judge.c,
        "load",
        lambda gone=False: {n: x for n, x in CASES.items() if gone or n not in judge.c.dropped()},
    )
    monkeypatch.setattr(clean, "works", lambda *_: True)
    return folder


def test_a_judging_step_goes_on_after_a_passing_fault(all_in, monkeypatch):
    good, bad = fake([]), [1, 1, 1]

    def ask(*said):
        if bad:
            bad.pop()
            raise KeyError("a script fault")
        return good(*said)

    monkeypatch.setattr(clean, "ask", ask)
    go_all.through("short forms", judge.cut)
    assert len(list((all_in / "cut").rglob("*.json"))) == 12
    assert judge.c.dropped() == {}


def test_a_case_no_judge_can_do_is_left_out_and_the_rest_goes_on(all_in, monkeypatch):
    good = fake([])

    def ask(where, message, *more):
        if "change expert" in message:
            return {"answer": "no idea", "fault": None}
        return good(where, message, *more)

    monkeypatch.setattr(clean, "ask", ask)
    monkeypatch.setattr(judge.run, "plan", lambda _: [])
    monkeypatch.setitem(CASES, "three", CASES["two"])
    for n in (1, 2):
        for side in score.SIDES:
            judge.write(all_in / "answers" / "three" / f"{side}.{n}.json", {"answer": "x", "failed": False})
    go_all.through("short forms", judge.cut)
    assert list(judge.c.dropped()) == ["one", "two"]
    assert len(list((all_in / "cut" / "three").iterdir())) == 6


def test_a_step_that_gets_no_further_ends_after_three_goes(all_in):
    gone = []

    def broken():
        gone.append(1)
        raise ValueError("a bug")

    with pytest.raises(SystemExit, match="got no further"):
        go_all.through("gather", broken)
    assert len(gone) == 3


def test_a_bad_reply_twice_stops_it(folder, monkeypatch):
    monkeypatch.setattr(clean, "ask", lambda *a: {"answer": "no idea", "fault": None})
    with pytest.raises(SystemExit):
        judge.cut()


START = {
    "type": "system",
    "subtype": "init",
    "mcp_servers": [],
    "apiKeySource": "none",
    "model": "m",
    "plugins": [],
}
SAID = {"type": "assistant", "message": {"model": "m"}}
END = {"type": "result", "subtype": "success", "result": "hello", "duration_ms": 1500}


def test_a_clean_answer_has_no_fault():
    got = clean.read([START, SAID, END], "m")
    assert (got["answer"], got["fault"], got["seconds"]) == ("hello", None, 2)


@pytest.mark.parametrize(
    "events",
    [
        [START, SAID],
        [START, SAID, {**END, "subtype": "error_max_budget_usd"}],
        [START, SAID, {**END, "is_error": True}],
        [START, SAID, {**END, "result": "  "}],
        [START, SAID, {"type": "assistant", "message": {"model": "other"}}, END],
        [START, END],
    ],
)
def test_a_broken_answer_is_a_fault(events):
    assert clean.read(events, "m")["fault"]


@pytest.mark.parametrize("spoil", [{"mcp_servers": ["x"]}, {"model": "other"}, {"apiKeySource": "env"}])
def test_an_unclean_session_stops_everything(spoil):
    with pytest.raises(SystemExit):
        clean.read([{**START, **spoil}, SAID, END], "m")


def codex(monkeypatch, tmp_path, code, item, text="{}"):
    def fake_run(command, *_, **__):
        if "--version" in command:
            return judge.subprocess.CompletedProcess(command, 0, "codex-cli 1\n", "")
        (tmp_path / "said.txt").write_text(text, encoding="utf-8")
        return judge.subprocess.CompletedProcess(command, code, json.dumps({"item": item}) + "\n", "")

    monkeypatch.setattr(judge.subprocess, "run", fake_run)
    monkeypatch.setattr(clean, "finish", fake_run)
    return judge.other_company(tmp_path, "m", None, None)


def test_an_outside_judge_that_opened_nothing_has_not_judged(monkeypatch, tmp_path):
    (tmp_path / "plan.md").write_text("# Plan\nMove the old rows each night.\n", encoding="utf-8")
    said = "# Plan\r\nMove the old  rows each night.\r\n"
    ran = {"type": "command_execution", "command": "type plan.md", "aggregated_output": said, "exit_code": 1}
    good = codex(monkeypatch, tmp_path, 0, ran)
    assert (good["fault"], good["version"]) == (None, "codex-cli 1")
    idle = judge.by_text(tmp_path, "m", None, None)  # it was given no files, so it has none to open
    assert idle["fault"] is None
    denied = {**ran, "aggregated_output": "Get-Content : Access is denied", "exit_code": 0}
    assert "never managed" in codex(monkeypatch, tmp_path, 0, denied)["fault"]
    assert codex(monkeypatch, tmp_path, 1, ran)["fault"]


def test_a_judge_that_looks_in_the_tests_own_folder_is_refused(folder, monkeypatch):
    peek = {"answer": "{}", "fault": None, "calls": [{"file_path": str(judge.c.HERE / "flaws" / "one.md")}]}
    with pytest.raises((SystemExit, ValueError)):
        judge.call("m", "x", shape=str, ask=lambda *_: peek)
    kept = [json.loads(x) for x in (folder / "replies.jsonl").read_text(encoding="utf-8").splitlines()]
    assert kept
    assert all("own folder" in x["refused"] for x in kept)


def test_a_case_without_its_extra_runs_is_still_scored(folder, monkeypatch, capsys):
    monkeypatch.setattr(judge.c, "HERE", folder)
    (folder / "answers" / "one" / "skill.2.json").unlink()
    judge.write(folder / "repeats.json", {"one": {"why": "stuck", "stuck": ["skill.2"]}})
    go(monkeypatch, [])
    assert set(judge.read(folder / "same.json")) == {f"two {s}" for s in score.SIDES}
    score.main(folder)
    out = capsys.readouterr().out
    assert "skill 1 of 1" in out and "without its extra runs, on all sides: one, stuck" in out


def test_a_case_the_outside_judges_cannot_do_is_left_out_and_shown(folder, monkeypatch, capsys):
    monkeypatch.setattr(judge.c, "HERE", folder)
    with pytest.raises(SystemExit, match="nothing is stuck"):
        judge.leave_out("two", "it refuses")
    line = {"kind": "outside", "case": "two", "about": "outside two 1", "reached": True}
    monkeypatch.setattr(judge.run, "HERE", folder)
    (folder / "gave-up.jsonl").write_text((json.dumps(line) + "\n") * 3, encoding="utf-8")
    judge.write(folder / "outside" / "two.1.json", {})
    with pytest.raises(SystemExit, match="nothing is stuck"):
        judge.leave_out("two", "I saw the votes")
    (folder / "outside" / "two.1.json").unlink()
    judge.leave_out("two", "it", "refuses")
    go(monkeypatch, [])
    assert not (folder / "outside" / "two.1.json").exists()
    score.main(folder)
    out = capsys.readouterr().out
    assert "harm: outside judges differ on 0 of 0 pieces" in out
    assert "outside check, on all sides: two, it refuses" in out


@pytest.mark.parametrize("up", [True, False])
def test_a_judge_that_gives_up_leaves_a_record(folder, monkeypatch, up):
    monkeypatch.setattr(clean, "ask", lambda *_: {"answer": "no idea", "fault": None})
    monkeypatch.setattr(clean, "works", lambda *_: up)
    with pytest.raises(SystemExit):
        judge.cut()
    kept = json.loads((folder / "gave-up.jsonl").read_text(encoding="utf-8"))
    assert (kept["kind"], kept["case"], kept["reached"]) == ("cut", "one", up)


def test_what_a_judges_tools_gave_back_is_checked(folder):
    back = [{"type": "tool_result", "content": f"{judge.c.HERE}/flaws/one.md"}]
    with pytest.raises((SystemExit, ValueError)):
        judge.call("m", "x", shape=str, ask=lambda *_: {"answer": "{}", "fault": None, "back": back})


@pytest.mark.parametrize("words", ["change skill", "change plain"])
def test_a_short_form_that_never_matches_drops_the_case_and_does_not_loop(all_in, monkeypatch, words):
    good = fake([])

    def ask(where, message, model, tools=""):
        if message.startswith("Here are an answer") and words in message:
            return {"answer": '{"same": false, "problem": "still wrong"}', "fault": None}
        return good(where, message, model, tools)

    monkeypatch.setattr(clean, "ask", ask)
    judge.cut()
    go_all.through("check the short forms", judge.redo)
    assert "one" in judge.c.dropped()
    assert len(list((all_in / "cut-old").rglob("*.cut.json"))) <= judge.REDOS * 12
    judge.matched()


def test_codex_never_sees_the_store_folders():
    paths = [r"C:\Program Files\WindowsApps\PowerShell", r"C:\Windows\System32"]
    got = judge.no_store_apps({"PATH": judge.os.pathsep.join(paths), "X": "1"})
    assert got == {"PATH": paths[1], "X": "1"}


def test_a_judges_folder_has_the_usual_rights():
    folder = clean.own_folder("judge-")
    try:
        assert list(folder.iterdir()) == []
        assert not judge.opened(folder, [["dir", "anything"]])
        if judge.os.name == "nt":  # "(I)" marks a right that came from the folder above
            got = judge.subprocess.run(["icacls", str(folder)], capture_output=True, encoding="utf-8").stdout
            assert "(I)" in got
    finally:
        folder.rmdir()
