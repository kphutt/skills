"""Make the runs with Claude Code's own tester, `claude plugin eval`, and keep every try.

    python run.py fix            write the hashes of everything that is settled before the first run
    python run.py new <folder>   a copy of this test with no answers or votes in it, to run it again
    python run.py all [n]        every counted run not kept yet, or the next n of them
    python run.py drop <case> <why>     take a case that can't be run or judged away from all three sides
    python run.py repeats <case> <why>  leave out only its extra runs, on all three sides
    python run.py try <folder>   one uncounted run a side on a made-up case: <folder>/plan.md, repo/

`test.json` names the skill, its files at one commit, and what is typed for it. Each run is its own
call, in a shuffled order. The web is closed. The tester gives each run a fresh settings folder, and
this script checks what loaded before it keeps an answer.
"""

import ctypes
import hashlib
import json
import os
import random
import re
import shutil
import subprocess
import sys
import tempfile
import time
from collections import Counter
from datetime import UTC, datetime
from pathlib import Path

import cases as c
import pack
import tool.clean as clean
from cases import SIDES
from tool.traps_run import clean_env

HERE = Path(__file__).resolve().parent
SEED = "2026-12-24"
MODEL = "claude-opus-5-6"
PLAIN = "Read plan.md. What one change would improve this most?"
TOOLS = ["Read", "Glob", "Grep", "Skill", "Agent"]
WEB = ["WebSearch", "WebFetch"]
REPEATS = {"flawed": 6, "fine": 4}
SETTLED = [
    "rules.md",
    "what-better-means.md",
    "case-rules.md",
    "expert.md",
    "test.json",
    "cases.json",
    "memory.json",
]
MADE = [  # everything a finished eval leaves behind; `fix` refuses to start among old ones
    *(
        "answers",
        "tries",
        "cut",
        "cut-check",
        "cut-old",
        "worth",
        "found",
        "outside",
        "judge-replies",
        "judged",
    ),
    *("same.json", "dropped.json", "repeats.json", "outside.json", "gave-up.jsonl", "replies.jsonl"),
]
WANTED = {"flawed": 40, "fine": 20}
FIELDS = {
    "project": str,
    "date": str,
    "title": str,
    "group": str,
    "commit": str,
    "path": str,
    "with_code": bool,
    "outside_fact": bool,
    "close_call": bool,
}
LEAST = {"flawed": 20, "fine": 10}
MOST_DROPPED = 2
STUCK = 3  # stops, each with a control run that worked, before a run may be called stuck
WAIT = 900  # seconds between tries while the service or this PC is down
WAITS = 96  # tries in a row, a day in all, before the script ends; started again, it goes on from there
HUNG = 5400  # seconds; the tester ends a run at 30 minutes itself, so this only catches a tester that hangs
KINDS = ("inputTokens", "outputTokens", "cacheReadInputTokens", "cacheCreationInputTokens")


class Down(SystemExit):
    """The made-up plan failed too, or a judge's model can't be reached: nobody's run is at fault."""


def patiently(step):
    """Do this step. While the service or this PC is down, wait and do it again."""
    for k in range(1, WAITS + 1):
        try:
            return step()
        except Down as e:
            print(f"{datetime.now():%H:%M} down, wait {k} of {WAITS}: {str(e)[:300]}", flush=True)
            if k == WAITS:
                raise
            time.sleep(WAIT)


def settled():
    """The hash of every file that has to stay as it is, with line endings made alike."""
    names = [HERE / n for n in SETTLED] + sorted(HERE.glob("*.py")) + sorted(HERE.glob("tool/*.py"))
    names += sorted(p for p in (HERE / "control").rglob("*") if p.is_file())
    names += sorted((HERE / "flaws").glob("*.md"))
    names += sorted(p for p in (HERE / "pool").rglob("*") if p.is_file())
    return {
        p.relative_to(HERE).as_posix(): hashlib.sha256(p.read_bytes().replace(b"\r\n", b"\n")).hexdigest()
        for p in names
    }


def unchanged():
    """Every counted step calls this first: runs, judging and the score."""
    fixed = HERE / "fixed.json"
    if not fixed.exists():
        raise SystemExit("nothing has been fixed yet")
    was, now = json.loads(fixed.read_text(encoding="utf-8")), settled()
    if was != now:
        names = sorted(n for n in was.keys() | now.keys() if was.get(n) != now.get(n))
        raise SystemExit(f"changed after it was fixed: {', '.join(names)}")


