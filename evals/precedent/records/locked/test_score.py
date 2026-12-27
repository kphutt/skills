import itertools

import pytest

import score as s

SOURCES = {
    **dict.fromkeys(("named", "checked", "real", "says"), 1),
    **{"made_up": 0, "unsourced": False, "main": "good", "clear": True, "main_date": "before"},
}
YES = {
    "kind": "change",
    "right": [True, True],
    "worth": [True, True],
    "found": [True, True],
    "sources": SOURCES,
}
NO = {
    "kind": "change",
    "right": [False, False],
    "worth": [False, False],
    "found": [False, False],
    "sources": SOURCES,
}
QUIET = {"kind": "silent", "sources": SOURCES}


def make(flawed, fine):
    """Each entry is a (plain, expert, skill) triple."""
    cases, judged = {}, {}
    for group, items in (("flawed", flawed), ("fine", fine)):
        for i, triple in enumerate(items):
            cases[f"{group}{i}"] = {"group": group}
            judged[f"{group}{i}"] = dict(zip(s.SIDES, triple, strict=True))
    return cases, judged


FINE = [(QUIET, QUIET, QUIET)] * 20


def run(flawed, fine=FINE):
    return s.score(*make(flawed, fine))


def test_way_better_needs_both_leads_and_little_harm():
    flawed = [(NO, NO, YES)] * 10 + [(YES, YES, YES)] * 30
    assert run(flawed)["result"] == "way"
    assert run([(NO, NO, YES)] * 9 + [(YES, YES, YES)] * 31)["result"] == "better"
    assert run(flawed, [(QUIET, QUIET, NO)] * 3 + FINE[:17])["result"] == "way"
    r = run(flawed, [(QUIET, QUIET, NO)] * 4 + FINE[:16])
    assert (r["result"], r["missed"]) == ("way_harm", ["harm"])


def test_a_big_lead_that_luck_could_give_does_not_pass():
    # 25 ahead, 15 behind: a lead of 10 of 40, but luck does that 7.7 times in 100.
    r = run([(NO, NO, YES)] * 25 + [(YES, YES, NO)] * 15)
    assert r["leads"]["plain"]["lead"] == 0.25
    assert r["result"] == "unclear"


def test_each_other_result():
    n = 40
    pad = lambda some: some + [(YES, YES, YES)] * (n - len(some))  # noqa: E731
    assert run(pad([(NO, YES, YES)] * 12))["result"] == "plain_only"
    assert run(pad([(YES, NO, YES)] * 12))["result"] == "expert_only"
    assert run(pad([(YES, NO, NO)] * 12))["result"] == "worse"
    assert run(pad([]))["result"] == "unclear"


def test_every_outcome_has_one_named_result():
    for a, b, c, d, ok in itertools.product(
        (0, 3, 9, 10, 25), (0, 9, 15), (0, 3, 9, 10, 25), (0, 9, 15), (0, 1)
    ):
        if a + b > 40 or c + d > 40:
            continue
        leads = {
            o: {"ahead": u, "behind": v, "luck": s.luck(u, v), "luck_worse": s.luck(v, u)}
            for o, u, v in (("plain", a, b), ("expert", c, d))
        }
        key, missed = s.verdict(leads, bool(ok), 40)
        assert key in s.VERDICTS
        assert (key == "way") == (not missed)


def test_leave_it_alone_is_right_only_on_fine_work():
    r = run([(QUIET, NO, YES)] * 10, [(QUIET, NO, YES)] * 5)
    assert r["flawed"]["useful"] == {"plain": 0, "expert": 0, "skill": 10}
    assert r["fine"]["useful"] == {"plain": 5, "expert": 0, "skill": 5}
    assert r["fine"]["harm"] == {"plain": 0, "expert": 5, "skill": 0}


def test_useful_advice_that_misses_the_flaw_decides_nothing():
    near = {**YES, "found": [False, False]}
    r = run([(NO, NO, near)] * 40)
    assert (r["result"], r["leads"]["plain"]["lead"]) == ("unclear", 0)
    assert r["useful_leads"]["plain"]["lead"] == 1
    assert run([(NO, NO, {**NO, "found": [True, True]})] * 40)["result"] == "way"


def test_a_find_that_rests_on_a_false_source_does_not_count():
    false = {**YES, "sources": {**SOURCES, "main": "false"}}
    cases, judged = make([(NO, NO, false)] * 40, FINE)
    assert s.score(cases, judged)["result"] == "unclear"
    assert s.score(cases, judged, rule=False)["result"] == "way"


