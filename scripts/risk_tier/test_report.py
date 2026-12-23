"""Tests for report.py. Run: python -m pytest scripts/risk_tier

The diff tests build real git repos in temp folders. Only the `gh` calls are faked.
"""

import hashlib
import io
import json
import os
import re
import stat
import subprocess
import sys
import tempfile
from contextlib import redirect_stderr, redirect_stdout
from datetime import UTC, datetime
from pathlib import Path

import pytest
import report
import tiers

NOW = datetime(2026, 12, 12, 12, 0, tzinfo=UTC)
MERGED = "2026-12-10T00:00:00Z"
NOTES = """# notes

## Prefix registry

| Project | Prefix | Backlog |
|---|---|---|
| skills | SK | [skills-backlog.md](skills-backlog.md) |
| tool | TL | [tools/tool/tool-backlog.md](tools/tool/tool-backlog.md) |
"""
# The stubs stand in for the repo's own backlog check. They read the head's backlog file.
CHECK_ALL = """import pathlib, sys
root = pathlib.Path(sys.argv[2])
text = (root / "skills-backlog.md").read_text()
(root / "tools/tool/tool-backlog.md").read_text()
names = [p.name for p in root.rglob("*") if p.is_file()]
if (root / "link-notes.md").exists() or not all(
    n.endswith(("-backlog.md", "-archive.md", "-notes.md")) for n in names
):
    sys.exit(4)
sys.exit(3 if "CRASH" in text else 0 if "PASS" in text else 1)
"""
CHECK_ONE = """import pathlib, sys
text = (pathlib.Path(sys.argv[3]) / "gdmutant-backlog.md").read_text()
sys.exit(0 if sys.argv[2] == "GM" and "PASS" in text else 1)
"""
STUB = "skills/backlogs/scripts/"


@pytest.fixture(scope="module", autouse=True)
def git_env():
    env = {
        "GIT_AUTHOR_NAME": "t",
        "GIT_AUTHOR_EMAIL": "t@example.com",
        "GIT_COMMITTER_NAME": "t",
        "GIT_COMMITTER_EMAIL": "t@example.com",
        "GIT_CONFIG_GLOBAL": os.devnull,
        "GIT_CONFIG_NOSYSTEM": "1",
    }
    with pytest.MonkeyPatch.context() as mp:
        for key, value in env.items():
            mp.setenv(key, value)
        yield


def raw(path: str) -> bytes:
    return path.encode("utf-8", "surrogateescape")


class Src:
    """A bare repo built with git plumbing: no working tree, symlink or line ending is involved."""

    def __init__(self, path: Path):
        self.path = path
        subprocess.run(["git", "init", "--bare", "--quiet", "-b", "main", str(path)], check=True)
        # Newer git on Windows refuses to import a name that Windows can't hold, such as one with
        # a tab. Nothing is checked out from this repo, so such names are safe in it.
        self.git("config", "core.protectNTFS", "false")

    def git(self, *args, env=None) -> str:
        done = subprocess.run(
            ["git", "-C", str(self.path), *args], capture_output=True, check=True, env=env
        )
        return done.stdout.decode().strip()

    def commit(self, parent, changes: dict, message="m") -> str:
        """A commit on `parent` (None for a root), made by one `git fast-import`. A change is
        bytes, (mode, bytes), ("160000", sha) or None to delete."""
        self.count = getattr(self, "count", 0) + 1
        ref = f"refs/scratch/{self.count}"
        out = [b"commit %s\ncommitter t <t@example.com> 0 +0000\n" % ref.encode()]
        out.append(b"data %d\n%s\n" % (len(message), message.encode()))
        if parent:
            out.append(b"from %s\n" % parent.encode())
        for path, value in changes.items():
            if value is None:
                out.append(b"D %s\n" % raw(path))
                continue
            mode, data = value if isinstance(value, tuple) else ("100644", value)
            if mode == "160000":
                out.append(b"M 160000 %s %s\n" % (data.encode(), raw(path)))
            else:
                head = b"M %s inline %s\ndata %d\n" % (mode.encode(), raw(path), len(data))
                out.append(head + data + b"\n")
        subprocess.run(
            ["git", "-C", str(self.path), "fast-import", "--quiet"],
            input=b"".join(out),
            check=True,
        )
        return self.git("rev-parse", ref)

    def merged_tree(self, main, tip, base=None) -> str:
        args = [f"--merge-base={base}"] if base else []
        return self.git("merge-tree", "--write-tree", *args, main, tip).split("\n")[0]

    def squash(self, main, tip) -> str:
        return self.git("commit-tree", self.merged_tree(main, tip), "-p", main, "-m", "squash")

    def merge(self, main, tip) -> str:
        args = ["-p", main, "-p", tip]
        return self.git("commit-tree", self.merged_tree(main, tip), *args, "-m", "merge")

    def rebase(self, main, base, tip) -> str:
        commits = self.git("rev-list", "--reverse", f"{base}..{tip}").split("\n")
        for commit in commits:
            tree = self.merged_tree(main, commit, base=f"{commit}^")
            main = self.git("commit-tree", tree, "-p", main, "-m", "rebased")
        return main

    def pull(self, number, tip) -> None:
        self.git("update-ref", f"refs/pull/{number}/head", tip)