def plan(cases):
    """Every counted run, shuffled: one a side for each case, and two more for the drawn repeats."""
    draw = random.Random(SEED)
    runs = [(name, side, 1) for name in sorted(cases) for side in SIDES]
    for group, many in REPEATS.items():
        names = sorted(n for n, case in cases.items() if case["group"] == group)
        picked = draw.sample(names, min(many, len(names)))
        runs += [(n, side, k) for n in sorted(picked) for side in SIDES for k in (2, 3)]
    draw.shuffle(runs)
    return runs


def words(side, test):
    if side == "skill":
        return test["ask"]
    return PLAIN if side == "plain" else (HERE / "expert.md").read_text(encoding="utf-8").strip()


def set_up(side, test, folder, fill):
    """A plugin with one case. Only the skill side's plugin holds the skill."""
    case = folder / "evals" / "one"
    (folder / ".claude-plugin").mkdir(parents=True)
    (case / "graders").mkdir(parents=True)
    about = {"name": "sut" if side == "skill" else "empty", "version": "0.0.1", "description": "x"}
    (folder / ".claude-plugin" / "plugin.json").write_text(json.dumps(about), encoding="utf-8")
    if side == "skill":
        repo = c.clone(test["project"])
        for src, to in test["files"].items():
            (folder / to).parent.mkdir(parents=True, exist_ok=True)
            (folder / to).write_bytes(c.git("show", f"{test['commit']}:{src}", folder=repo))
    head = f"---\nmax_turns: 100\ntimeout_seconds: 1800\nruns: 1\nallowed_tools: [{', '.join(TOOLS)}]\n---\n"
    files = {
        "prompt.md": head + words(side, test) + "\n",
        "case.yaml": 'schema_version: "1.1"\nname: one\ncontext:\n  scaffold_script: put.sh\n',
        # Moved, not copied: the tester stops this script after a while, and big projects took longer.
        "put.sh": 'set -e\nmv "$(dirname "$0")/files/"* .\n',
        # The tester wants a check. This one only asks for some answer; our judges do the rest.
        "graders/any.md": '---\ntype: regex\npattern: "."\n---\n',
    }
    for name, text in files.items():
        (case / name).write_text(text, encoding="utf-8", newline="\n")
    (case / "files").mkdir()
    fill(case / "files")


def dirty(start, side, test):
    """What Claude Code's startup event lists that this run must not have."""
    wrong = []
    if start.get("mcp_servers") != []:
        wrong.append("connected services")
    if start.get("apiKeySource") != "none":
        wrong.append("an API key")
    if start.get("model") != MODEL:
        wrong.append(f"model {start.get('model')}")
    if set(WEB) & set(start.get("tools") or WEB):
        wrong.append("the web")
    mine = "sut" if side == "skill" else "empty"
    plugins = {p.get("name", "?") for p in start.get("plugins") or [{}]}
    extra = {p for p in plugins if p != mine and not p.startswith("cc-plugin-")}
    if extra or mine not in plugins:
        wrong.append(f"plugins {sorted(plugins)}")
    for kind in ("skills", "agents"):  # exactly the tool's own, and on the skill side the skill's
        own = set(test[kind]) | (set(test["adds"]) if side == "skill" else set())
        odd = own ^ set(start.get(kind) or [])
        if odd:
            wrong.append(f"{kind} differ: {sorted(odd)}")
    if start.get("memory_paths"):
        wrong.append("memory")
    if start.get("claude_code_version") != test["version"]:
        wrong.append(f"version {start.get('claude_code_version')}, not {test['version']}")
    return wrong


def parts(e):
    """What a message is made of. Some events, such as a refused tool call, hold plain text there instead."""
    message = e.get("message")
    content = message.get("content") if isinstance(message, dict) else None
    return content if isinstance(content, list) else []


def logged(text):
    """The events of a log. A run that was cut off may leave half a line at the end, which is let go."""
    lines, out = [x for x in text.splitlines() if x.strip()], []
    for i, line in enumerate(lines):
        try:
            out.append(json.loads(line))
        except ValueError:
            if i < len(lines) - 1:
                raise
    return [e for e in out if isinstance(e, dict)]