def test_groups_are_never_mixed():
    r = run([(NO, NO, YES)] * 10, [(YES, YES, NO)] * 10)
    assert r["leads"]["plain"]["ahead"] == 10
    assert r["leads"]["plain"]["behind"] == 0
    assert r["extra_harm"] == 1


def test_a_third_judge_settles_a_split():
    split = {
        "kind": "change",
        "right": [True, False, True],
        "worth": [False, True, False],
        "found": [True, True],
        "sources": SOURCES,
    }
    got = s.settle("c", "flawed", "skill", split)
    assert (got["right"], got["useful"], got["found"]) == (True, False, True)


def test_a_run_that_broke_twice_helps_nobody():
    r = run([({"kind": "failed"}, YES, YES)] * 10, [({"kind": "failed"}, QUIET, QUIET)] * 5)
    assert r["flawed"]["useful"]["plain"] == 0
    assert (r["fine"]["useful"]["plain"], r["fine"]["harm"]["plain"]) == (0, 5)
    assert r["flawed"]["failed"]["plain"] == 10


@pytest.mark.parametrize(
    "spoil",
    [
        lambda c, j: c["flawed0"].pop("group"),
        lambda c, j: c["flawed0"].update(group="F"),
        lambda c, j: j.pop("flawed0"),
        lambda c, j: j.update(extra=j["flawed0"]),
        lambda c, j: j["flawed0"].pop("skill"),
        lambda c, j: j["flawed0"].update(skill={}),
        lambda c, j: j["flawed0"].update(skill={**YES, "right": [True]}),
        lambda c, j: j["flawed0"].update(skill={**YES, "right": [True, False]}),
        lambda c, j: j["flawed0"].update(skill={**YES, "worth": [1, 1]}),
        lambda c, j: j["flawed0"].update(skill={k: v for k, v in YES.items() if k != "found"}),
        lambda c, j: j["flawed0"].update(skill={k: v for k, v in YES.items() if k != "sources"}),
        lambda c, j: j["flawed0"].update(skill={**YES, "sources": {**SOURCES, "main": "maybe"}}),
        lambda c, j: [(c.pop(k), j.pop(k)) for k in list(c) if k.startswith("fine")],
        lambda c, j: (c.clear(), j.clear()),
    ],
)
def test_a_gap_stops_the_score(spoil):
    cases, judged = make([(YES, YES, YES)] * 3, FINE[:2])
    judged["flawed0"] = dict(judged["flawed0"])
    spoil(cases, judged)
    with pytest.raises(s.Gap):
        s.score(cases, judged)


def test_luck():
    assert s.luck(6, 0) == 1 / 64
    assert round(s.luck(8, 2), 4) == 0.0547
    assert s.luck(0, 0) == 1


def test_cost_needs_every_side():
    runs = [{"side": x, "seconds": 60 * n, "tokens": n} for x in s.SIDES for n in (1, 2, 9)]
    assert s.cost(runs)["skill"] == {"minutes": 2.0, "tokens": 2}
    with pytest.raises(s.Gap):
        s.cost(runs[:3])


def test_a_skill_that_breaks_on_fine_work_is_not_way_better():
    flawed = [(NO, NO, YES)] * 12 + [(YES, YES, YES)] * 28
    broke = {"kind": "failed"}
    assert run(flawed, [(QUIET, QUIET, broke)] * 20)["result"] == "way_harm"


def test_it_says_when_another_side_leaves_no_room():
    r = run([(YES, NO, YES)] * 31 + [(NO, NO, YES)] * 9)
    assert s.cannot(r) == ["plain"]
    assert s.cannot(run([(YES, NO, YES)] * 30 + [(NO, NO, YES)] * 10)) == []


def test_a_false_main_source_makes_good_advice_useless_unless_the_rule_is_off():
    false = {**YES, "sources": {**SOURCES, "main": "false"}}
    cases, judged = make([(YES, YES, false)], [(QUIET, QUIET, false)])
    on, off = s.score(cases, judged), s.score(cases, judged, rule=False)
    assert (on["flawed"]["useful"]["skill"], off["flawed"]["useful"]["skill"]) == (0, 1)
    assert (on["fine"]["harm"]["skill"], off["fine"]["harm"]["skill"]) == (1, 0)
    unsure = {**YES, "sources": {**SOURCES, "main": "not checked"}}
    assert run([(NO, NO, unsure)])["flawed"]["useful"]["skill"] == 1