def pr(number, tip, merge, login="kphutt", labels=(), title="t"):
    return {
        "number": number,
        "title": title,
        "author": {"login": login},
        "labels": [{"name": name} for name in labels],
        "headRefOid": tip,
        "mergeCommit": {"oid": merge},
        "mergedAt": MERGED,
    }


def fake_world(monkeypatch, sources: dict, prs: dict):
    """Fake only `gh`: the list of PRs, and a clone that reads a local repo."""
    calls = []

    def gh_json(args):
        calls.append(args)
        return prs[args[args.index("-R") + 1]]

    def clone(repo, dest):
        report.run_ok(["git", "clone", "--bare", "--quiet", str(sources[repo].path), str(dest)])

    monkeypatch.setattr(report, "gh_json", gh_json)
    monkeypatch.setattr(report, "clone", clone)
    return calls


def run_main(argv):
    out, err = io.StringIO(), io.StringIO()
    with redirect_stdout(out), redirect_stderr(err):
        code = report.main(argv, now=NOW)
    records = [json.loads(line) for line in out.getvalue().splitlines()]
    return code, records, err.getvalue()


def rules(rec):
    return {(r["path"], r["rule"]): r["tier"] for r in rec["reasons"]}


# The world: a repo of each kind, with PRs merged by each strategy


@pytest.fixture(scope="module")
def world(tmp_path_factory):
    base = tmp_path_factory.mktemp("world")
    sk = Src(base / "skills")
    c0 = sk.commit(
        None,
        {
            "skills-notes.md": NOTES.encode(),
            "skills-backlog.md": b"PASS\n",
            "skills-archive.md": b"a\n",
            "tools/tool/tool-backlog.md": b"b\n",
            STUB + "check_all_backlogs.py": CHECK_ALL.encode(),
            STUB + "check_backlog.py": b"",
            "docs/a.md": b"one\ntwo\n",
            "ren.txt": b"".join(b"line %d\n" % n for n in range(10)),
            "del.txt": b"gone\n",
            "tool.sh": b"echo\n",
            "mode.sh": b"echo\n",
            "bin.dat": b"\0\1\2",
            "dash.txt": b"-- x\n++ y\nkeep\n",
            "keep.sh": ("100755", b"echo\n"),
            "oldlink": ("120000", b"docs/a.md"),
            "link-notes.md": ("120000", b"skills-notes.md"),
            "bad\udcff.txt": b"x\n",
            "tab\tname.txt": b"x\n",
            "latin.txt": b"a\xe9\n",
        },
    )
    sk.git("update-ref", "refs/heads/main", c0)
    c1 = sk.commit(c0, {"other.txt": b"o\n"})
    tips, merges = {}, {}

    def branch(name, changes, parent=c0):
        tips[name] = sk.commit(parent, changes)
        sk.pull(len(tips), tips[name])

    branch("pass", {"skills-backlog.md": b"PASS 2\n", "skills-archive.md": b"a2\n"})
    branch("fail", {"skills-backlog.md": b"nope\n"})
    branch("crash", {"skills-backlog.md": b"CRASH PASS\n"})
    branch("mixed", {"skills-backlog.md": b"PASS 3\n", "x.py": b"x\n"})
    branch("unlisted", {"other-backlog.md": b"x\n"})
    branch("sibling", {"tools/tool/tool-archive.md": b"z\n", "tools/tool/tool-notes.md": b"n\n"})
    branch("dependabot", {"docs/d.md": b"d\n"})
    branch("label", {"docs/l.md": b"l\n"})
    branch("nomerge", {"docs/n.md": b"n\n"})
    for name in tips:
        merges[name] = sk.squash(c1, tips[name])
    # A merge commit and a rebase merge, each of two commits that sit on c0
    for name, how in (("by_merge", sk.merge), ("by_rebase", sk.rebase)):
        first = sk.commit(c0, {f"docs/{name}.md": b"1\n2\n"})
        tips[name] = sk.commit(first, {f"docs/{name}.md": b"1\n2\n3\n"})
        sk.pull(len(tips), tips[name])
        merges[name] = how(c1, tips[name]) if name == "by_merge" else how(c1, c0, tips[name])
    sk.git("update-ref", "refs/heads/main", merges["by_rebase"])

    gd = Src(base / "gdmutant")
    g0 = gd.commit(
        None,
        {
            "gdmutant-backlog.md": b"Next ID: GM-5\nPASS\n",
            "gdmutant-archive.md": b"a\n",
            "requirements.txt": b"requests==2.31.0\n",
            "scripts/check_backlog.py": CHECK_ONE.encode(),
        },
    )
    gd.git("update-ref", "refs/heads/main", g0)
    gtip = gd.commit(g0, {"gdmutant-backlog.md": b"Next ID: GM-6\nPASS\n"})
    gd.pull(1, gtip)
    gfail = gd.commit(g0, {"gdmutant-backlog.md": b"Next ID: GM-6\n"})
    gd.pull(2, gfail)
    gmain, gmain2 = gd.squash(g0, gtip), gd.squash(g0, gfail)
    bump = gd.commit(g0, {"requirements.txt": b"requests==2.32.0\n"}, "bump")
    bump2 = gd.commit(g0, {"requirements.txt": b"requests==2.32.0\n"}, "bump again")
    gd.pull(3, bump)
    gd.pull(4, bump2)
    gbump, gbump2 = gd.squash(g0, bump), gd.squash(g0, bump2)

    pm = Src(base / "purnell-maneuver")
    p0 = pm.commit(None, {"purnell-maneuver-backlog.md": b"Next ID: PM-5\n", "README.md": b"r\n"})
    pm.git("update-ref", "refs/heads/main", p0)
    ptip = pm.commit(p0, {"purnell-maneuver-backlog.md": b"Next ID: PM-6\n"})
    pm.pull(1, ptip)
    ptip2 = pm.commit(p0, {"nothere/x-backlog.md": b"x\n"})
    pm.pull(2, ptip2)
    pmain, pmain2 = pm.squash(p0, ptip), pm.squash(p0, ptip2)

    prs = {
        "o/skills": [
            pr(1, tips["pass"], merges["pass"]),
            pr(2, tips["fail"], merges["fail"]),
            pr(3, tips["crash"], merges["crash"]),
            pr(4, tips["mixed"], merges["mixed"]),
            pr(5, tips["unlisted"], merges["unlisted"]),
            pr(6, tips["sibling"], merges["sibling"]),
            pr(7, tips["dependabot"], merges["dependabot"], login="app/dependabot"),
            pr(8, tips["label"], merges["label"], labels=["security"]),
            pr(9, tips["by_merge"], merges["by_merge"]),
            pr(10, tips["by_rebase"], merges["by_rebase"]),
            pr(11, "0" * 40, merges["pass"], title="missing head"),
            {**pr(12, tips["nomerge"], "x"), "mergeCommit": None, "baseRefOid": c0},
        ],
        "o/gdmutant": [
            pr(1, gtip, gmain),
            pr(2, gfail, gmain2),
            pr(3, bump, gbump),
            pr(4, bump2, gbump2, login="someone"),
        ],
        "o/purnell-maneuver": [pr(1, ptip, pmain), pr(2, ptip2, pmain2)],
    }
    return {"sk": sk, "gd": gd, "pm": pm, "c0": c0, "tips": tips, "prs": prs}


