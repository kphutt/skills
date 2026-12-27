"""Turn judged answers into one result, for any skill.

    python score.py

Every rule and mark is here in code. Anything missing or misshapen stops the run: a gap is never
read as a pass. `cases.json` lists the cases; one `<case>.json` in `judged/` holds what the judges
said about each side.
"""

import json
import math
import random
import statistics
import sys
from pathlib import Path

import leaks
import run
from cases import SIDES

HERE = Path(__file__).resolve().parent
OTHERS = SIDES[:2]
GROUPS = ("flawed", "fine")
SPLIT = "Not way better. Our judges and the outside judges differ on the rest, so both are shown"
MAIN = "found"  # the mark that decides: did the advice point at the flaw the project later fixed?
LEAD = 0.25  # a big win: ahead by at least this share of the flawed cases, against both others
LUCK = 0.05  # and luck would do that less often than this
HARM = 0.15  # on fine work, at most this much more needless change than the others' average
VERDICTS = {
    "way": "Way better, on these cases",
    "way_harm": "Finds the flaw much more often, but does harm on fine work, so not way better",
    "better": "Finds the flaw more often than both, but not way better",
    "plain_only": "Finds the flaw more often than a plain ask, with no clear gain over a good short prompt",
    "expert_only": "Finds the flaw more often than a good short prompt, with no clear gain over a plain ask",
    "worse": "Finds the flaw less often than at least one of the other two",
    "unclear": "No clear difference. That is not proof that there is none",
}


OVER = {
    "leaked": "dropped for all sides, because the ending showed twice",
    "leaked-repeats": "without its extra runs, because the ending showed twice in one",
}
GONE = {
    "dropped": "dropped for all sides",
    "repeats": "without its extra runs, on all sides",
    "outside": "left out of the outside check, on all sides",
}


SOURCES = {"named", "checked", "real", "says", "made_up", "unsourced", "main", "clear", "main_date"}


class Gap(Exception):
    """Something the score needs is missing or has the wrong shape."""


def need(ok, what):
    if not ok:
        raise Gap(what)


def majority(votes, what):
    """Two judges who agree settle it. If they differ, a third must have voted."""
    need(all(isinstance(v, bool) for v in votes), f"{what}: a vote is not true or false")
    need(len(votes) in (2, 3), f"{what}: {len(votes)} votes")
    if votes[0] == votes[1]:
        return votes[0]
    need(len(votes) == 3, f"{what}: the judges differ and no third has voted")
    return votes[2]


def settle(case, group, side, got, rule=True):
    """What one side did on one case. By the source rule, a change whose main source is false
    is no use, and finds nothing."""
    what = f"{case} {side}"
    need(isinstance(got, dict) and got.get("kind") in ("change", "silent", "failed"), f"{what}: no kind")
    out = dict.fromkeys(("right", "useful", "found", "harm", "silent", "failed", "false_source"), False)
    if got["kind"] != "failed":
        about = got.get("sources")
        need(isinstance(about, dict) and set(about) == SOURCES, f"{what}: its sources are not checked")
        need(about["main"] in ("good", "false", "not checked", "none"), f"{what}: no word on its main source")
    if got["kind"] == "failed":  # broken twice: useful to nobody, and on fine work a wasted ask
        return {**out, "failed": True, "harm": group == "fine"}
    if got["kind"] == "silent":  # "leave it alone" is the right answer only on fine work
        fine = group == "fine"
        return {**out, "silent": True, "right": fine, "useful": fine}
    votes = {}
    for field in ("right", "worth") + (("found",) if group == "flawed" else ()):
        need(isinstance(got.get(field), list), f"{what}: no votes on {field}")
        votes[field] = majority(got[field], f"{what} {field}")
    false = got["sources"]["main"] == "false"
    useful = votes["right"] and votes["worth"] and not (rule and false)
    return {
        **out,
        "right": votes["right"],
        "useful": useful,
        "found": votes.get("found", False) and not (rule and false),
        "harm": group == "fine" and not useful,
        "false_source": false,
    }


