"""Check the locked files against their codes, then print the score.

    python check.py third-lock

Before publishing, we cut some passages out of memory.json and out of our notes in the flaws folder. We also
left out the pool folder, our notes on how we picked the plans, and test_extra.py, some tests of the scripts.
All are locked, so score.py would stop there. This script checks every other locked file first, says what
differs, and then runs the folder's own score.py.

A copy of the folder must keep its name, because cuts.json lists the cuts by it.
"""

import json
import sys
from pathlib import Path


def differs(folder):
    """The locked files that don't match their code. Each must be one that cuts.json says we cut."""
    sys.path.insert(0, str(folder))
    import run

    was = json.loads((folder / "fixed.json").read_text(encoding="utf-8"))
    cuts = json.loads((Path(__file__).parent / "cuts.json").read_text(encoding="utf-8"))
    now = run.settled()
    found = sorted(n for n in was.keys() | now.keys() if was.get(n) != now.get(n))
    left_out = [n for n in found if n.startswith(("pool/", "test_extra.py")) and n not in now]
    found = [n for n in found if n not in left_out]
    for name in found:
        if name not in was or f"{folder.name}/{name}" not in cuts:
            raise SystemExit(f"{name} doesn't match its code, and we didn't cut anything there")
    return run, len(was), found, len(left_out)


if __name__ == "__main__":
    folder = Path(sys.argv[1]).resolve()
    run, many, found, left_out = differs(folder)
    print(f"{many - len(found) - left_out} of {many} locked files match their code")
    if left_out:
        print(f"  {left_out} are files we left out: our notes on picking the plans, and test_extra.py")
    notes = [name for name in found if name.startswith("flaws/")]
    if notes:
        print(
            f"  {len(notes)} are our notes in the flaws folder, which we cut something out of before publishing"
        )
    for name in sorted(set(found) - set(notes)):
        print(f"  {name} differs, because we cut something out of it before publishing")
    run.unchanged = lambda: None
    import runpy

    runpy.run_path(str(folder / "score.py"), run_name="__main__")