@pytest.fixture(scope="module")
def run_all(world):
    sources = {
        "o/skills": world["sk"],
        "o/gdmutant": world["gd"],
        "o/purnell-maneuver": world["pm"],
    }
    made = []
    real = report.tempfile.mkdtemp

    def tracking(*args, **kwargs):
        made.append(real(*args, **kwargs))
        return made[-1]

    with pytest.MonkeyPatch.context() as mp:
        calls = fake_world(mp, sources, world["prs"])
        mp.setattr(report.tempfile, "mkdtemp", tracking)
        code, records, err = run_main(["o/skills", "o/gdmutant", "o/purnell-maneuver"])
    by = {(r["repo"], r["pr"]): r for r in records}
    return {"code": code, "by": by, "err": err, "calls": calls, "made": made, "records": records}


def rec_of(run_all, repo, number):
    return run_all["by"][(f"o/{repo}", number)]


# The diff, read from git


@pytest.fixture(scope="module")
def kinds(world):
    sk = world["sk"]
    tip = sk.commit(
        world["c0"],
        {
            "docs/a.md": b"one\nTWO\nthree\n",
            "docs/new file é.md": b"x\ny\n",
            "ren.txt": None,
            "renamed.txt": b"".join(
                b"line %d\n" % n if n != 5 else b"changed\n" for n in range(10)
            ),
            "del.txt": None,
            "tool.sh": ("100755", b"echo 2\n"),
            "mode.sh": ("100755", b"echo\n"),
            "img.bin": b"\0\1\2",
            "link": ("120000", b"docs/a.md"),
            "sub": ("160000", "1" * 40),
            "nonl.txt": b"abc",
            "empty.txt": b"",
            "bin.dat": b"\0\1\3",
            "dash.txt": b"keep\n",
            "keep.sh": ("100755", b"echo 2\n"),
            "oldlink": b"now a file\n",
            "bad\udcfe.txt": b"x\n",
            "latin.txt": b"b\xe9\n",
            "new\xe9.txt": b"caf\xe9\n",
            "nul7999": b"a" * 7999 + b"\0",
            "nul8000": b"a" * 8000 + b"\0",
        },
    )
    files = report.changed_files(sk.path, world["c0"], tip)
    return {f.path: f for f in files}


