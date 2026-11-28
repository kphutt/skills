"""Tests for check_backlog.py. Run: python -m pytest scripts/test_check_backlog.py"""

import subprocess
import sys
from pathlib import Path

SCRIPT = Path(__file__).with_name("check_backlog.py")
HEAD = "| # | Item | Who | Effort | Description | Next step | Done when |\n|---|---|---|---|---|---|---|\n"
BLOCKED = "| # | Item | Who | Effort | Description | Next step | Done when | Since |\n|---|---|---|---|---|---|---|---|\n"


def backlog(next_id="XY-3", ready="", blocked="", extra=""):
    return (
        f"Next ID: {next_id}\n\n## In progress\n\n{HEAD}\n## Blocked\n\n{BLOCKED}{blocked}\n"
        f"## Ready to build\n\n{HEAD}{ready}\n## Needs definition\n\n{HEAD}{extra}"
    )


ARCHIVE = "| # | Item |\n|---|---|\n| XY-1 | done |\n"


def run(tmp_path, text, archive=ARCHIVE):
    (tmp_path / "p-backlog.md").write_text(text, encoding="utf-8")
    (tmp_path / "p-archive.md").write_text(archive, encoding="utf-8")
    (tmp_path / "p-notes.md").write_text("", encoding="utf-8")
    r = subprocess.run([sys.executable, str(SCRIPT), "p", "XY", str(tmp_path)], capture_output=True, text=True)
    return r.returncode, r.stdout


ROW2 = "| XY-2 | a | agent | S | d | n | it works |\n"


def test_clean(tmp_path):
    assert run(tmp_path, backlog(ready=ROW2))[0] == 0


def test_missing_file(tmp_path):
    assert run(tmp_path, backlog(ready=ROW2))[0] == 0
    (tmp_path / "p-notes.md").unlink()
    r = subprocess.run([sys.executable, str(SCRIPT), "p", "XY", str(tmp_path)], capture_output=True, text=True)
    assert r.returncode == 2


def test_gap_in_sequence(tmp_path):
    code, out = run(tmp_path, backlog(next_id="XY-4", ready="| XY-3 | a | agent | S | d | n | ok |\n"))
    assert code == 1 and "missing" in out


def test_low_next_id(tmp_path):
    assert run(tmp_path, backlog(next_id="XY-2", ready=ROW2))[0] == 1


def test_next_lines_disagree(tmp_path):
    code, out = run(tmp_path, backlog(ready=ROW2) + "\nNext ID: XY-9\n")
    assert code == 1 and "disagree" in out


def test_blocks_without_blocked_by(tmp_path):
    ready = "| XY-2 | a | agent | S | Blocks XY-3 | n | ok |\n| XY-3 | b | agent | S | d | n | ok |\n"
    code, out = run(tmp_path, backlog(next_id="XY-4", ready=ready))
    assert code == 1 and "Blocked by" in out


def test_blocks_with_blocked_by(tmp_path):
    ready = "| XY-2 | a | agent | S | Blocks XY-3 | n | ok |\n| XY-3 | b | agent | S | Blocked by XY-2 | n | ok |\n"
    assert run(tmp_path, backlog(next_id="XY-4", ready=ready))[0] == 0


def test_active_row_without_check(tmp_path):
    code, out = run(tmp_path, backlog(ready="| XY-2 | a | agent | S | d | n |  |\n"))
    assert code == 1 and "no Done when" in out


def test_renamed_column(tmp_path):
    text = backlog(ready=ROW2).replace("Effort", "Size", 1)
    assert run(tmp_path, text)[0] == 1


def test_importable_without_running(tmp_path, monkeypatch):
    import importlib.util

    spec = importlib.util.spec_from_file_location("check_backlog", SCRIPT)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)  # must not run or exit
    assert mod.main(["x", "p", "XY", str(tmp_path)]) == 2  # no files: fails closed


def test_usage_and_bad_prefix(tmp_path):
    r = subprocess.run([sys.executable, str(SCRIPT)], capture_output=True, text=True)
    assert r.returncode == 2 and "usage" in r.stdout
    r = subprocess.run([sys.executable, str(SCRIPT), "p", "x-1", str(tmp_path)], capture_output=True, text=True)
    assert r.returncode == 2


def test_templates_followed_as_the_guide_says(tmp_path):
    assets = SCRIPT.parent.parent / "assets"
    subs = {"<project>": "demo", "<PREFIX>": "DM", "<prefix>": "dm", "<owner>": "o", "<repo>": "r"}
    for kind in ("backlog", "archive", "notes"):
        text = (assets / f"project-{kind}.md").read_text(encoding="utf-8")
        for k, v in subs.items():
            text = text.replace(k, v)
        if kind == "backlog":
            text = text.replace("Next ID: DM-1", "Next ID: DM-2")
            text = text.replace(
                "| | Nothing in progress | | | | | |",
                "| DM-1 | Start the backlog | agent | M | The three files. | Merge the seeding PR | The check passes |",
            )
        (tmp_path / f"demo-{kind}.md").write_text(text, encoding="utf-8")
    r = subprocess.run([sys.executable, str(SCRIPT), "demo", "DM", str(tmp_path)], capture_output=True, text=True)
    assert r.returncode == 0, r.stdout


def test_comment_spanning_a_table_row(tmp_path):
    hidden = backlog(ready=ROW2 + "<!-- stray\n| XY-9 | b | agent | S | d | n | ok |\n-->\n" + ROW2.replace("XY-2", "XY-3"))
    code, out = run(tmp_path, hidden)
    assert code == 1 and "table row" in out


def test_comment_beside_a_table_is_fine(tmp_path):
    ok = backlog(ready=ROW2 + "\n<!-- sample\n\n| XY-9 | sample | agent | S | d | n | ok |\n\n-->\n")
    assert run(tmp_path, ok)[0] == 0


def test_unmarked_comment_with_a_row_is_a_finding(tmp_path):
    unmarked = backlog(ready=ROW2 + "\n<!-- note\n\n| XY-9 | hidden | agent | S | d | n | ok |\n\n-->\n")
    code, out = run(tmp_path, unmarked)
    assert code == 1 and "sample" in out


def test_comment_finding_does_not_hide_other_problems(tmp_path):
    bad = backlog(next_id="XY-2", ready=ROW2 + "<!-- stray\n| XY-9 | b | agent | S | d | n | ok |\n-->\n")
    code, out = run(tmp_path, bad)
    assert code == 1 and "table row" in out and "Next ID" in out
