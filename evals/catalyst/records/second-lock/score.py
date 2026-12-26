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

import judge
import run
from cases import SIDES

HERE = Path(__file__).resolve().parent
OTHERS = SIDES[:2]
GROUPS = ("flawed", "fine")
LEAD = 0.25  # a big win: ahead by at least this share of the flawed cases, against both others
LUCK = 0.05  # and luck would do that less often than this
HARM = 0.15  # on fine work, at most this much more needless change than the others' average
TRUST = 0.2  # the outside judges may differ from ours on at most this share of the drawn pieces
VERDICTS = {
    "way": "Way better, on these cases",
    "way_harm": "Much more useful on flawed work, but it does harm on fine work, so not way better",
    "better": "Better than both, but not way better",
    "plain_only": "Better than a plain ask, with no clear gain over a good short prompt",
    "expert_only": "Better than a good short prompt, with no clear gain over a plain ask",
    "worse": "Worse than at least one of the other two",
    "unclear": "No clear difference. That is not proof that there is none",
}


GONE = {
    "dropped": "dropped for all sides",
    "repeats": "without its extra runs, on all sides",
    "outside": "left out of the outside check, on all sides",
}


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


def settle(case, group, side, got):
    """What one side did on one case."""
    what = f"{case} {side}"
    need(isinstance(got, dict) and got.get("kind") in ("change", "silent", "failed"), f"{what}: no kind")
    out = dict.fromkeys(("right", "useful", "found", "harm", "silent", "failed"), False)
    if got["kind"] == "failed":  # broken twice: useful to nobody, and on fine work a wasted ask
        return {**out, "failed": True, "harm": group == "fine"}
    if got["kind"] == "silent":  # "leave it alone" is the right answer only on fine work
        fine = group == "fine"
        return {**out, "silent": True, "right": fine, "useful": fine}
    votes = {}
    for field in ("right", "worth") + (("found",) if group == "flawed" else ()):
        need(isinstance(got.get(field), list), f"{what}: no votes on {field}")
        votes[field] = majority(got[field], f"{what} {field}")
    useful = votes["right"] and votes["worth"]
    return {
        **out,
        "right": votes["right"],
        "useful": useful,
        "found": votes.get("found", False),
        "harm": group == "fine" and not useful,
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


def against(rows, other):
    diffs = [int(r["skill"]["useful"]) - int(r[other]["useful"]) for r in rows]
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
    missed = [f"useful, against the {o} ask" for o in OTHERS if not big[o]]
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


def score(cases, judged):
    """cases: {name: {"group": ...}}; judged: {name: {side: votes}}. Returns the whole result."""
    need(cases, "no cases")
    need(set(judged) == set(cases), f"judged and cases differ: {sorted(set(judged) ^ set(cases))}")
    rows = {g: [] for g in GROUPS}
    for name in sorted(cases):
        group = cases[name].get("group")
        need(group in GROUPS, f"{name}: group is {group!r}")
        need(set(judged[name]) == set(SIDES), f"{name}: sides are {sorted(judged[name])}")
        rows[group].append({"case": name, **{s: settle(name, group, s, judged[name][s]) for s in SIDES}})
    for g in GROUPS:
        need(rows[g], f"no {g} cases")
    flawed, fine = rows["flawed"], rows["fine"]

    def count(rs, field):
        return {s: sum(r[s][field] for r in rs) for s in SIDES}

    leads = {o: against(flawed, o) for o in OTHERS}
    harm = count(fine, "harm")
    extra = (harm["skill"] - sum(harm[o] for o in OTHERS) / 2) / len(fine)
    key, missed = verdict(leads, extra <= HARM + 1e-9, len(flawed))
    fields = ("right", "useful", "found", "silent", "failed")
    return {
        "result": key,
        "says": VERDICTS[key],
        "missed": missed,
        "leads": leads,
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
    return [o for o in OTHERS if n - r["flawed"]["useful"][o] < math.ceil(LEAD * n - 1e-9)]


def outside(folder, cases, judged, everyone, left_out=()):
    """Per side, how many of the drawn pieces our judges and the outside ones called useful.

    `everyone` is the full list of cases, dropped ones too, so the draw stays the same."""
    counts = {s: {"pieces": 0, "ours": 0, "theirs": 0, "only_ours": 0, "only_theirs": 0} for s in SIDES}
    for name in judge.drawn(everyone):
        if name not in cases or name in left_out:  # dropped, or the outside judges could not do it
            continue
        files = [folder / "outside" / f"{name}.{n}.json" for n in (1, 2, 3)]
        said = [json.loads(p.read_text(encoding="utf-8")) for p in files if p.exists()]
        for side in SIDES:
            if judged[name][side]["kind"] != "change":
                continue
            need(len(said) >= 2, f"{name}: no outside check yet")
            theirs = [
                majority([v[side][f] for v in said], f"{name} {side} outside") for f in ("right", "worth")
            ]
            ours = settle(name, cases[name]["group"], side, judged[name][side])["useful"]
            mine, yes = counts[side], all(theirs)
            mine["pieces"] += 1
            mine["ours"] += ours
            mine["theirs"] += yes
            mine["only_ours"] += ours and not yes
            mine["only_theirs"] += yes and not ours
    need(sum(x["pieces"] for x in counts.values()), "the outside check has no pieces")
    return counts


def steady(folder):
    """How often each side asked for the same change every time."""
    got = json.loads((folder / "same.json").read_text(encoding="utf-8"))
    out = {s: [v for k, v in got.items() if k.endswith(f" {s}")] for s in SIDES}
    need(all(out.values()), "a side has no repeats")
    return out


def show(title, r, more=""):
    print(f"\n{title}: {r['says']}{more}")
    for o in cannot(r):
        print(f"  the {o} ask did so well that no skill could be far enough ahead of it")
    if r["missed"]:
        print("  marks missed: " + "; ".join(r["missed"]))
    for g in GROUPS:
        part = r[g]
        for f, by in part.items():
            if f != "cases":
                print(f"  {g}, {f}: " + ", ".join(f"{s} {by[s]} of {part['cases']}" for s in SIDES))
    for o, x in r["leads"].items():
        print(
            f"  useful, skill against {o}: ahead on {x['ahead']}, behind on {x['behind']}; lead "
            f"{100 * x['lead']:.0f} in 100, could be {100 * x['low']:.0f} to {100 * x['high']:.0f}; "
            f"luck does this {100 * x['luck']:.1f} times in 100"
        )
    print(f"  extra needless change on fine work: {100 * r['extra_harm']:.0f} in 100")


def main(folder=HERE):
    def load(name):
        return json.loads((folder / name).read_text(encoding="utf-8"))

    everyone, known = load("cases.json"), load("memory.json")
    gone = {k: load(f"{k}.json") if (folder / f"{k}.json").exists() else {} for k in GONE}
    need(all(len(x) <= run.MOST_DROPPED for x in gone.values()), "too many cases were dropped for a result")
    dropped = gone["dropped"]
    cases = {n: x for n, x in everyone.items() if n not in dropped}
    judged = {p.stem: json.loads(p.read_text(encoding="utf-8")) for p in (folder / "judged").glob("*.json")}
    need(set(known) == set(everyone), "the memory check and the cases differ")
    need(all(isinstance(k.get("known"), bool) for k in known.values()), "a case has no memory check")
    result = score(cases, judged)  # also proves the votes are whole before anything is shown

    counts = outside(folder, cases, judged, everyone, gone["outside"])
    total = sum(x["pieces"] for x in counts.values())
    differ = sum(x["only_ours"] + x["only_theirs"] for x in counts.values())
    print(f"outside judges differ on {differ} of {total} pieces")
    for s, x in counts.items():
        print(
            f"  {s}: of {x['pieces']}, ours called {x['ours']} useful, theirs {x['theirs']}; "
            f"only ours {x['only_ours']}, only theirs {x['only_theirs']}"
        )
    for kind, says in GONE.items():
        for name, x in gone[kind].items():
            print(f"{says}: {name}, {x['why']} ({'; '.join(x['stuck'])})")
    trusted = differ <= TRUST * total + 1e-9
    if not trusted:
        result["says"] = "The judges weren't good enough to say"
    same = steady(folder)
    rate = {s: sum(v) / len(v) for s, v in same.items()}
    more = ""
    if rate["skill"] < max(rate[o] for o in OTHERS):
        more = "; and asked again, the skill gives the same advice less often than another side"
    show("All cases (this one decides)", result, more)
    for says, out in (
        ("the model already knew", {n for n in cases if known[n]["known"]}),
        ("whose flaw needs an outside fact", {n for n, c in cases.items() if c["outside_fact"]}),
        ("that were a close call to pick", {n for n, c in cases.items() if c["close_call"]}),
        ("that came with their code", {n for n, c in cases.items() if c["with_code"]}),
    ):
        rest = {n: c for n, c in cases.items() if n not in out}
        print(f"cases {says}: {len(out)}")
        if out and {c["group"] for c in rest.values()} != set(GROUPS):
            print("without them a whole group is empty, so there is no second score")
        elif out and trusted:
            few = any(sum(c["group"] == g for c in rest.values()) < run.LEAST[g] for g in GROUPS)
            label = f"Without the {len(out)} {says} (decides nothing{', too few to judge' if few else ''})"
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
    print("the web was closed to every side, so what a skill does by looking things up was not tested")
    web = {s: 0 for s in SIDES}
    runs = [
        {"side": s, **json.loads((folder / "answers" / n / f"{s}.1.json").read_text(encoding="utf-8"))}
        for n in cases
        for s in SIDES
    ]
    for one in runs:
        web[one["side"]] += bool(one.get("web_tries"))
    days = sorted(str(r.get("at"))[:10] for r in runs)
    versions = sorted({str(r.get("version")) for r in runs})
    print(f"answers by {run.MODEL}, Claude Code {', '.join(versions)}, made {days[0]} to {days[-1]}")
    tries = sorted(p.name for p in (folder / "tries").glob("*.json"))
    for s, c in cost(runs).items():
        mine = [t for t in tries if f".{s}." in t]
        again, stops = (sum(word in t for t in mine) for word in (".try2.", ".stop"))
        print(
            f"  {s}: {c['minutes']} minutes, {c['tokens']} tokens (middle run); the same advice every "
            f"time on {sum(same[s])} of {len(same[s])}; {again} runs done again, {stops} stops; "
            f"tried the closed web in {web[s]} of {len(cases)} runs"
        )


if __name__ == "__main__":
    try:
        run.unchanged()
        main()
    except (Gap, OSError, ValueError, KeyError) as e:
        sys.exit(f"no score: {e!r}")