def test_modified_file_counts_and_line_text(kinds):
    f = kinds["docs/a.md"]
    assert (f.status, f.added, f.removed) == ("modified", 2, 1)
    assert f.added_lines == ("TWO", "three")
    assert f.removed_lines == ("two",)
    assert (f.old_path, f.became_executable, f.special) == (None, False, False)


def test_a_name_with_a_space_and_a_non_ascii_letter_survives(kinds):
    f = kinds["docs/new file é.md"]
    assert (f.status, f.added_lines, f.removed_lines) == ("added", ("x", "y"), ())
    assert (f.added, f.removed) == (2, 0)


def test_rename_keeps_both_paths(kinds):
    f = kinds["renamed.txt"]
    assert (f.status, f.old_path) == ("renamed", "ren.txt")
    assert (f.added_lines, f.removed_lines) == (("changed",), ("line 5",))
    assert "ren.txt" not in kinds


def test_deleted_file_lists_its_lines_as_removed(kinds):
    f = kinds["del.txt"]
    assert (f.status, f.added_lines, f.removed_lines) == ("deleted", (), ("gone",))
    assert (f.added, f.removed) == (0, 1)


def test_newly_executable_file(kinds):
    assert kinds["tool.sh"].became_executable
    assert kinds["tool.sh"].status == "modified"
    assert not kinds["docs/a.md"].became_executable


def test_mode_only_change(kinds):
    f = kinds["mode.sh"]
    assert (f.status, f.became_executable, f.added, f.removed) == ("mode", True, 0, 0)
    assert (f.added_lines, f.removed_lines) == ((), ())


def test_binary_files_have_no_line_text(kinds):
    added = kinds["img.bin"]
    assert (added.added_lines, added.removed_lines, added.added) == (None, (), 0)
    changed = kinds["bin.dat"]
    assert (changed.added_lines, changed.removed_lines) == (None, None)


def test_symlink_and_submodule_are_special(kinds):
    assert kinds["link"].special
    assert kinds["sub"].special
    assert (kinds["link"].added_lines, kinds["link"].added) == ((), 0)
    assert not kinds["docs/a.md"].special


def test_a_symlink_on_a_doc_path_never_lands_at_t0():
    f = tiers.ChangedFile("docs/l.md", "added", special=True)
    result = tiers.classify(
        [f], "maintainer", set(), set(), None, report.MAP_PATH.read_text(), "skills"
    )
    assert result.tier == 2


def test_last_line_without_newline_and_an_empty_file(kinds):
    assert kinds["nonl.txt"].added_lines == ("abc",)
    assert kinds["empty.txt"].added_lines == ()
    assert kinds["empty.txt"].added == 0


def test_a_symlink_that_became_a_file_is_still_special(kinds):
    f = kinds["oldlink"]
    assert (f.special, f.added, f.removed, f.added_lines) == (True, 0, 0, ())


def test_a_nul_in_the_first_8000_bytes_makes_a_file_binary(kinds):
    assert kinds["nul7999"].added_lines is None
    assert kinds["nul8000"].added_lines == ("a" * 8000 + "\0",)


def test_text_that_looks_like_diff_headers_is_kept(kinds):
    f = kinds["dash.txt"]
    assert f.removed_lines == ("-- x", "++ y")
    assert f.added_lines == ()


def test_every_status_the_rules_know_is_produced(kinds):
    assert {f.status for f in kinds.values()} == {"added", "modified", "renamed", "deleted", "mode"}


# The records


def test_run_prints_one_record_per_pr_and_exits_1_for_the_failed_one(run_all):
    assert run_all["code"] == 1
    assert len(run_all["records"]) == 18
    assert "error: o/skills#11: report error:" in run_all["err"]
    lines = [x for x in run_all["err"].splitlines() if x.startswith("error: ")]
    assert len(lines) == 1


def test_record_fields(run_all):
    rec = rec_of(run_all, "skills", 1)
    assert set(rec) == {
        "repo",
        "pr",
        "title",
        "merged_at",
        "tier",
        "reasons",
        "unmatched",
        "map_version",
        "base_sha",
        "head_sha",
        "changed_lines",
    }
    assert (rec["title"], rec["merged_at"], rec["unmatched"]) == ("t", MERGED, 0)
    assert re.fullmatch(r"1\+[0-9a-f]{8}", rec["map_version"])
    assert rec["changed_lines"] == 4


def test_map_version_is_the_version_and_a_hash_of_the_content(run_all):
    text = report.MAP_PATH.read_text("utf-8").replace("\r\n", "\n")
    digest = hashlib.sha256(text.encode()).hexdigest()[:8]
    expected = f"{tiers.load_map(text).version}+{digest}"
    assert {r["map_version"] for r in run_all["records"]} == {expected}