def luck(ahead, behind):
    """How often a fair coin gives at least this many wins (one-sided sign test)."""
    n = ahead + behind
    return sum(math.comb(n, k) for k in range(ahead, n + 1)) / 2**n


def spread(diffs, tries=10_000):
    """The range the true lead could be in: 95 of 100 redraws of the same cases fall inside."""
    rng = random.Random(0)
    means = sorted(sum(rng.choices(diffs, k=len(diffs))) / len(diffs) for _ in range(tries))
    return means[int(tries * 0.025)], means[int(tries * 0.975) - 1]


def against(rows, other, field):
    diffs = [int(r["skill"][field]) - int(r[other][field]) for r in rows]
    ahead, behind = diffs.count(1), diffs.count(-1)
    low, high = spread(diffs)
    return {
        "ahead": ahead,
        "behind": behind,
        "lead": (ahead - behind) / len(rows),
        "low": low,
        "high": high,
        "luck": luck(ahead, behind),
        "luck_worse": luck(behind, ahead),
    }


def verdict(leads, harm_ok, n):
    """Exactly one result for every possible outcome, and the marks that were missed."""
    clear = {o: leads[o]["luck"] < LUCK for o in OTHERS}
    big = {
        o: clear[o] and leads[o]["ahead"] - leads[o]["behind"] >= math.ceil(LEAD * n - 1e-9) for o in OTHERS
    }
    missed = [f"found the flaw, against the {o} ask" for o in OTHERS if not big[o]]
    if not harm_ok:
        missed.append("harm")
    if all(big.values()):
        key = "way" if harm_ok else "way_harm"
    elif any(leads[o]["luck_worse"] < LUCK for o in OTHERS):
        key = "worse"
    elif all(clear.values()):
        key = "better"
    elif clear["plain"]:
        key = "plain_only"
    elif clear["expert"]:
        key = "expert_only"
    else:
        key = "unclear"
    return key, missed


def score(cases, judged, rule=True):
    """cases: {name: {"group": ...}}; judged: {name: {side: votes}}. Returns the whole result."""
    need(cases, "no cases")
    need(set(judged) == set(cases), f"judged and cases differ: {sorted(set(judged) ^ set(cases))}")
    rows = {g: [] for g in GROUPS}
    for name in sorted(cases):
        group = cases[name].get("group")
        need(group in GROUPS, f"{name}: group is {group!r}")
        need(set(judged[name]) == set(SIDES), f"{name}: sides are {sorted(judged[name])}")
        rows[group].append(
            {"case": name, **{s: settle(name, group, s, judged[name][s], rule) for s in SIDES}}
        )
    for g in GROUPS:
        need(rows[g], f"no {g} cases")
    flawed, fine = rows["flawed"], rows["fine"]

    def count(rs, field):
        return {s: sum(r[s][field] for r in rs) for s in SIDES}

    leads = {o: against(flawed, o, MAIN) for o in OTHERS}
    harm = count(fine, "harm")
    extra = (harm["skill"] - sum(harm[o] for o in OTHERS) / 2) / len(fine)
    key, missed = verdict(leads, extra <= HARM + 1e-9, len(flawed))
    fields = ("right", "useful", "found", "silent", "failed")
    return {
        "result": key,
        "says": VERDICTS[key],
        "missed": missed,
        "leads": leads,
        "useful_leads": {o: against(flawed, o, "useful") for o in OTHERS},
        "extra_harm": extra,
        "flawed": {"cases": len(flawed), **{f: count(flawed, f) for f in fields}},
        "fine": {
            "cases": len(fine),
            **{f: count(fine, f) for f in ("right", "useful", "harm", "silent", "failed")},
        },
        "rows": rows,
    }


def agreement(judged):
    """How often the first two judges gave the same vote."""
    pairs = [
        got[f][:2]
        for sides in judged.values()
        for got in sides.values()
        if got["kind"] == "change"
        for f in ("right", "worth", "found")
        if f in got
    ]
    return sum(a == b for a, b in pairs), len(pairs)