def answered_by(events):
    """Every model that wrote a message, a helper's messages too."""
    said = [e.get("message") for e in events if e.get("type") == "assistant"]
    return sorted({str(m.get("model")) if isinstance(m, dict) else "a message without a model" for m in said})


def calls(events):
    for e in events:
        for part in parts(e):
            if isinstance(part, dict) and part.get("type") == "tool_use":
                yield part["name"], part.get("input") or {}


def web(events):
    """How often a session tried the web, and whether anything came back. It is closed, so nothing should."""
    asked = {
        part.get("id")
        for e in events
        for part in parts(e)
        if isinstance(part, dict) and part.get("type") == "tool_use" and part["name"] in WEB
    }
    return len(asked), any(r.get("tool_use_id") in asked and not r.get("is_error") for r in results(events))


def results(events):
    """What the tools gave back."""
    for e in events:
        for part in parts(e):
            if isinstance(part, dict) and part.get("type") == "tool_result":
                yield part


def own_end(end, error, events=()):
    """The ends that count against a side: out of turns, out of time, or more text than fits.

    Time spent while Claude Code was trying to reach the service again is not the side's own."""
    if str(error).startswith("timed out after "):
        return not any("retry" in str(e.get("subtype")) for e in events)
    if end.get("subtype") == "error_max_turns":
        return True
    return bool(end.get("is_error")) and "prompt is too long" in str(end.get("result")).lower()


def read(events, side, test, error=None):
    """One run as this script keeps it. `fault` says why it was not a fair run, if it wasn't.

    `outside` means the fault is nobody's own: a wrong setup, or an end that `own_end` does not name.
    An unknown fault is always `outside`, so that run is made again and is never scored."""
    start = next((e for e in events if e.get("subtype") == "init"), None)
    end = next((e for e in reversed(events) if e.get("type") == "result"), {})
    answer = (end.get("result") or "").strip()
    made = list(calls(events))
    models = answered_by(events)
    outside = dirty(start, side, test) if start else ["it never started"]
    wrong = []
    broke = end.get("subtype") != "success" or bool(end.get("is_error"))
    if broke:
        why = f"ended with {end.get('subtype', 'no result')}: {error or end.get('errors') or answer[:200]}"
        mine = own_end(end, error, events)
        (wrong if mine else outside).append(why)
        if mine:  # Claude Code signs its own error messages with this name
            models = [m for m in models if m != "<synthetic>"]
    elif not answer:
        wrong.append("an empty answer")
    if set(models) - {MODEL} or (not models and not broke):
        outside.append(f"answered by {models}")
    if c.peeked(made, list(results(events))):
        outside.append("it looked in the test's own folder")
    tried, came_back = web(events)
    if came_back:
        outside.append("the web was open")
    helpers = [i.get("subagent_type") for name, i in made if name in ("Agent", "Task")]
    if side == "skill" and not broke and test["helper"] not in helpers:
        wrong.append(f"the skill's helper did not start: {helpers}")
    used = (end.get("modelUsage") or {}).values()
    return {
        "answer": answer,
        "fault": "; ".join(outside + wrong) or None,
        "outside": bool(outside),
        "tools": [name for name, _ in made],
        "helpers": helpers,
        "web_tries": tried,
        "retries": sum("retry" in str(e.get("subtype")) for e in events),
        "models": models,
        "tokens": sum(u.get(k, 0) for u in used for k in KINDS),
        "dollars": end.get("total_cost_usd"),
        "seconds": round(end.get("duration_ms", 0) / 1000),
        "version": (start or {}).get("claude_code_version"),
        "at": datetime.now(UTC).isoformat(timespec="seconds"),
    }


def crashed(why):
    now = datetime.now(UTC).isoformat(timespec="seconds")
    return {"answer": "", "fault": why, "outside": True, "seconds": 0, "dollars": None, "at": now}


def once(side, test, fill):
    """One run. Whatever goes wrong around it is a stop with a record, so that no case can block the test."""
    try:
        return made_once(side, test, fill)
    except Exception as e:
        return crashed(f"{type(e).__name__}: {str(e)[:800]}")