def test_every_strategy_reads_the_diff_from_the_fork_point(run_all, world):
    for number in (9, 10):
        rec = rec_of(run_all, "skills", number)
        assert rec["base_sha"] == world["c0"]
        assert rec["tier"] == "T0"
        assert rec["changed_lines"] == 3
    assert rec_of(run_all, "skills", 1)["base_sha"] == world["c0"]
    assert rec_of(run_all, "skills", 9)["head_sha"] == world["tips"]["by_merge"]


def test_backlog_only_pr_passes_to_t0(run_all):
    rec = rec_of(run_all, "skills", 1)
    assert rec["tier"] == "T0"
    assert rules(rec) == {
        ("skills-backlog.md", "prefix registry"): 0,
        ("skills-archive.md", "prefix registry"): 0,
    }


def test_failing_backlog_check_gives_t1(run_all):
    rec = rec_of(run_all, "skills", 2)
    assert (rec["tier"], rules(rec)) == ("T1", {("skills-backlog.md", "prefix registry"): 1})


def test_a_check_with_no_verdict_gives_t1(run_all):
    assert rec_of(run_all, "skills", 3)["tier"] == "T1"


def test_check_runs_only_when_every_file_is_registered(run_all):
    rec = rec_of(run_all, "skills", 4)
    assert rules(rec)[("skills-backlog.md", "prefix registry")] == 1


def test_a_backlog_the_registry_does_not_list_is_t2(run_all):
    rec = rec_of(run_all, "skills", 5)
    assert rec["tier"] == "T2"
    assert rules(rec) == {("other-backlog.md", "**/*-backlog.md"): 2}


def test_siblings_of_a_registered_backlog_are_registered(run_all):
    rec = rec_of(run_all, "skills", 6)
    assert rec["tier"] == "T0"
    assert set(rules(rec)) == {
        ("tools/tool/tool-archive.md", "prefix registry"),
        ("tools/tool/tool-notes.md", "prefix registry"),
    }


def test_dependabot_login_and_labels(run_all):
    assert rec_of(run_all, "skills", 7)["tier"] == "T0"
    labelled = rec_of(run_all, "skills", 8)
    assert labelled["tier"] == "T2"
    assert rules(labelled)[("", "label security")] == 2


def test_no_registry_but_a_root_backlog_registers_it_and_runs_the_check(run_all):
    ok = rec_of(run_all, "gdmutant", 1)
    assert (ok["tier"], rules(ok)) == ("T0", {("gdmutant-backlog.md", "prefix registry"): 0})
    failing = rec_of(run_all, "gdmutant", 2)
    assert rules(failing) == {("gdmutant-backlog.md", "prefix registry"): 1}


def test_a_repo_with_no_check_of_its_own_gives_t1(run_all):
    rec = rec_of(run_all, "purnell-maneuver", 1)
    assert (rec["tier"], rules(rec)) == (
        "T1",
        {("purnell-maneuver-backlog.md", "prefix registry"): 1},
    )


def test_a_backlog_in_a_repo_with_none_registered_is_t2(run_all):
    rec = rec_of(run_all, "purnell-maneuver", 2)
    assert rules(rec) == {("nothere/x-backlog.md", "**/*-backlog.md"): 2}


def test_a_pr_that_cannot_be_read_gets_a_t2_record_and_the_run_goes_on(run_all):
    rec = rec_of(run_all, "skills", 11)
    assert rec["tier"] == "T2"
    assert rec["base_sha"] is None
    assert rec["changed_lines"] is None
    assert len(rec["reasons"]) == 1
    assert rec["reasons"][0]["path"] == ""
    assert re.fullmatch(
        r"report error: RunError: git -C \S+ failed \(\d+\): fatal: .*", rec["reasons"][0]["rule"]
    )
    assert rec["unmatched"] == 0
    assert rec["reasons"][0]["tier"] == 2
    assert rec["head_sha"] == "0" * 40
    assert rec["title"] == "missing head"
    assert rec_of(run_all, "gdmutant", 2)["tier"] == "T1"


def test_a_pr_whose_merge_commit_is_gone_is_read_from_its_recorded_base(run_all, world):
    rec = rec_of(run_all, "skills", 12)
    assert (rec["tier"], rec["base_sha"], rec["changed_lines"]) == ("T0", world["c0"], 1)


def test_a_fast_forwarded_pr_is_an_error_not_a_tier_for_its_last_commit(monkeypatch, world):
    tip = world["tips"]["by_merge"]
    fake_world(monkeypatch, {"o/skills": world["sk"]}, {"o/skills": [pr(1, tip, tip)]})
    code, records, _err = run_main(["o/skills"])
    assert (code, records[0]["tier"], records[0]["base_sha"]) == (1, "T2", None)
    assert records[0]["reasons"][0]["rule"] == (
        "report error: ValueError: the merge commit is the PR head, "
        "so git can't show where the PR began"
    )