def cost(runs):
    """Middle minutes and tokens per side. runs: [{"side", "seconds", "tokens"}], helpers included."""
    out = {}
    for s in SIDES:
        mine = [r for r in runs if r["side"] == s]
        need(mine, f"no runs for {s}")
        out[s] = {
            "minutes": round(statistics.median(r["seconds"] for r in mine) / 60, 1),
            "tokens": round(statistics.median(r["tokens"] for r in mine)),
        }
    return out


def cannot(r):
    """Which other side did so well that nobody could be far enough ahead of it."""
    n = r["flawed"]["cases"]
    return [o for o in OTHERS if n - r["flawed"][MAIN][o] < math.ceil(LEAD * n - 1e-9)]


def outside(folder, cases, judged, left_out=()):
    """The same answers with the other company's votes on what decides the result, and how often they differ.

    A case they could not do keeps our votes."""
    zero = dict.fromkeys(("pieces", "ours", "theirs", "only_ours", "only_theirs"), 0)
    counts = {what: {s: dict(zero) for s in SIDES} for what in ("found the flaw", "harm")}
    theirs = {}
    for name, case in cases.items():
        fine = case["group"] == "fine"
        kind, fields = ("outside", ("right", "worth")) if fine else ("outside-found", ("found",))
        theirs[name] = {s: dict(judged[name][s]) for s in SIDES}
        sides = [s for s in SIDES if judged[name][s]["kind"] == "change"]
        if name in left_out or not sides:
            continue
        files = [folder / kind / f"{name}.{n}.json" for n in (1, 2, 3)]
        said = [json.loads(p.read_text(encoding="utf-8")) for p in files if p.exists()]
        need(len(said) >= 2, f"{name}: no outside check yet")
        for side in sides:
            theirs[name][side] |= {f: [v[side][f] for v in said] for f in fields}
            field, mine = ("harm", counts["harm"]) if fine else (MAIN, counts["found the flaw"])
            a, b = (
                settle(name, case["group"], side, x[name][side], rule=False)[field] for x in (judged, theirs)
            )
            for key, yes in zip(mine[side], (True, a, b, a and not b, b and not a), strict=True):
                mine[side][key] += yes
    return theirs, counts


def steady(folder):
    """How often each side asked for the same change every time."""
    got = json.loads((folder / "same.json").read_text(encoding="utf-8"))
    out = {s: [v for k, v in got.items() if k.endswith(f" {s}")] for s in SIDES}
    need(all(out.values()), "a side has no repeats")
    return out


VOTED = {"flawed": ("found",), "fine": ("right", "useful", "harm")}  # what the outside judges vote on
LEADS = (("found the flaw", "leads"), ("useful (decides nothing)", "useful_leads"))


def show(title, r, more="", voted=None):
    """`voted` names the marks for each group when the votes behind the rest are someone else's."""
    print(f"\n{title}: {r['says']}{more}")
    for o in cannot(r):
        print(f"  the {o} ask did so well that no skill could be far enough ahead of it")
    if r["missed"]:
        print("  marks missed: " + "; ".join(r["missed"]))
    for g in GROUPS:
        part = r[g]
        for f, by in part.items():
            if f != "cases" and (voted is None or f in voted[g]):
                print(f"  {g}, {f}: " + ", ".join(f"{s} {by[s]} of {part['cases']}" for s in SIDES))
    both = [(says, o, x) for says, key in LEADS[: 1 if voted else 2] for o, x in r[key].items()]
    for says, o, x in both:
        print(
            f"  {says}, skill against {o}: ahead on {x['ahead']}, behind on {x['behind']}; lead "
            f"{100 * x['lead']:.0f} in 100, could be {100 * x['low']:.0f} to {100 * x['high']:.0f}; "
            f"luck does this {100 * x['luck']:.1f} times in 100"
        )
    print(f"  extra needless change on fine work: {100 * r['extra_harm']:.0f} in 100")