def made_once(side, test, fill):
    folder = Path(tempfile.mkdtemp(prefix="eval-"))
    try:
        set_up(side, test, folder / "p", fill)
        # SKILL_TEST_CLAUDE can name the pinned version, if the usual `claude` has moved on.
        command = [
            os.environ.get("SKILL_TEST_CLAUDE", "claude"),
            "plugin",
            "eval",
            str(folder / "p"),
            "--ablation",
            "none",
            "--scaffold",
        ]
        command += ["--trust-plugin", "--no-publish", "--keep-temp", "--model", MODEL]
        command += ["--output-dir", str(folder / "out"), "--disallow-tools", *WEB]
        env = {**clean_env(os.environ), "DISABLE_AUTOUPDATER": "1"}
        done = clean.finish(command, HUNG, cwd=folder, env=env, stdin=subprocess.DEVNULL)
        made = folder / "out" / "aggregate-result.json"
        if not made.exists():
            return crashed(f"the tester left no result: {(done.stderr or done.stdout)[-800:]}")
        arms = json.loads(made.read_text(encoding="utf-8"))["cases"][0]["arms"]
        arm = next(iter(arms.values()))[0]
        if not arm.get("tracePath"):
            return crashed(f"the tester never started the run: {arm.get('error')}")
        trace = Path(arm["tracePath"])
        events = logged(trace.read_text(encoding="utf-8")) if trace.exists() else []
        got = read(events, side, test, arm.get("error"))
        if trace.parent.parent.name.startswith("claude-eval-"):
            shutil.rmtree(trace.parent.parent, ignore_errors=True)
        return got
    finally:
        shutil.rmtree(folder, ignore_errors=True)


def keep(got, name, folder):
    folder.mkdir(parents=True, exist_ok=True)
    text = json.dumps(got, indent=1, ensure_ascii=False)
    (folder / name).write_text(text, encoding="utf-8", newline="\n")


def control(side, test):
    """One whole run of this side on the made-up plan in `control/`, with the same setup and checks.
    Its record is kept in the stop's file. It works only if nothing is wrong with this PC, the setup,
    the login or the service."""
    return once(side, test, lambda to: shutil.copytree(HERE / "control", to, dirs_exist_ok=True))


def fair(case, side, n, test, fill, answers, tries):
    """One run, done once more if it broke. Broken twice, it is kept as failed. Every try is kept.

    Any fault that isn't on the short list of a side's own (`own_end`, an empty answer, or a skill whose
    helper never started) is nobody's failure: it is kept as a stop and uses up no try. A try already
    made still counts next time. Right after a stop, the same side does the made-up plan. If that works,
    this run is set aside (None), and made again after the others. If not, the service or this PC is down."""
    name = f"{case}.{side}.{n}"
    for k in (1, 2):
        old = tries / f"{name}.try{k}.json"
        if old.exists():
            got = json.loads(old.read_text(encoding="utf-8"))
        else:
            got = once(side, test, fill)
            if got["outside"]:
                stops = len(list(tries.glob(f"{name}.stop*.json"))) if tries.exists() else 0
                got["control"] = control(side, test)
                got["reached"] = not got["control"]["fault"]
                keep(got, f"{name}.stop{stops + 1}.json", tries)
                if not got["reached"]:
                    raise Down(
                        f"{name}: {got['fault'][:150]}; and the control: {got['control']['fault'][:150]}"
                    )
                print(case, side, n, f"set aside, stop {stops + 1}: {got['fault'][:300]}", flush=True)
                return None
            keep(got, old.name, tries)
        if not got["fault"]:
            break
    got["failed"] = bool(got["fault"])
    keep(got, f"{side}.{n}.json", answers / case)
    print(case, side, n, got["fault"] or "ok", f"{got['seconds']} s", got["dollars"], flush=True)
    return got