def test_summary_counts_by_tier_per_repo(run_all):
    err = run_all["err"]
    assert "o/skills: T0=6 T1=3 T2=3" in err
    assert "o/gdmutant: T0=2 T1=2" in err
    assert "o/purnell-maneuver: T1=1 T2=1" in err


def test_gh_is_only_asked_to_list(run_all):
    for args in run_all["calls"]:
        assert args[:2] == ["pr", "list"]
        assert args[args.index("--state") + 1] == "merged"
        assert args[args.index("--search") + 1] == "merged:>=2026-11-12"
        assert args[args.index("--json") + 1] == report.FIELDS
        assert args[args.index("--limit") + 1] == str(report.LIMIT)
    assert len(run_all["calls"]) == 3


def test_temp_folders_are_gone_even_with_read_only_pack_files(run_all):
    assert run_all["made"]
    assert not any(Path(p).exists() for p in run_all["made"])


# Failures and limits


def test_a_list_that_reaches_the_limit_fails_loudly(monkeypatch):
    monkeypatch.setattr(report, "LIMIT", 2)
    fake_world(monkeypatch, {}, {"o/skills": [pr(1, "a", "b"), pr(2, "a", "b")]})
    code, records, err = run_main(["o/skills"])
    assert (code, records) == (2, [])
    assert "o/skills: the list reached its limit of 2, so it may be cut short" in err


def test_a_list_under_the_limit_is_fine(monkeypatch):
    monkeypatch.setattr(report, "LIMIT", 2)
    fake_world(monkeypatch, {}, {"o/skills": [pr(1, "a", "b")]})
    assert report.list_prs("o/skills", 30, NOW)[0]["number"] == 1


def test_prs_merged_before_the_window_are_dropped(monkeypatch):
    old = {**pr(1, "a", "b"), "mergedAt": "2026-11-12T11:59:59Z"}
    edge = {**pr(2, "a", "b"), "mergedAt": "2026-11-12T12:00:00Z"}
    fake_world(monkeypatch, {}, {"o/skills": [old, edge]})
    assert [p["number"] for p in report.list_prs("o/skills", 30, NOW)] == [2]


def test_no_prs_means_no_clone_and_exit_0(monkeypatch):
    fake_world(monkeypatch, {}, {"o/skills": []})

    def boom(*_):
        raise AssertionError("cloned")

    monkeypatch.setattr(report, "clone", boom)
    code, records, err = run_main(["o/skills"])
    assert (code, records) == (0, [])
    assert "o/skills: no PRs" in err


def test_a_repo_that_cannot_be_cloned_stops_the_run_and_cleans_up(monkeypatch):
    made = []
    real = report.tempfile.mkdtemp

    def tracking(*args, **kwargs):
        made.append(real(*args, **kwargs))
        return made[-1]

    fake_world(monkeypatch, {}, {"o/skills": [pr(1, "a", "b")]})
    monkeypatch.setattr(report.tempfile, "mkdtemp", tracking)

    def broken(repo, dest):
        raise report.RunError("no such repo")

    monkeypatch.setattr(report, "clone", broken)
    code, records, err = run_main(["o/skills"])
    assert (code, records) == (2, [])
    assert err.splitlines()[0] == "stopped: no such repo"
    assert made
    assert not any(Path(p).exists() for p in made)


def test_a_classifier_error_is_listed_and_exits_1(monkeypatch, world):
    sk = world["sk"]
    tip = world["tips"]["pass"]
    merge = sk.commit(tip, {})  # its first parent is the head, so nothing changed
    fake_world(monkeypatch, {"o/skills": sk}, {"o/skills": [pr(1, tip, merge)]})
    code, records, err = run_main(["o/skills"])
    assert code == 1
    assert records[0]["tier"] == "T2"
    assert "o/skills#1: classifier error" in err


def test_a_repo_missing_from_the_map_is_an_error_for_each_pr(monkeypatch, world, tmp_path):
    sk = world["sk"]
    fake_world(
        monkeypatch,
        {"o/unknown": sk},
        {"o/unknown": [pr(1, world["tips"]["pass"], sk.git("rev-parse", "refs/heads/main"))]},
    )
    code, records, err = run_main(["o/unknown"])
    assert code == 1
    assert "no section for the repo" in records[0]["reasons"][0]["rule"]


def test_a_misshapen_registry_is_an_error_for_the_pr(tmp_path):
    src = Src(tmp_path / "bad")
    c = src.commit(None, {"skills-notes.md": b"## Prefix registry\n\nno table\n"})
    with pytest.raises(
        ValueError,
        match=r"^the prefix registry is misshapen: \['skills-notes.md has 0 tables, expected 1'\]$",
    ):
        report.registered_files(src.path, "skills", c)


