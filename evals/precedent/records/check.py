"""Check the locked files against their codes, then print the score.

    python check.py locked

Before publishing, we cut some passages out of memory.json and out of our notes in the flaws folder. We also left
out test_extra.py, some tests of the scripts. All are locked, so score.py would stop there. This script checks
every other locked file first, says what differs, and then runs the folder's own score.py.
"""

import json
import runpy
import sys
from pathlib import Path

LEFT_OUT = "test_extra.py"


def differs(here, lock):
    """The locked files that don't match their code. Each must be one that cuts.json says we cut."""
    sys.path.insert(0, str(here / lock))
    import run

    was = json.loads((here / lock / "fixed.json").read_text(encoding="utf-8"))
    cuts = json.loads((here / "cuts.json").read_text(encoding="utf-8"))
    now = run.settled()
    found = sorted(n for n in was.keys() | now.keys() if was.get(n) != now.get(n))
    left_out = LEFT_OUT in found and LEFT_OUT not in now
    found = [n for n in found if n != LEFT_OUT or not left_out]
    for name in found:
        if name not in was or f"{lock}/{name}" not in cuts:
            raise SystemExit(f"{name} doesn't match its code, and we didn't cut anything there")
    return run, len(was), found, left_out


if __name__ == "__main__":
    # Path drops a slash at the end, which a shell may add. The rest stays, so a copy elsewhere isn't passed unread.
    here, lock = Path(__file__).resolve().parent, Path(sys.argv[1]).as_posix()
    run, many, found, left_out = differs(here, lock)
    print(f"{many - len(found) - left_out} of {many} locked files match their code")
    if left_out:
        print(f"  {LEFT_OUT} is missing, because we left it out")
    notes = [name for name in found if name.startswith("flaws/")]
    if notes:
        print(f"  {len(notes)} of our notes in the flaws folder differ, because we cut something out of them")
    for name in sorted(set(found) - set(notes)):
        print(f"  {name} differs, because we cut something out of it")
    run.unchanged = lambda: None
    runpy.run_path(str(here / lock / "score.py"), run_name="__main__")