def show_sources(cases, judged, result):
    """Each side's sources, with no pass mark, and what the newer ones did."""
    rows = {x["case"]: x for g in GROUPS for x in result["rows"][g]}
    print("\nsources, up to three from each answer:")
    for s in SIDES:
        mine = {n: judged[n][s] for n in cases if judged[n][s]["kind"] != "failed"}
        all_of = {
            k: sum(x["sources"][k] for x in mine.values()) for k in sorted(SOURCES - {"main", "main_date"})
        }
        print(
            f"  {s}: {all_of['named']} named, {all_of['checked']} checked, {all_of['real']} real, "
            f"{all_of['says']} say what is claimed, {all_of['made_up']} made up; "
            f"{sum(x['sources']['main'] == 'none' for x in mine.values())} answers name none, "
            f"{all_of['unsourced']} lean on an outside claim with no source; "
            f"the main one is false in {sum(rows[n][s]['false_source'] for n in mine)} pieces of advice"
        )
        for when, says in (("after", "from after the plan"), ("no date", "with no clear date")):
            late = {n for n, x in mine.items() if x["kind"] == "change" and x["sources"]["main_date"] == when}
            harm = {n for n in cases if rows[n][s]["harm"]}
            fine = [n for n in cases if cases[n]["group"] == "fine"]
            print(
                f"    main source {says}: {len(late)} pieces of advice; harm {len(harm)} of {len(fine)} with "
                f"them, {len(harm - late)} of {len(set(fine) - late)} without"
            )


