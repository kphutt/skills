"""The whole eval with one command, after `run.py fix`. Stopped halfway, it goes on where it was.

    python go.py          every run, every judging step, then the score
    python go.py 9        only the next 9 runs, and no judging yet

A stop (a usage limit, a login fault) ends it with the reason. Mend the cause and start it again:
nothing that is kept is made twice.
"""

import sys

import judge
import run
import score


def steps():
    """In this order, because no judge may hear what happened later before the first votes are in."""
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


def main(*some):
    run.main("all", *some)
    if some:
        return
    for name, step in steps():
        print(f"\n== {name}", flush=True)
        run.unchanged()
        step()


if __name__ == "__main__":
    main(*sys.argv[1:])