def test_notes_without_a_registry_section_fall_back_to_the_root_backlog(tmp_path):
    src = Src(tmp_path / "plain")
    c = src.commit(None, {"skills-notes.md": b"# notes\n", "skills-backlog.md": b"x\n"})
    assert report.registered_files(src.path, "skills", c) == (
        False,
        {"skills-backlog.md", "skills-archive.md", "skills-notes.md"},
    )


def test_no_notes_and_no_backlog_register_nothing(tmp_path):
    src = Src(tmp_path / "none")
    c = src.commit(None, {"README.md": b"x\n"})
    assert report.registered_files(src.path, "skills", c) == (False, set())


def verdict(src, tmp_path, name, base, head):
    files = report.changed_files(src.path, base, head)
    registry, registered = report.registered_files(src.path, name, base)
    work = Path(tempfile.mkdtemp(dir=tmp_path))
    return report.backlog_check(src.path, work, name, base, head, registry, files, registered)


def test_the_check_gives_true_false_or_none(world, tmp_path):
    tips = world["tips"]
    results = {}
    for name in ("pass", "fail", "crash", "mixed", "unlisted"):
        results[name] = verdict(world["sk"], tmp_path, "skills", world["c0"], tips[name])
    assert results == {"pass": True, "fail": False, "crash": None, "mixed": None, "unlisted": None}


def test_a_repo_without_the_check_script_gives_none(tmp_path):
    src = Src(tmp_path / "nocheck")
    c0 = src.commit(None, {"gdmutant-backlog.md": b"Next ID: GM-1\n"})
    c1 = src.commit(c0, {"gdmutant-backlog.md": b"Next ID: GM-2\n"})
    assert verdict(src, tmp_path, "gdmutant", c0, c1) is None


def test_a_deleted_backlog_gives_no_verdict(tmp_path):
    src = Src(tmp_path / "gone")
    c0 = src.commit(
        None, {"scripts/check_backlog.py": CHECK_ONE.encode(), "gdmutant-backlog.md": b"x\n"}
    )
    c1 = src.commit(c0, {"gdmutant-backlog.md": None})
    assert verdict(src, tmp_path, "gdmutant", c0, c1) is None


def test_a_head_backlog_with_no_next_id_line_gives_no_verdict(tmp_path):
    src = Src(tmp_path / "pre")
    files = {"scripts/check_backlog.py": CHECK_ONE.encode(), "gdmutant-backlog.md": b"PASS\n"}
    c = src.commit(None, files)
    assert verdict(src, tmp_path, "gdmutant", c, c) is None


def test_the_non_registry_check_gets_the_prefix_and_the_tree(tmp_path):
    src = Src(tmp_path / "ok")
    files = {"scripts/check_backlog.py": CHECK_ONE.encode(), "gdmutant-backlog.md": b"PASS\n"}
    c0 = src.commit(None, files)
    c1 = src.commit(c0, {"gdmutant-backlog.md": b"PASS\nNext ID: GM-2\n"})
    assert verdict(src, tmp_path, "gdmutant", c0, c1) is True
    c2 = src.commit(c0, {"gdmutant-backlog.md": b"Next ID: XX-2\n"})
    assert verdict(src, tmp_path, "gdmutant", c0, c2) is False


# Small helpers


@pytest.mark.parametrize(
    ("login", "kind"),
    [
        ("kphutt", "maintainer"),
        ("dependabot", "dependabot"),
        ("app/dependabot", "dependabot"),
        ("someone", "other"),
        ("", "other"),
        ("app/kphutt", "maintainer"),
    ],
)
def test_author_kind(login, kind):
    assert report.author_kind(login) == kind


def test_a_deleted_author_counts_as_other(world, tmp_path):
    sk = world["sk"]
    merge = sk.git("rev-parse", "refs/heads/main")
    tip = world["tips"]["by_merge"]
    ghost = {**pr(1, tip, merge), "author": None}
    work = tmp_path / "w"
    work.mkdir()
    result, base, changed = report.tier_pr(
        sk.path, work, "o/skills", ghost, report.MAP_PATH.read_text()
    )
    assert (result.tier, base, changed) == (0, world["c0"], 3)


def test_rmtree_removes_read_only_files(tmp_path):
    folder = tmp_path / "x" / "pack"
    folder.mkdir(parents=True)
    locked = folder / "a.pack"
    locked.write_bytes(b"x")
    locked.chmod(stat.S_IREAD)
    report.rmtree(tmp_path / "x")
    assert not (tmp_path / "x").exists()


def test_classifier_error_is_none_for_an_ordinary_record(run_all):
    assert report.classifier_error(rec_of(run_all, "skills", 1)) is None


def test_run_hands_git_and_gh_an_environment_that_never_prompts(tmp_path):
    code = "import os; print(os.environ['GIT_TERMINAL_PROMPT'])"
    assert report.run_ok([sys.executable, "-c", code]).strip() == b"0"