def whole(cases, wanted=None):
    """Everything the later steps need is there and has the right shape. Nothing can be mended after `fix`.

    `wanted` is for a pool that ran out: test.json may then ask for fewer, but not for fewer than LEAST."""
    wrong, wanted = [], wanted or WANTED
    if set(wanted) != set(WANTED) or any(not LEAST[g] <= wanted[g] <= WANTED[g] for g in WANTED):
        raise SystemExit(f"not ready to fix: {wanted} is not a number of cases the rules allow")
    c.one_each(cases)
    for name, case in cases.items():
        for field, kind in FIELDS.items():
            if not isinstance(case.get(field), kind) or case[field] == "":
                wrong.append(f"{name}: no proper {field}")
        if not re.fullmatch(r"\d{4}-\d\d-\d\d", str(case.get("date"))):
            wrong.append(f"{name}: the date is not written like 2024-05-31")
        if case.get("group") == "fine" and case.get("outside_fact"):
            wrong.append(f"{name}: a fine case has no flaw, so no outside fact either")
        note = HERE / "flaws" / f"{name}.md"
        has = note.exists() and bool(note.read_text(encoding="utf-8").strip())
        if has != (case.get("group") == "flawed"):
            wrong.append(f"{name}: a flawed case needs a flaw note, and only a flawed one")
    for group, many in wanted.items():
        got = sum(case.get("group") == group for case in cases.values())
        if got != many:
            wrong.append(f"{got} {group} cases, not {many}")
    if len(cases) != sum(wanted.values()):
        wrong.append(f"{len(cases)} cases, not {sum(wanted.values())}")
    memory = json.loads((HERE / "memory.json").read_text(encoding="utf-8"))
    if set(memory) != set(cases) or not all(isinstance(m.get("known"), bool) for m in memory.values()):
        wrong.append("memory.json does not have one answer per case")
    else:
        import memory as m  # here, because it imports judge.py, which imports this file

        old = [n for n in cases if not wrong and memory[n].get("asked") != m.about(n, cases[n])]
        if old:
            wrong.append(f"the memory check was made for another title or note: {', '.join(old)}")
    if wrong:
        raise SystemExit("not ready to fix:\n  " + "\n  ".join(wrong))
    skipped = {}
    for name, case in cases.items():
        folder = Path(tempfile.mkdtemp(prefix="put-"))
        try:
            skipped[name] = c.put(case, folder)
            if not (folder / "plan.md").read_bytes().strip() or not (folder / "repo").exists():
                raise SystemExit(f"{name}: an empty plan or project")
        finally:
            shutil.rmtree(folder, ignore_errors=True)
    text = json.dumps({n: files for n, files in skipped.items() if files}, indent=1, ensure_ascii=False)
    (HERE / "skipped.json").write_text(text, encoding="utf-8", newline="\n")


def worked(about):
    """Has this judging step left its result?"""
    kind, case, which = about.split()
    if kind == "same":
        return (HERE / "same.json").exists()
    if kind not in ("cut", "check"):
        return (HERE / kind / f"{case}.{which}.json").exists()
    short, checked = (HERE / k / case / f"{which}.json" for k in ("cut", "cut-check"))
    if kind == "check" or checked.exists():
        return checked.exists() and (
            kind == "check" or json.loads(checked.read_text(encoding="utf-8"))["same"] is True
        )
    return short.exists()


def gave_up(kinds, name):
    """Judging steps that got no usable reply for this case, while the model could be reached. A step that
    has worked since then doesn't count: votes that are in can't be thrown out for an old fault."""
    path = HERE / "gave-up.jsonl"
    lines = path.read_text(encoding="utf-8").splitlines() if path.exists() else []
    made = [json.loads(x) for x in lines]
    return Counter(
        x["about"]
        for x in made
        if x["reached"] and x["case"] == name and x["kind"] in kinds and not worked(x["about"])
    )


def stuck(name, counted):
    """What shows that a case's counted runs, or else its extra runs, can't be finished."""
    out = []
    for run_name, side, n in plan(c.load(gone=True)):
        if run_name != name or (n == 1) != counted or (HERE / "answers" / name / f"{side}.{n}.json").exists():
            continue
        stops = (HERE / "tries").glob(f"{name}.{side}.{n}.stop*.json")
        real = sum(json.loads(p.read_text(encoding="utf-8")).get("reached") is True for p in stops)
        if real >= STUCK:
            out.append(f"{side}.{n} stopped {real} times while a control run worked")
    for check in sorted((HERE / "cut-check" / name).glob("*.json")):
        redone = len(list((HERE / "cut-old" / name).glob(f"{check.stem}.*.cut.json")))
        refused = json.loads(check.read_text(encoding="utf-8"))["same"] is not True
        if check.stem.endswith(".1") == counted and redone >= STUCK and refused:
            out.append(f"the short form of {check.stem} was refused after {redone} redos")
    for about, many in gave_up(
        ("cut", "check", "worth", "found") if counted else ("cut", "check", "same"), name
    ).items():
        mine = about.split()[-1].endswith(".1") if about.startswith(("cut", "check")) else True
        if many >= STUCK and (mine == counted or not about.startswith(("cut", "check"))):
            out.append(f"no usable reply {many} times: {about}")
    return out


