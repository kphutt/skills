"""What the ship-text tests share: the scripts on the import path, and the rule for Vale.

A test marked `needs_vale` is skipped where Vale is not installed, so a contributor without it
can still run the rest. CI sets SHIP_TEXT_REQUIRE_VALE, and then a missing Vale fails instead.
"""

import os
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))

# Git sets these when it runs a hook, and they outrank the folder git is run in. With them set,
# a throwaway repo's `git init` or commit would land in the repo being pushed.
for name in [n for n in os.environ if n.startswith("GIT_")]:
    del os.environ[name]


@pytest.fixture(autouse=True)
def private_list(tmp_path_factory, monkeypatch):
    """A list of private terms, so no test reads the one on this machine."""
    path = tmp_path_factory.mktemp("list") / "terms.txt"
    path.write_text("# mine\nZed Quill\nre:\\bQZ-\\d+\n", encoding="utf-8")
    monkeypatch.setenv("PUBLIC_READINESS_WORDS", str(path))
    return path


def pytest_configure(config):
    config.addinivalue_line("markers", "needs_vale: runs the real Vale")


def pytest_runtest_setup(item):
    if item.get_closest_marker("needs_vale"):
        # Imported here, not above: a script that fails to import must fail the tests that import
        # it, which a mutation run counts, and not stop the run before the first test.
        import lint

        try:
            lint.vale_binary()
        except lint.CannotCheck as exc:
            if os.environ.get("SHIP_TEXT_REQUIRE_VALE"):
                pytest.fail(str(exc))
            pytest.skip(str(exc))