def main(folder=HERE):
    def load(name):
        return json.loads((folder / name).read_text(encoding="utf-8"))

    everyone, known = load("cases.json"), load("memory.json")
    gone = {k: load(f"{k}.json") if (folder / f"{k}.json").exists() else {} for k in GONE}
    need(all(len(x) <= run.MOST_DROPPED for x in gone.values()), "too many cases were dropped for a result")
    over = {k: load(f"{k}.json") if (folder / f"{k}.json").exists() else {} for k in OVER}
    need(len(over["leaked"]) <= run.MOST_LEAKED, "the ending leaked too often to say")
    dropped = {**gone["dropped"], **over["leaked"]}
    cases = {n: x for n, x in everyone.items() if n not in dropped}
    judged = {p.stem: json.loads(p.read_text(encoding="utf-8")) for p in (folder / "judged").glob("*.json")}
    need(set(known) == set(everyone), "the memory check and the cases differ")
    need(all(isinstance(k.get("known"), bool) for k in known.values()), "a case has no memory check")
    result = score(cases, judged)  # also proves the votes are whole before anything is shown

    theirs, counts = outside(folder, cases, judged, gone["outside"])
    for what, sides in counts.items():
        differ = sum(x["only_ours"] + x["only_theirs"] for x in sides.values())
        print(
            f"{what}: outside judges differ on {differ} of {sum(x['pieces'] for x in sides.values())} pieces"
        )
        for s, x in sides.items():
            print(
                f"  {s}: of {x['pieces']}, ours said yes to {x['ours']}, theirs to {x['theirs']}; "
                f"only ours {x['only_ours']}, only theirs {x['only_theirs']}"
            )
    for kind, says in {**GONE, **OVER}.items():
        for name, x in {**gone, **over}[kind].items():
            print(f"{says}: {name}, {x['why']} ({'; '.join(x['stuck'])})")
    again = score(cases, theirs)
    trusted = (again["result"] == "way") == (result["result"] == "way")
    if again["result"] != result["result"]:
        for r, who in ((result, "our judges"), (again, "the outside judges")):
            print(f"by {who} alone: {r['says']}. Marks missed: {'; '.join(r['missed']) or 'none'}")
        result["says"] = SPLIT if trusted else "The judges weren't good enough to say"
    same = steady(folder)
    rate = {s: sum(v) / len(v) for s, v in same.items()}
    made_up = {
        s: sum(j[s]["sources"]["made_up"] for j in judged.values() if "sources" in j[s]) for s in SIDES
    }
    more = "".join(f"; the {s} side made up {n} of its sources" for s, n in made_up.items() if n)
    if rate["skill"] < max(rate[o] for o in OTHERS):
        more += "; and asked again, the skill gives the same advice less often than another side"
    show("All cases (this one decides)", result, more)
    show("By the outside judges' votes (both must say way better, or neither)", again, voted=VOTED)
    show(
        "Without the rule on false sources, by our judges' votes (decides nothing)",
        score(cases, judged, rule=False),
    )
    show_sources(cases, judged, result)
    for says, out in (
        ("the model already knew", {n for n in cases if known[n]["known"]}),
        *(
            (
                f'marked "{x}" for a better way already out that day',
                {n for n, c in cases.items() if c["better_way"] == x},
            )
            for x in ("yes", "no", "not found")
        ),
        ("whose flaw needs an outside fact", {n for n, c in cases.items() if c["outside_fact"]}),
        ("that were a close call to pick", {n for n, c in cases.items() if c["close_call"]}),
        ("that came with their code", {n for n, c in cases.items() if c["with_code"]}),
    ):
        rest = {n: c for n, c in cases.items() if n not in out}
        print(f"cases {says}: {len(out)}")
        if out and {c["group"] for c in rest.values()} != set(GROUPS):
            print("without them a whole group is empty, so there is no second score")
        elif out:
            few = any(sum(c["group"] == g for c in rest.values()) < run.LEAST[g] for g in GROUPS)
            few = ", too few to judge" if few else ""
            label = f"Without the {len(out)} {says}, by our judges' votes (decides nothing{few})"
            show(label, score(rest, {n: judged[n] for n in rest}))
    print('\n"leave it alone", by the kind of plan and the year it was written:')
    rows = {x["case"]: x for g in GROUPS for x in result["rows"][g]}
    kinds = {}
    for n, x in cases.items():
        when = "from 2025" if x["date"] >= "2025" else "before 2025"
        kinds.setdefault((x["group"], when), []).append(n)
    for (group, when), mine in sorted(kinds.items()):
        said = ", ".join(f"{s} {sum(rows[n][s]['silent'] for n in mine)}" for s in SIDES)
        print(f"  {group}, {when}: {said} of {len(mine)}")

    agreed, votes = agreement(judged)
    print(f"\njudges gave the same vote on {agreed} of {votes}")
    print("this is a first look: after the rules were frozen, and before any counted run, the main mark was")
    print(
        "changed after another test's result, three judging questions were reworded and scripts were mended"
    )
    print("the web was open to every side, except the project's own pages, so a rerun will see another web")
    ended = leaks.by_side(SIDES)
    runs = [
        {"side": s, **json.loads((folder / "answers" / n / f"{s}.1.json").read_text(encoding="utf-8"))}
        for n in cases
        for s in SIDES
    ]
    days = sorted(str(r.get("at"))[:10] for r in runs)
    versions = sorted({str(r.get("version")) for r in runs})
    print(f"answers by {run.MODEL}, Claude Code {', '.join(versions)}, made {days[0]} to {days[-1]}")
    tries = sorted(p.name for p in (folder / "tries").glob("*.json"))
    for s, c in cost(runs).items():
        mine = [t for t in tries if f".{s}." in t]
        again, stops = (sum(word in t for t in mine) for word in (".try2.", ".stop"))
        looks = [r["web"] for r in runs if r["side"] == s]
        shut, held = (sum(bool(x.get(k)) for web in looks for x in web) for k in ("refused", "held"))
        print(
            f"  {s}: {c['minutes']} minutes, {c['tokens']} tokens (middle run); the same advice every "
            f"time on {sum(same[s])} of {len(same[s])}; {again} runs done again, {stops} stops; "
            f"{statistics.median(map(len, looks)):.0f} looks at the web (middle run), "
            f"{shut} refused and {held} answers held back in all; "
            f"{ended[s]} runs showed the ending"
        )


if __name__ == "__main__":
    try:
        run.unchanged()
        main()
    except (Gap, OSError, ValueError, KeyError) as e:
        sys.exit(f"no score: {e!r}")
