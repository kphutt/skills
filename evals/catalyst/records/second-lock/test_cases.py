"""What reaches a session's folder, and what is left out of it."""

import io
import tarfile

import pytest

import cases


@pytest.mark.parametrize(
    "name",
    ["docs/a: b.md", "a/con.txt", "a/ends./b", ".git/config", "a/GIT~1/x", "x/" * 80 + "y", "AGENTS.md"],
)
def test_names_that_never_reach_the_disk(name):
    assert not cases.wanted(name)


@pytest.mark.parametrize(
    "name", ["docs/a.md", ".gitignore", "src/console.py", "a/.github/x.yml", "a b/c (1).ts"]
)
def test_plain_names_stay(name):
    assert cases.wanted(name)


def test_the_files_left_out_for_their_names_are_listed(tmp_path, monkeypatch):
    made = io.BytesIO()
    with tarfile.open(fileobj=made, mode="w") as tar:
        for name in ("src/a.py", "docs/a: b.md", "CLAUDE.md"):
            info = tarfile.TarInfo(name)
            info.size = 2
            tar.addfile(info, io.BytesIO(b"hi"))
    monkeypatch.setattr(cases, "clone", lambda _: None)
    monkeypatch.setattr(cases, "git", lambda *a, folder: b"plan" if a[0] == "show" else made.getvalue())
    skipped = cases.put({"project": "o/n", "commit": "a" * 40, "path": "p.md"}, tmp_path)
    assert skipped == ["docs/a: b.md"]
    kept = [p.relative_to(tmp_path).as_posix() for p in tmp_path.rglob("*") if p.is_file()]
    assert sorted(kept) == ["plan.md", "repo/src/a.py"]