def test_run_ok_survives_error_text_that_is_not_utf8():
    code = "import sys; sys.stderr.buffer.write(b'bad \\xff text'); sys.exit(3)"
    with pytest.raises(report.RunError, match=r"failed \(3\): bad .* text"):
        report.run_ok([sys.executable, "-c", code])


def test_gh_is_called_with_the_given_arguments(monkeypatch):
    seen = []
    monkeypatch.setattr(report, "run_ok", lambda cmd, cwd=None: seen.append(cmd) or b'[{"a": 1}]')
    assert report.gh_json(["pr", "list"]) == [{"a": 1}]
    assert seen == [["gh", "pr", "list"]]


def test_a_list_that_is_not_json_stops_the_run(monkeypatch):
    monkeypatch.setattr(report, "run_ok", lambda cmd, cwd=None: b"not json")
    code, records, err = run_main(["o/skills"])
    assert (code, records) == (2, [])
    assert err.startswith("stopped: ")


def test_a_repo_is_cloned_bare_and_its_pull_heads_fetched(monkeypatch, tmp_path):
    seen = []
    monkeypatch.setattr(report, "run_ok", lambda cmd, cwd=None: seen.append(cmd) or b"")
    report.open_repo("o/skills", tmp_path / "dest")
    dest = str(tmp_path / "dest")
    assert seen == [
        ["gh", "repo", "clone", "o/skills", dest, "--", "--bare"],
        [
            *("git", "-C", dest, "fetch", "--quiet", "origin"),
            "+refs/pull/*/head:refs/pull/*/head",
        ],
    ]


def test_the_fields_asked_of_gh():
    assert report.FIELDS == "number,title,author,labels,headRefOid,baseRefOid,mergeCommit,mergedAt"


def test_the_real_limit_is_500(monkeypatch):
    assert report.LIMIT == 500
    many = [pr(n, "a", "b") for n in range(500)]
    fake_world(monkeypatch, {}, {"o/skills": many[:499]})
    assert len(report.list_prs("o/skills", 30, NOW)) == 499
    fake_world(monkeypatch, {}, {"o/skills": many})
    with pytest.raises(report.RunError, match="limit of 500"):
        report.list_prs("o/skills", 30, NOW)


def test_the_map_is_read_with_lf_endings(monkeypatch, tmp_path):
    text, version = report.read_map()
    crlf = tmp_path / "map.toml"
    crlf.write_bytes(text.replace("\n", "\r\n").encode())
    monkeypatch.setattr(report, "MAP_PATH", crlf)
    assert report.read_map() == (text, version)


def test_main_defaults_to_the_command_line_and_the_clock(monkeypatch):
    seen = fake_world(monkeypatch, {}, {"o/skills": []})
    monkeypatch.setattr(sys, "argv", ["report.py", "o/skills", "--days", "3"])
    assert report.main() == 0
    since = datetime.strptime(seen[0][seen[0].index("--search") + 1][-10:], "%Y-%m-%d")
    assert 2 <= (datetime.now(UTC).replace(tzinfo=None) - since).days <= 4


def test_help_names_the_command(capsys):
    with pytest.raises(SystemExit) as stop:
        report.main(["--help"])
    out = capsys.readouterr().out
    assert stop.value.code == 0
    assert "] OWNER/REPO [OWNER/REPO ...]" in out
    assert "\n\nPrint a risk-tier record per merged PR.\n" in out


def test_the_script_runs_as_a_command_and_exits_with_the_code_of_main(tmp_path):
    script = Path(report.__file__)
    done = subprocess.run(
        [sys.executable, str(script), "--help"], capture_output=True, text=True, check=False
    )
    assert (done.returncode, "OWNER/REPO" in done.stdout) == (0, True)
    # No `gh` on the path: the run stops, and the exit code is main's 2.
    env = {**os.environ, "PATH": str(tmp_path)}
    done = subprocess.run(
        [sys.executable, str(script), "o/skills"],
        capture_output=True,
        text=True,
        env=env,
        check=False,
    )
    assert done.returncode == 2
    assert done.stderr.startswith("stopped: ")


def test_temp_folders_are_named_for_the_tool_and_hold_the_clone_in_repo(monkeypatch, world):
    sk = world["sk"]
    dests = []

    def clone(repo, dest):
        dests.append(dest)
        report.run_ok(["git", "clone", "--bare", "--quiet", str(sk.path), str(dest)])

    fake_world(monkeypatch, {"o/skills": sk}, {"o/skills": [pr(1, world["tips"]["pass"], "x")]})
    monkeypatch.setattr(report, "clone", clone)
    run_main(["o/skills"])
    assert dests[0].name == "repo"
    assert dests[0].parent.name.startswith("risk-tier-")


def test_run_ok_raises_with_the_error_text():
    with pytest.raises(report.RunError, match=r"git -C \S+ failed \(\d+\): fatal"):
        report.git(Path("."), "rev-parse", "--verify", "no-such-ref-here")
