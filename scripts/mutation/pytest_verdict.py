"""Run pytest on one poodle mutant, and exit 1 only when the tests caught it.

poodle counts exit 1 as caught, exit 0 as missed, and any other exit as caught with an error.
pytest exits 1 when a test fails and 2 when collection stops, which is how a mutant that
breaks the import shows, so both become 1. Any other pytest exit (an internal error, a usage
error, no tests collected) did not catch the mutant, so it becomes 3, which mutate.py reports
as not killed, and which fails poodle's run with no mutant.
"""

import sys

import pytest

CAUGHT = (pytest.ExitCode.TESTS_FAILED, pytest.ExitCode.INTERRUPTED)
NOT_CAUGHT = "not a test failure"


def verdict(code: int) -> int:
    if code in CAUGHT:
        return 1
    if code:
        print(f"pytest exit {int(code)}: {NOT_CAUGHT}")
        return 3
    return 0


if __name__ == "__main__":
    sys.exit(verdict(pytest.main(sys.argv[1:])))