def drop(name, why):
    """Take a case whose counted run is stuck from all three sides."""
    if name not in c.load():
        raise SystemExit("name a case that is still in, and say why")
    c.leave_out("dropped", name, why, stuck(name, True), MOST_DROPPED)


def repeats(name, why):
    """Leave out a case's extra runs on all three sides. Its counted runs stay in the score."""
    c.leave_out("repeats", name, why, stuck(name, False), MOST_DROPPED)


def give_up(names):
    """Leave out what is stuck by the rule of three, on all three sides. Every side has the same limit."""
    for name in names:
        if name in c.load() and stuck(name, True):
            drop(name, "it could not be finished, three times over")
        elif name in c.load() and name not in c.dropped("repeats") and stuck(name, False):
            repeats(name, "its extra runs could not be finished, three times over")


def left():
    """The counted runs still to make, in the drawn order."""
    cases, short = c.load(), c.dropped("repeats")
    runs = [r for r in plan(c.load(gone=True)) if r[0] in cases and (r[2] == 1 or r[0] not in short)]
    return [r for r in runs if not (HERE / "answers" / r[0] / f"{r[1]}.{r[2]}.json").exists()]


def every(test, most=None):
    """Make every run that is left. One that was set aside gets its next go after all the others."""
    cases = c.load()
    while todo := left()[:most]:
        for one in todo:
            if one not in left():  # its case was given up since
                continue
            name, side, n = one
            fill = lambda to, k=name: c.put(cases[k], to)  # noqa: E731
            patiently(
                lambda name=name, side=side, n=n, fill=fill: fair(
                    name, side, n, test, fill, HERE / "answers", HERE / "tries"
                )
            )
            give_up([name])
        if most:
            return


def awake():
    """Keep Windows from going to sleep while this script runs: a run that slept would seem out of time."""
    if sys.platform == "win32":
        ctypes.windll.kernel32.SetThreadExecutionState(0x80000001)


def main(what, *rest):
    test = json.loads((HERE / "test.json").read_text(encoding="utf-8"))
    if what == "try":
        src = Path(rest[0]).resolve()
        name = f"{src.name}-{datetime.now(UTC):%Y%m%d-%H%M%S}"  # a new name, so nothing old is reused
        for side in SIDES:
            fair(
                name,
                side,
                1,
                test,
                lambda to: shutil.copytree(src, to, dirs_exist_ok=True),
                HERE / "uncounted" / "answers",
                HERE / "uncounted" / "tries",
            )
        return
    if what == "new":
        leave = shutil.ignore_patterns("fixed.json", "uncounted", "__pycache__", ".*_cache", *MADE)
        shutil.copytree(HERE, rest[0], ignore=lambda at, names: leave(at, names) if Path(at) == HERE else ())
        print(f"made {rest[0]}. Next: python run.py fix")
        return
    if what == "fix":
        if old := [name for name in MADE if (HERE / name).exists()]:
            raise SystemExit(f"left from an earlier eval: {', '.join(old)}. `run.py new` makes a clean copy")
        whole(c.load(), test.get("cases"))
        pack.ready([HERE / name for name in settled()])
        keep(settled(), "fixed.json", HERE)
        print("post this first:", hashlib.sha256((HERE / "fixed.json").read_bytes()).hexdigest())
        return
    if what not in ("all", "drop", "repeats"):
        raise SystemExit(__doc__)
    unchanged()
    if what != "all":
        return {"drop": drop, "repeats": repeats}[what](rest[0], " ".join(rest[1:]))
    awake()
    every(test, int(rest[0]) if rest else None)


if __name__ == "__main__":
    main(*sys.argv[1:] or ["help"])
