"""Tests for check_backlog.py. Run: python -m pytest scripts/test_check_backlog.py"""

import subprocess
import sys
from pathlib import Path

SCRIPT = Path(__file__).with_name("check_backlog.py")
HEAD = "| # | Item | Who | Effort | Description | Next step | Done when |\n|---|---|---|---|---|---|---|\n"
BLOCKED = "| # | Item | Who | Effort | Description | Next step | Done when | Since |\n|---|---|---|---|---|---|---|---|\n"


def backlog(next_id="X-3", ready="", blocked="", extra=""):
    return (
        f"Next ID: {next_id}\n\n## In progress\n\n{HEAD}\n## Blocked\n\n{BLOCKED}{blocked}\n"
        f"## Ready to build\n\n{HEAD}{ready}\n## Needs definition\n\n{HEAD}{extra}"
    )


ARCHIVE = "| # | Item |\n|---|---|\n| X-1 | done |\n"


def run(tmp_path, text, archive=ARCHIVE):
    (tmp_path / "p-backlog.md").write_text(text, encoding="utf-8")
    (tmp_path / "p-archive.md").write_text(archive, encoding="utf-8")
    (tmp_path / "p-notes.md").write_text("", encoding="utf-8")
    r = subprocess.run([sys.executable, str(SCRIPT), "p", "X", str(tmp_path)], capture_output=True, text=True)
    return r.returncode, r.stdout


ROW2 = "| X-2 | a | agent | S | d | n | it works |\n"


def test_clean(tmp_path):
    assert run(tmp_path, backlog(ready=ROW2))[0] == 0


def test_missing_file(tmp_path):
    assert run(tmp_path, backlog(ready=ROW2))[0] == 0
    (tmp_path / "p-notes.md").unlink()
    r = subprocess.run([sys.executable, str(SCRIPT), "p", "X", str(tmp_path)], capture_output=True, text=True)
    assert r.returncode == 2


def test_gap_in_sequence(tmp_path):
    code, out = run(tmp_path, backlog(next_id="X-4", ready="| X-3 | a | agent | S | d | n | ok |\n"))
    assert code == 1 and "missing" in out


def test_low_next_id(tmp_path):
    assert run(tmp_path, backlog(next_id="X-2", ready=ROW2))[0] == 1


def test_next_lines_disagree(tmp_path):
    code, out = run(tmp_path, backlog(ready=ROW2) + "\nNext ID: X-9\n")
    assert code == 1 and "disagree" in out


def test_blocks_without_blocked_by(tmp_path):
    ready = "| X-2 | a | agent | S | Blocks X-3 | n | ok |\n| X-3 | b | agent | S | d | n | ok |\n"
    code, out = run(tmp_path, backlog(next_id="X-4", ready=ready))
    assert code == 1 and "Blocked by" in out


def test_blocks_with_blocked_by(tmp_path):
    ready = "| X-2 | a | agent | S | Blocks X-3 | n | ok |\n| X-3 | b | agent | S | Blocked by X-2 | n | ok |\n"
    assert run(tmp_path, backlog(next_id="X-4", ready=ready))[0] == 0


def test_active_row_without_check(tmp_path):
    code, out = run(tmp_path, backlog(ready="| X-2 | a | agent | S | d | n |  |\n"))
    assert code == 1 and "no Done when" in out


def test_renamed_column(tmp_path):
    text = backlog(ready=ROW2).replace("Effort", "Size", 1)
    assert run(tmp_path, text)[0] == 1


def test_importable_without_running(tmp_path, monkeypatch):
    import importlib.util

    spec = importlib.util.spec_from_file_location("check_backlog", SCRIPT)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)  # must not run or exit
    assert mod.main(["x", "p", "X", str(tmp_path)]) == 2  # no files: fails closed
