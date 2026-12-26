"""Tests for records/check.py, on a small made-up copy of a records folder."""

import hashlib
import json
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

CHECK = Path(__file__).parent / "records" / "check.py"
# Stands in for a locked folder's own run.py: it hashes the same kinds of file.
RUN = """
import hashlib
from pathlib import Path

HERE = Path(__file__).resolve().parent


def settled():
    names = [p for p in HERE.rglob("*") if p.is_file() and p.suffix in (".md", ".py")]
    names += [HERE / "memory.json"]
    code = {p.relative_to(HERE).as_posix(): hashlib.sha256(p.read_bytes()) for p in names}
    return {name: found.hexdigest() for name, found in code.items()}


def unchanged():
    raise SystemExit("run.unchanged was called")
"""
SCORE = "import run\n\nif __name__ == '__main__':\n    assert run.unchanged() is None\n    print('the score')\n"
LOCKED = {
    "run.py": RUN,
    "score.py": SCORE,
    "rules.md": "rules",
    "memory.json": "{}",
    "flaws/one.md": "one",
    "flaws/two.md": "two",
    "pool/picks.md": "picks",
    "test_extra.py": "",
}


@pytest.fixture
def records(tmp_path):
    """A records folder that still has every locked file as it was."""
    shutil.copy(CHECK, tmp_path / "check.py")
    codes = {}
    for name, text in LOCKED.items():
        path = tmp_path / "lock" / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(text.encode())
        codes[name] = hashlib.sha256(text.encode()).hexdigest()
    (tmp_path / "lock" / "fixed.json").write_text(json.dumps(codes), encoding="utf-8")
    cut(tmp_path)
    return tmp_path


def cut(records, *names):
    """Say in cuts.json that these files were cut, and change each one."""
    listed = {f"lock/{name}": 1 for name in names}
    (records / "cuts.json").write_text(json.dumps(listed), encoding="utf-8")
    for name in names:
        (records / "lock" / name).write_text("[cut: a passage]", encoding="utf-8")


def check(records, folder="lock", place=None):
    # -B, so no __pycache__ changes what the folder holds between two runs.
    return subprocess.run(
        [sys.executable, "-B", str(records / "check.py"), folder],
        cwd=place or records,
        capture_output=True,
        text=True,
    )


def test_a_folder_with_every_file_as_it_was_prints_the_score(records):
    done = check(records)
    assert (done.returncode, done.stderr) == (0, "")
    assert done.stdout.splitlines() == ["8 of 8 locked files match their code", "the score"]


def test_it_says_which_files_were_cut_or_left_out(records):
    cut(records, "memory.json", "flaws/one.md", "flaws/two.md")
    (records / "lock" / "pool" / "picks.md").unlink()
    (records / "lock" / "test_extra.py").unlink()
    done = check(records)
    assert (done.returncode, done.stderr) == (0, "")
    assert done.stdout.splitlines() == [
        "3 of 8 locked files match their code",
        "  2 are files we left out: our notes on picking the plans, and test_extra.py",
        "  2 are our notes in the flaws folder, which we cut something out of before publishing",
        "  memory.json differs, because we cut something out of it before publishing",
        "the score",
    ]


def test_a_slash_after_the_folder_name_changes_nothing(records):
    cut(records, "memory.json")
    done = check(records, "lock/")
    assert (done.returncode, done.stderr) == (0, "")
    assert done.stdout == check(records).stdout


@pytest.mark.parametrize("inside", [True, False])
def test_it_reads_the_folder_you_name_and_not_the_one_beside_it(records, inside):
    shutil.copytree(records / "lock", records / "copy" / "lock")
    place, name = (records / "copy", "lock") if inside else (records, "copy/lock")
    assert check(records, name, place).stdout == check(records).stdout != ""
    (records / "copy" / "lock" / "rules.md").write_text("changed", encoding="utf-8")
    done = check(records, name, place)
    said = "rules.md doesn't match its code, and we didn't cut anything there"
    assert (done.returncode, done.stdout, done.stderr.strip()) == (1, "", said)


def refused(records, name):
    done = check(records)
    said = f"{name} doesn't match its code, and we didn't cut anything there"
    assert (done.returncode, done.stdout, done.stderr.strip()) == (1, "", said)


@pytest.mark.parametrize("name", ["rules.md", "pool/picks.md", "test_extra.py"])
def test_a_changed_file_that_was_not_cut_is_refused(records, name):
    cut(records, "memory.json")
    (records / "lock" / name).write_text("changed", encoding="utf-8")
    refused(records, name)


def test_a_missing_file_that_was_not_cut_is_refused(records):
    (records / "lock" / "rules.md").unlink()
    refused(records, "rules.md")


def test_a_file_added_later_is_refused_even_when_the_cuts_list_names_it(records):
    cut(records, "added.md")
    refused(records, "added.md")


def test_a_cut_in_another_folder_does_not_excuse_a_change(records):
    (records / "cuts.json").write_text('{"other/rules.md": 1}', encoding="utf-8")
    (records / "lock" / "rules.md").write_text("changed", encoding="utf-8")
    refused(records, "rules.md")


def test_the_locked_folder_wins_over_another_file_named_run(records):
    (records / "run.py").write_text("raise SystemExit('the wrong run.py')", encoding="utf-8")
    assert check(records).stdout.splitlines()[-1:] == ["the score"]
