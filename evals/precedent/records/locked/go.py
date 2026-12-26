"""The whole eval with one command, after `run.py fix`. Stopped halfway, it goes on where it was.

    python go.py          every run, every judging step, then the score
    python go.py 9        only the next 9 runs, and no judging yet

A fault ends one run or one judging call, never the whole eval. That run is made again after the others,
three goes at most, and the limit is the same for every side. While the service or this PC is down, the
script waits. Only these end it: a fixed file that changed, a third case that can't be finished, a day of
waiting, or a step that fails three times in a row without getting any further.
"""

import sys

import cases as c
import judge
import run
import score
import sources


def steps():
    """In this order, because no judge may hear what happened later before the first votes are in."""
    yield "sources named", sources.pick
    for n in (1, 2, 3):
        yield f"are the sources real, checker {n}", lambda n=n: sources.check(n)
    yield "short forms", judge.cut
    yield "check the short forms", judge.redo
    for n in (1, 2, 3):
        yield f"judge {n}", lambda n=n: judge.judge(n)
    for n in (1, 2, 3):
        yield f"found the flaw, judge {n}", lambda n=n: judge.found(n)
    yield "same advice twice", once(judge.HERE / "same.json", judge.same)
    for n in (1, 2, 3):
        yield f"outside judge {n}", lambda n=n: judge.outside(n)
    yield "gather", judge.gather
    yield "score", score.main


def once(made, step):
    return lambda: None if made.exists() else step()


def got_to():
    """How much is kept. A step that failed and left this the same got no further."""
    return sum(p.stat().st_size for p in run.HERE.rglob("*") if p.is_file() and "__pycache__" not in p.parts)


def through(name, step):
    """Do a step to its end, around whatever breaks in single calls."""
    idle = 0
    while True:
        run.unchanged()
        before = got_to()
        try:
            return run.patiently(step)
        except (run.Down, run.TooManyLeaks):
            raise
        except (Exception, SystemExit) as e:
            print(f"{name}: {type(e).__name__}: {str(e)[:400]}", flush=True)
            why = e
        run.give_up(c.load())
        if name.startswith("outside"):
            for case in c.load():
                if case not in c.dropped("outside") and judge.stuck_outside(case):
                    judge.leave_out(case, "the other company's judges could not do it, three times over")
        idle = idle + 1 if got_to() == before else 0
        if idle >= run.STUCK:
            raise SystemExit(f"{name} got no further, three times in a row: {why}")


def main(*some):
    if hasattr(sys.stdout, "reconfigure"):  # a reply can hold signs that this PC's own encoding lacks
        sys.stdout.reconfigure(encoding="utf-8", errors="backslashreplace")
    try:
        run.main("all", *some)
    except run.TooManyLeaks as e:
        print(f"RESULT: {e}")
        return
    if some:
        return
    for name, step in steps():
        print(f"\n== {name}", flush=True)
        through(name, step)


if __name__ == "__main__":
    main(*sys.argv[1:])
