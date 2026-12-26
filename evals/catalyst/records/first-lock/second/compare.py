"""Did promptfoo's answers ask for the same change as the counted ones? Run it after `judge.py cut`.

    python second/compare.py

The rule is in README.md here. Answers it needs: uncounted/second/<case>/<side>.1.json from second.py,
and the counted runs 1 and 2 of the same cases.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import cases as c  # noqa: E402
import judge  # noqa: E402
import run  # noqa: E402
from cases import SIDES  # noqa: E402

CASES = 3
MATTERS = 3  # this many fewer matches than the tool has with itself


def picked(cases):
    """The first three repeated cases in name order. Dropped cases don't move the others up."""
    return sorted({name for name, _, n in run.plan(cases) if n == 2})[:CASES]


def short(text):
    got, _ = judge.call(judge.CUT.format(answer=text), judge.SMALL_MODEL, shape=judge.short_form)
    return got


def alike(one, two):
    if one["leave_alone"] or two["leave_alone"]:
        return one["leave_alone"] == two["leave_alone"]
    text = f"1. {one['change']}\n\n2. {two['change']}"
    reply, _ = judge.call(
        judge.SAME.format(n=2, advice=text),
        judge.JUDGE_MODEL,
        shape=lambda t: judge.last_json(t, ("same",)),
    )
    return reply["same"] is True


def main():
    run.unchanged()
    itself = other = 0
    cases = picked(c.load(gone=True))
    if gone := set(cases) & (set(c.dropped()) | set(c.dropped("repeats"))):
        raise SystemExit(f"{sorted(gone)}: left out of the eval, so there is no fair comparison")
    for case in cases:
        for side in SIDES:
            second = judge.read(judge.HERE / "uncounted" / "second" / case / f"{side}.1.json")
            kept = [judge.read(judge.HERE / "answers" / case / f"{side}.{n}.json") for n in (1, 2)]
            if second["fault"] or any(k["failed"] for k in kept):
                raise SystemExit(f"{case} {side}: a run broke, so there is no fair comparison")
            first, again = (judge.read(judge.HERE / "cut" / case / f"{side}.{n}.json") for n in (1, 2))
            itself += alike(first, again)
            other += alike(first, short(second["answer"]))
    says = "the tool may matter" if itself - other >= MATTERS else "promptfoo added nothing"
    print(f"same change: run 2 on {itself} of {CASES * len(SIDES)}, promptfoo on {other}. So {says}.")


if __name__ == "__main__":
    main()
