"""Run pytest on one Cosmic Ray mutant; exit 1 only when the tests caught it.

Cosmic Ray counts any nonzero exit as a kill. pytest exits 1 when a test fails, and 2 when
collection stops, which is how a mutant that breaks the import shows. Any other exit (an
internal error, a usage error, no tests collected) did not catch the mutant, so this prints
why and exits 0, and Cosmic Ray reports the mutant as survived.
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
    return 0


if __name__ == "__main__":
    sys.exit(verdict(pytest.main(sys.argv[1:])))
