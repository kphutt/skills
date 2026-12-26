import json
import re

import pytest

import go as go_all
import judge
import score
from tool import clean

CASES = {
    "one": {
        "group": "flawed",
        "date": "2026-01-01",
        "with_code": False,
        "outside_fact": False,
        "close_call": False,
    },
    "two": {
        "group": "fine",
        "date": "2020-01-01",
        "with_code": False,
        "outside_fact": False,
        "close_call": False,
    },
}


@pytest.fixture
def folder(tmp_path, monkeypatch):
    monkeypatch.setattr(judge, "HERE", tmp_path)
    monkeypatch.setattr(judge.c, "load", lambda gone=False: CASES)
    (tmp_path / "cases.json").write_text(json.dumps(CASES), encoding="utf-8")
    for case in CASES:
        for side in score.SIDES:
            text = "leave it" if (case, side) == ("two", "plain") else f"change {side}"
            for n in (1, 2):
                judge.write(
                    tmp_path / "answers" / case / f"{side}.{n}.json",
                    {"answer": text, "failed": False, "seconds": 60, "tokens": 5},
                )
    known = {"one": {"known": False}, "two": {"known": True}}
    (tmp_path / "memory.json").write_text(json.dumps(known), encoding="utf-8")
    (tmp_path / "flaws").mkdir()
    (tmp_path / "flaws" / "one.md").write_text("the flaw", encoding="utf-8")
    return tmp_path


def fake(seen, differs=False):
    """Stands in for every model. It likes the skill's advice, wherever it stands."""

    def ask(_folder, message, model, _tools=""):
        seen.append(message)
        if message.startswith("Below is"):
            text = re.search(r"<<<\n(.*?)\n>>>", message, re.S)[1]
            quiet = text == "leave it"
            reply = {"leave_alone": quiet, "change": "" if quiet else text, "why": "because"}
        elif message.startswith("Here are"):
            reply = {"same": True}
        elif message.startswith("Someone shortened"):
            reply = {"same": True, "problem": ""}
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
    assert got["skill"] == {"kind": "change", "right": [True] * 2, "worth": [True] * 2, "found": [True] * 2}
    assert got["plain"]["right"] == [False, False]
    assert judge.read(folder / "judged" / "two.json")["plain"] == {"kind": "silent"}
    score.main(folder)
    out = capsys.readouterr().out
    assert "flawed, useful: plain 0 of 1, expert 0 of 1, skill 1 of 1" in out
    assert "outside judges differ on 0 of 5 pieces" in out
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
    assert again.startswith(" (decides nothing, too few to judge)")
    assert "fine, before 2025: plain 1, expert 0, skill 0 of 1" in out
    assert "flawed, before 2025: plain 0, expert 0, skill 0 of 1" in out
    assert "flawed, from 2025: plain 0, expert 0, skill 0 of 1" in out


def test_outside_judges_who_differ_too_often_leave_no_result(folder, monkeypatch, capsys):
    def no(_folder, message, *_):
        votes = {
            x: {"right": False, "worth": False, "reason": "r"} for x in re.findall(r"Advice (\w):", message)
        }
        return {"answer": json.dumps(votes), "fault": None}

    go(monkeypatch, [], how_outside=no)
    score.main(folder)
    out = capsys.readouterr().out
    assert "differ on 2 of 5" in out and "weren't good enough to say" in out


@pytest.mark.parametrize("gone", ["outside/one.2.json", "same.json", "memory.json"])
def test_no_score_without_every_check(folder, monkeypatch, gone):
    go(monkeypatch, [])
    (folder / gone).unlink()
    with pytest.raises((score.Gap, OSError)):
        score.main(folder)


def test_a_refused_short_form_stops_the_judges_until_it_is_redone(folder, monkeypatch):
    seen, bad = [], [True]
    good = fake(seen)

    def ask(where, message, model, tools=""):
        if message.startswith("Someone shortened") and "change skill" in message and bad:
            bad.pop()
            return {"answer": '{"same": false, "problem": "turned around"}', "fault": None}
        return good(where, message, model, tools)

    monkeypatch.setattr(clean, "ask", ask)
    judge.cut()
    assert len(judge.check()) == 1
    with pytest.raises(SystemExit, match="does not match"):
        judge.judge(1)
    seen.clear()
    judge.redo()
    again = next(m for m in seen if m.startswith("Below is"))
    assert "turned around" in again and not re.search(r"skill\.|side|catalyst", again)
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
    monkeypatch.setattr(judge, "pinned", lambda: None)
    (folder / "answers" / "one" / "skill.2.json").unlink()
    judge.write(folder / "repeats.json", {"one": {"why": "stuck", "stuck": ["skill.2"]}})
    go(monkeypatch, [])
    assert set(judge.read(folder / "same.json")) == {f"two {s}" for s in score.SIDES}
    score.main(folder)
    out = capsys.readouterr().out
    assert "skill 1 of 1" in out and "without its extra runs, on all sides: one, stuck" in out


def test_a_drawn_case_the_outside_judges_cannot_do_is_left_out_and_shown(folder, monkeypatch, capsys):
    monkeypatch.setattr(judge.c, "HERE", folder)
    monkeypatch.setattr(judge, "pinned", lambda: None)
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
    assert "of 3 pieces" in out and "outside check, on all sides: two, it refuses" in out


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
        if message.startswith("Someone shortened") and words in message:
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
