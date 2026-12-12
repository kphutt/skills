"""Tests for tiers.py. Run: python -m pytest scripts/risk_tier"""

import re
from pathlib import Path

import pytest
import tiers
from tiers import ChangedFile, MapError, Reason, classify, load_map

MAP_PATH = Path(__file__).resolve().parent / "tier_map.toml"
MAP_TEXT = MAP_PATH.read_text(encoding="utf-8")


def f(path, status="modified", **kw):
    return ChangedFile(path, status, **kw)


def run(
    files,
    author="maintainer",
    labels=(),
    registered=(),
    passed=True,
    map_text=MAP_TEXT,
    repo="skills",
):
    return classify(files, author, set(labels), set(registered), passed, map_text, repo)


def rules_of(result):
    return {(r.path, r.rule.split(":")[0]): r.tier for r in result.reasons}


# One PR of each tier


def test_t0_doc_only():
    r = run([f("docs/guide.md", added=3)])
    assert r.tier == 0
    assert r.reasons == (Reason("docs/guide.md", "**/*.md", 0),)
    assert r.unmatched == 0


def test_t1_unmatched_file_is_counted():
    r = run([f("src/app.py", added=3)])
    assert r.tier == 1
    assert r.unmatched == 1
    assert r.reasons == (Reason("src/app.py", "no rule matched", 1),)


def test_t2_check_config():
    r = run([f(".pre-commit-config.yaml")])
    assert (r.tier, r.unmatched) == (2, 0)


def test_t3_release_workflow():
    r = run([f(".github/workflows/release.yml")])
    assert r.tier == 3


# Highest wins


def test_highest_rule_wins_for_one_file():
    # matches `**/*.md` at T0 and `**/AGENTS.md` at T2
    assert run([f("AGENTS.md")]).tier == 2
    assert run([f("skills/x/SKILL.md")]).tier == 2


def test_highest_file_wins_for_the_pr():
    assert run([f("docs/a.md"), f("src/b.py"), f("scripts/c.py")]).tier == 2


def test_rename_is_judged_at_both_paths():
    r = run([f("docs/new.md", "renamed", old_path="scripts/old.py")])
    assert r.tier == 2
    assert [x.path for x in r.reasons] == ["docs/new.md", "scripts/old.py"]
    r = run([f("scripts/new.py", "renamed", old_path="docs/old.md")])
    assert r.tier == 2


def test_rename_unmatched_counts_each_path():
    r = run([f("a/b.py", "renamed", old_path="c/d.py")])
    assert r.unmatched == 2


def test_rename_without_old_path_is_an_error():
    r = run([f("docs/a.md", "renamed")])
    assert r.tier == 2
    assert r.reasons[0].rule == (
        "classifier error: InputError: docs/a.md is renamed but has no old path"
    )


def test_matching_is_case_sensitive():
    assert run([f("agents.md")]).tier == 0
    assert run([f("AGENTS.md")]).tier == 2


def test_pattern_matches_top_level_and_nested():
    assert run([f("CODEOWNERS")]).tier == 2
    assert run([f("a/b/CODEOWNERS")]).tier == 2


def test_repo_section_applies_only_to_its_repo():
    skills = run([f("skills/x/notes.md")], repo="skills")
    assert skills.tier == 2
    assert run([f("skills/x/notes.md")], repo="purnell-maneuver").tier == 0
    assert run([f("gdmutant/a.py")], repo="gdmutant").tier == 2
    assert run([f("gdmutant/a.py")], repo="skills").tier == 1


@pytest.mark.parametrize("repo", ["unknown-repo", "kphutt/skills", "Skills", ""])
def test_a_repo_the_map_does_not_know_is_an_error(repo):
    r = run([f("README.md")], repo=repo)
    assert r.tier == 2
    assert [x.rule for x in r.reasons] == [
        f"classifier error: InputError: the map has no section for the repo {repo!r}"
    ]


def test_repo_sections():
    assert run([f("scripts/harden_github.py")], repo="gdmutant").tier == 3
    assert run([f("crates/token/src/lib.rs")], repo="purnell-maneuver").tier == 2
    assert run([f("docs/data/a.csv")], repo="gdmutant").tier == 1


@pytest.mark.parametrize(
    "repo, path, tier",
    [
        ("gdmutant", "README.md", 1),
        ("gdmutant", "docs/decisions/a.md", 1),
        ("gdmutant", "docs/release-exclusions.md", 2),
        ("purnell-maneuver", "README.md", 0),
        ("purnell-maneuver", "docs/overview.md", 0),
        ("purnell-maneuver", "docs/design/run-record-format.md", 1),
        ("purnell-maneuver", "docs/evidence/what-it-does-tests.md", 1),
        ("purnell-maneuver", "docs/research/results.md", 1),
        ("purnell-maneuver", "docs/research/routes-tried.md", 1),
        ("purnell-maneuver", "docs/signed-tokens-demo.md", 1),
        ("purnell-maneuver", "docs/what-it-does.md", 1),
        ("purnell-maneuver", "lab/test_api/order_status/api.md", 1),
        ("purnell-maneuver", "lab/demo/purnell_demo.py", 1),
        ("purnell-maneuver", "lab/guard/guard.py", 2),
        ("purnell-maneuver", "lab/relay/srt-settings.json", 2),
        ("purnell-maneuver", "lab/srt/sandbox.mjs", 2),
    ],
)
def test_files_a_script_or_an_agent_reads_are_not_doc_only(repo, path, tier):
    assert run([f(path)], repo=repo).tier == tier


# T0 kinds and their exclusions


def test_t0_doc_kinds():
    assert run([f("README.md")]).tier == 0
    assert run([f("docs/img/a.png", "added", added_lines=None)]).tier == 0


@pytest.mark.parametrize("path", ["AGENTS.md", "CLAUDE.md", "docs/SKILL.md", "docs/CODEOWNERS"])
def test_doc_exclusions(path):
    assert run([f(path)]).tier == 2


def test_prompts_are_not_doc_only():
    assert run([f("skills/ship-text/prompts/review.md")]).tier == 2


def test_t0_backlog_only_when_check_passed():
    files = [f("skills-backlog.md"), f("skills/ship-text/ship-text-notes.md")]
    reg = {"skills-backlog.md", "skills/ship-text/ship-text-notes.md"}
    r = run(files, registered=reg, passed=True)
    assert r.tier == 0
    assert {x.rule for x in r.reasons} == {"prefix registry"}


@pytest.mark.parametrize("passed", [False, None])
def test_backlog_check_not_passed_is_not_t0(passed):
    r = run([f("skills-backlog.md")], registered={"skills-backlog.md"}, passed=passed)
    assert r.tier == 1


def test_unregistered_backlog_file_is_t2():
    assert run([f("skills-backlog.md")]).tier == 2
    assert run([f("skills/backlogs/assets/x-backlog.md")], passed=True).tier == 2


def test_backlog_file_with_other_file_takes_the_higher_tier():
    r = run([f("skills-backlog.md"), f("src/a.py")], registered={"skills-backlog.md"})
    assert r.tier == 1


# Dependency bump


BUMP = {
    "added_lines": ('"left-pad": "^1.3.0",', '"integrity": "sha512-abc"'),
    "removed_lines": ('"left-pad": "^1.2.0",', '"integrity": "sha512-xyz"'),
}


def test_dependency_bump_is_t0():
    r = run([f("package.json", added=1, removed=1, **BUMP)])
    assert (r.tier, r.unmatched) == (0, 0)
    assert r.reasons == (Reason("package.json", "dependency bump", 0),)


def test_dependency_bump_by_dependabot_and_not_by_others():
    files = [f("package-lock.json", **BUMP)]
    assert run(files, author="dependabot").tier == 0
    assert run(files, author="other").tier == 1


def test_bump_across_a_major_is_not_t0():
    files = [f("package.json", added_lines=('"a": "^2.0.0"',), removed_lines=('"a": "^1.9.0"',))]
    assert run(files).tier == 1


def test_bump_needs_the_same_names():
    files = [f("Cargo.lock", added_lines=('b = "1.0"',), removed_lines=('a = "1.0"',))]
    assert run(files).tier == 1


def test_bump_needs_a_changed_line():
    assert run([f("package.json")]).tier == 1


def test_bump_with_a_nonversion_line_is_not_t0():
    files = [f("uv.lock", added_lines=('"a": "^1.1.0"', "}"), removed_lines=('"a": "^1.0.0"',))]
    assert run(files).tier == 1


def test_bump_ignores_blank_lines_and_order():
    files = [
        f(
            "package.json",
            added_lines=("", '"a": "1.1.0"', '"b": "2.1.0"'),
            removed_lines=('"b": "2.0.0"', '"a": "1.0.0"'),
        )
    ]
    assert run(files).tier == 0


def test_bump_in_requirements_and_toml():
    files = [f("requirements.in", added_lines=("poodle==1.5.0",), removed_lines=("poodle==1.4.0",))]
    assert run(files).tier == 0
    files = [
        f("Cargo.lock", added_lines=('version = "0.9.1"',), removed_lines=('version = "0.9.0"',))
    ]
    assert run(files).tier == 0


def test_added_or_deleted_dependency_file_is_not_a_bump():
    assert run([f("uv.lock", "added", added_lines=('"a": "1.0.0"',))]).tier == 1
    assert run([f("package.json", "deleted", removed_lines=('"a": "1.0.0"',))]).tier == 1


def test_new_direct_dependency_is_t2():
    files = [f("package.json", added_lines=('"evil": "1.0.0"',), removed_lines=())]
    r = run(files)
    assert r.tier == 2
    assert rules_of(r)[("package.json", "manifest change beyond versions")] == 2


def test_new_dependency_in_lockfile_is_not_direct():
    files = [f("package-lock.json", added_lines=('"evil": "1.0.0"',), removed_lines=())]
    assert run(files).tier == 1


def test_install_script_is_t2():
    for line in ('"postinstall": "node x.js"', '"install": "make"', "'preinstall': 'x'"):
        r = run([f("package.json", added_lines=(line,), removed_lines=())])
        assert rules_of(r).get(("package.json", "install script")) == 2, line
    r = run([f("package.json", added_lines=('"installer": "x"',), removed_lines=())])
    assert ("package.json", "install script") not in rules_of(r)


def test_removed_install_script_is_not_flagged():
    r = run([f("package.json", added_lines=(), removed_lines=('"postinstall": "x"',))])
    assert ("package.json", "install script") not in rules_of(r)


# Other diff signals


def test_made_executable_is_t2():
    r = run([f("docs/run.md", became_executable=True)])
    assert r.tier == 2
    assert rules_of(r)[("docs/run.md", "executable")] == 2


def test_not_executable_adds_no_signal():
    assert ("docs/run.md", "executable") not in rules_of(run([f("docs/run.md")]))


def test_symlink_or_submodule_is_t2_even_on_a_doc_path():
    r = run([f("docs/link.md", "added", special=True)])
    assert r.tier == 2
    assert rules_of(r)[("docs/link.md", "symlink or submodule")] == 2


def test_not_special_adds_no_signal():
    assert ("docs/a.md", "symlink or submodule") not in rules_of(run([f("docs/a.md")]))


def test_deleted_test_or_check_file_is_t2():
    for path in (
        "src/test_a.py",
        "src/a_test.py",
        "web/a.test.ts",
        "tests/x.txt",
        "src/check_x.py",
    ):
        r = run([f(path, "deleted", removed_lines=("x",))], repo="gdmutant")
        assert rules_of(r)[(path, "deleted test")] == 2, path


def test_deleting_an_ordinary_file_is_not_a_deleted_test():
    r = run([f("src/a.py", "deleted", removed_lines=("x",))])
    assert r.tier == 1


def test_net_removed_asserts_is_t2():
    files = [f("src/test_a.py", added_lines=("assert a",), removed_lines=("assert a", "assert b"))]
    r = run(files)
    assert rules_of(r)[("src/test_a.py", "removed asserts")] == 2
    assert Reason("src/test_a.py", "removed asserts: 1", 2) in r.reasons


def test_expect_counts_as_an_assert():
    files = [f("a.test.ts", added_lines=(), removed_lines=("expect(x).toBe(1)",))]
    assert rules_of(run(files))[("a.test.ts", "removed asserts")] == 2


def test_balanced_or_added_asserts_are_fine():
    same = f("src/test_a.py", added_lines=("assert b",), removed_lines=("assert a",))
    more = f("src/test_a.py", added_lines=("assert a", "assert b"), removed_lines=("assert a",))
    for file in (same, more):
        r = run([file])
        assert r.tier == 1
        assert r.reasons == (Reason("src/test_a.py", "no rule matched", 1),)


def test_assert_must_start_a_word():
    files = [f("src/test_a.py", added_lines=(), removed_lines=("reassert x",))]
    assert ("src/test_a.py", "removed asserts") not in rules_of(run(files))


def test_assert_signal_ignores_non_test_files():
    files = [f("src/a.py", added_lines=(), removed_lines=("assert x",))]
    assert run(files).tier == 1


def test_secret_reference_in_a_workflow_is_t3():
    files = [f(".github/workflows/ci.yml", added_lines=("token: ${{ secrets.X }}",))]
    r = run(files)
    assert r.tier == 3
    assert rules_of(r)[(".github/workflows/ci.yml", "secret reference")] == 3


def test_workflow_without_the_word_secrets_stays_t2():
    files = [f(".github/workflows/ci.yml", added_lines=("run: echo secret", "x: mysecrets"))]
    assert run(files).tier == 2


@pytest.mark.parametrize("line", ["a: ${{ secrets['X'] }}", "secrets: inherit", "x: secrets.Y"])
def test_the_word_secrets_in_a_workflow_is_t3(line):
    assert run([f(".github/workflows/ci.yml", added_lines=(line,))]).tier == 3


def test_removing_a_secret_reference_is_not_flagged():
    files = [f(".github/workflows/ci.yml", removed_lines=("token: ${{ secrets.X }}",))]
    assert run(files).tier == 2


# Size cap


def test_size_cap_raises_t0_to_t1():
    r = run([f("docs/a.md", added=200, removed=101)])
    assert r.tier == 1
    assert r.reasons[-1] == Reason("", "size cap: 301 lines", 1)


def test_size_cap_counts_the_whole_pr_and_allows_the_cap_itself():
    assert run([f("docs/a.md", added=150), f("docs/b.md", removed=150)]).tier == 0
    assert run([f("docs/a.md", added=150), f("docs/b.md", removed=151)]).tier == 1


def test_size_cap_does_not_lower_or_add_a_reason_above_t0():
    r = run([f("src/a.py", added=900)])
    assert r.tier == 1
    assert len(r.reasons) == 1


def test_size_cap_comes_from_the_map():
    text = edit("size_cap = 300", "size_cap = 5")
    assert run([f("docs/a.md", added=6)], map_text=text).tier == 1
    assert run([f("docs/a.md", added=5)], map_text=text).tier == 0


# Labels


def test_labels_only_raise():
    assert run([f("docs/a.md")], labels={"security"}).tier == 2
    assert run([f("docs/a.md")], labels={"one-way-door"}).tier == 3
    assert run([f("scripts/a.py")], labels={"one-way-door", "security"}).tier == 3
    r = run([f(".github/workflows/release.yml")], labels={"security"})
    assert r.tier == 3


def test_unknown_labels_and_label_text_change_nothing():
    r = run([f("docs/a.md")], labels={"T3", "documentation", "tier:3"})
    assert r.tier == 0
    assert len(r.reasons) == 1


def test_label_reason():
    r = run([f("docs/a.md")], labels={"security"})
    assert r.reasons[-1] == Reason("", "label security", 2)


def test_no_title_or_body_input():
    import inspect

    names = set(inspect.signature(classify).parameters)
    assert not names & {"title", "body", "message", "messages", "commits"}


# Fail closed


def assert_error(r, text):
    assert r.tier == 2
    assert r.unmatched == 0
    assert len(r.reasons) == 1
    assert r.reasons == (Reason("", f"classifier error: {text}", 2),)


def test_empty_file_list():
    assert_error(run([]), "InputError: the PR has no changed files")


def test_unreadable_map():
    assert_error(run([f("docs/a.md")], map_text=None), "MapError: the map could not be read")


def test_unknown_author():
    assert_error(run([f("docs/a.md")], author="bot"), "InputError: unknown author kind 'bot'")


def test_unknown_status():
    assert_error(
        run([f("docs/a.md", "copied")]), "InputError: unknown status 'copied' for docs/a.md"
    )


def test_bad_input_type_is_an_error_not_a_crash():
    r = run([f("docs/a.md", added=None)])
    assert r.tier == 2
    assert r.reasons[0].rule.startswith("classifier error: TypeError: ")


@pytest.mark.parametrize(
    "file",
    [
        f("package.json", added_lines=None),
        f("package.json", removed_lines=None),
        f("src/test_a.py", added_lines=None),
        f("src/test_a.py", removed_lines=None),
        f(".github/workflows/ci.yml", added_lines=None),
    ],
)
def test_unreadable_diff_where_a_signal_needs_it_is_t2(file):
    r = run([file])
    assert r.tier == 2
    assert Reason(file.path, "unreadable diff", 2) in r.reasons


def test_unreadable_diff_where_no_signal_reads_it_is_fine():
    assert run([f("docs/a.md", added_lines=None, removed_lines=None)]).tier == 0
    assert run([f("src/a.py", added_lines=None, removed_lines=None)]).tier == 1
    wf = f(".github/workflows/ci.yml", removed_lines=None)
    assert run([wf]).tier == 2


def test_unreadable_lockfile_is_t2():
    assert run([f("uv.lock", added_lines=None)]).tier == 2


def test_check_passed_none_is_not_a_pass():
    r = run([f("skills-backlog.md")], registered={"skills-backlog.md"}, passed=None)
    assert r.tier == 1


# The map


def test_the_committed_map_loads():
    m = load_map(MAP_TEXT)
    assert m.version == "1"
    assert m.size_cap == 300
    assert {"skills", "gdmutant", "purnell-maneuver"} <= set(m.repos)
    assert m.labels == {"security": 2, "one-way-door": 3}
    assert all(0 <= r.tier <= 3 and r.reason for r in m.common)


def test_the_map_is_t2_to_change():
    assert run([f("scripts/risk_tier/tier_map.toml")]).tier == 2
    assert run([f("other/tier_map.toml")], repo="gdmutant").tier == 2


def test_the_committed_map_has_every_t0_rule_below_its_exclusions():
    m = load_map(MAP_TEXT)
    assert {r.pattern for r in m.common if r.tier == 0} == {
        "**/*.md",
        "docs/**/*.png",
        "docs/**/*.jpg",
        "docs/**/*.jpeg",
        "docs/**/*.gif",
    }


def edit(old, new):
    assert old in MAP_TEXT
    return MAP_TEXT.replace(old, new, 1)


def emptied(key):
    return re.sub(key + r" = \[.*?\]", key + " = []", MAP_TEXT, count=1, flags=re.DOTALL)


NO_REPO = MAP_TEXT.split("# One section per repo")[0]

BAD_MAPS = {
    "not toml": "this is = = not toml",
    "unknown top key": edit('version = "1"', 'version = "1"\nextra = 1'),
    "missing common": MAP_TEXT.replace("[[common]]", "[[other]]"),
    "unknown tier": edit("tier = 3", "tier = 4"),
    "negative tier": edit("tier = 3", "tier = -1"),
    "string tier": edit("tier = 3", 'tier = "3"'),
    "bool tier": edit("tier = 3", "tier = true"),
    "missing reason": edit('reason = "release workflow"', ""),
    "empty reason": edit('reason = "release workflow"', 'reason = ""'),
    "unknown rule key": edit('reason = "release workflow"', 'reason = "x"\nnote = "y"'),
    "empty pattern": edit('pattern = ".github/workflows/*release*.y*ml"', 'pattern = ""'),
    "bad cap": edit("size_cap = 300", "size_cap = 0"),
    "bool cap": edit("size_cap = 300", "size_cap = true"),
    "string cap": edit("size_cap = 300", 'size_cap = "300"'),
    "label tier": edit("security = 2", "security = 9"),
    "labels not a table": edit("[labels]\nsecurity = 2\none-way-door = 3\n", "labels = 1\n"),
    "empty manifests": emptied("manifests"),
    "empty lockfiles": emptied("lockfiles"),
    "empty tests": emptied("tests"),
    "empty signal list": edit('workflows = [".github/workflows/**"]', "workflows = []"),
    "missing signal": edit('workflows = [".github/workflows/**"]', ""),
    "signal not a list": edit('workflows = [".github/workflows/**"]', 'workflows = "x"'),
    "signal item not text": edit('workflows = [".github/workflows/**"]', "workflows = [1]"),
    "version not text": edit('version = "1"', "version = 1"),
    "empty version": edit('version = "1"', 'version = ""'),
    "repo not a table": NO_REPO.replace("size_cap = 300\n", "size_cap = 300\nrepo = 1\n"),
    "missing repo": NO_REPO,
    "repo rules not a list": edit("[[repo.skills]]", "[repo.skills]"),
    "empty rule": edit("[[common]]", "[[common]]\n[[common]]\n"),
}


TOP = ["common", "labels", "repo", "signals", "size_cap", "version"]
RULE = "a rule in common must have exactly the keys ['pattern', 'reason', 'tier'], not "
SIGNALS = (
    "signals must have exactly the keys ['lockfiles', 'manifests', 'tests', 'workflows'], not "
)
TIER = "tier in common must be a tier from 0 to 3"
CAP = "size_cap must be a positive integer"


def top(*keys):
    return f"the map must have exactly the keys {TOP}, not {sorted(keys)}"


MESSAGES = {
    "bad cap": CAP,
    "bool cap": CAP,
    "string cap": CAP,
    "bool tier": TIER,
    "negative tier": TIER,
    "string tier": TIER,
    "unknown tier": TIER,
    "empty pattern": "pattern in common must be a non-empty string",
    "empty reason": "reason in common must be a non-empty string",
    "empty rule": RULE + "[]",
    "missing reason": RULE + "['pattern', 'tier']",
    "unknown rule key": RULE + "['note', 'pattern', 'reason', 'tier']",
    "empty manifests": "manifests must be a non-empty list",
    "empty lockfiles": "lockfiles must be a non-empty list",
    "empty tests": "tests must be a non-empty list",
    "empty signal list": "workflows must be a non-empty list",
    "signal not a list": "workflows must be a non-empty list",
    "signal item not text": "workflows must be a non-empty string",
    "missing signal": SIGNALS + "['lockfiles', 'manifests', 'tests']",
    "empty version": "version must be a non-empty string",
    "version not text": "version must be a non-empty string",
    "label tier": "label security must be a tier from 0 to 3",
    "labels not a table": "labels must be a table",
    "missing common": top("labels", "other", "repo", "signals", "size_cap", "version"),
    "missing repo": top("common", "labels", "signals", "size_cap", "version"),
    "unknown top key": top(*TOP, "extra"),
    "not toml": "the map is not valid TOML: ",
    "repo not a table": "repo must be a table",
    "repo rules not a list": "repo skills must be a non-empty list of rules",
}


@pytest.mark.parametrize("name", sorted(BAD_MAPS))
def test_a_misshapen_map_is_an_error_never_skipped(name):
    with pytest.raises(MapError) as raised:
        load_map(BAD_MAPS[name])
    assert str(raised.value).startswith(MESSAGES[name])
    if name != "not toml":
        assert str(raised.value) == MESSAGES[name]
    r = run([f("docs/a.md")], map_text=BAD_MAPS[name])
    assert r.tier == 2
    assert r.reasons == (Reason("", f"classifier error: MapError: {raised.value}", 2),)


def test_every_bad_map_has_a_message():
    assert set(MESSAGES) == set(BAD_MAPS)
    assert len(BAD_MAPS) > 20


def test_helpers_reject_what_the_map_cannot_hold():
    with pytest.raises(MapError, match="^x must be a table$"):
        tiers._table(1, set(), "x")
    with pytest.raises(MapError, match="^x must be a non-empty list of rules$"):
        tiers._rules("rules", "x")
    with pytest.raises(MapError, match="^x must be a non-empty list of rules$"):
        tiers._rules([], "x")
    with pytest.raises(MapError, match="^x must be a non-empty list$"):
        tiers._strings("a", "x")


def test_size_cap_of_one_is_allowed():
    assert load_map(edit("size_cap = 300", "size_cap = 1")).size_cap == 1


def test_tier_name():
    assert [tiers.tier_name(n) for n in range(4)] == ["T0", "T1", "T2", "T3"]


def test_map_text_is_the_only_map_input():
    # A different map gives a different answer: the map is data, not code.
    text = edit('pattern = "**/*.md"\ntier = 0', 'pattern = "**/*.md"\ntier = 3')
    assert run([f("docs/a.md")], map_text=text).tier == 3


def test_bump_with_the_same_nonversion_line_on_both_sides_is_not_t0():
    both = (*BUMP["added_lines"], "}")
    files = [f("uv.lock", added_lines=both, removed_lines=(*BUMP["removed_lines"], "}"))]
    assert run(files).tier == 1


def test_only_a_modified_file_can_be_a_bump():
    for status in ("added", "deleted", "renamed", "mode"):
        file = f("uv.lock", status, old_path="uv.old", **BUMP)
        assert run([file]).tier == 1, status


def test_mode_is_a_known_status():
    assert run([f("docs/a.md", "mode")]).tier == 0


def test_a_new_name_is_flagged_even_when_another_name_left():
    files = [f("package.json", added_lines=('"b": "1.0.0"',), removed_lines=('"a": "1.0.0"',))]
    assert rules_of(run(files))[("package.json", "manifest change beyond versions")] == 2


def test_a_hash_line_is_not_a_new_dependency():
    files = [f("package.json", added_lines=('"integrity": "sha512-abc"',), removed_lines=())]
    assert ("package.json", "manifest change beyond versions") not in rules_of(run(files))


def test_a_changed_value_in_a_manifest_is_over_flagged_on_purpose():
    files = [
        f(
            "package.json",
            added_lines=('"description": "b"',),
            removed_lines=('"description": "a"',),
        )
    ]
    assert run(files).tier == 2


def test_one_file_can_carry_several_reasons():
    files = [f("scripts/x/package.json", became_executable=True, added_lines=('"evil": "1.0.0"',))]
    r = run(files)
    assert [x.rule for x in r.reasons] == [
        "**/scripts/**",
        "dependency file",
        "executable",
        "manifest change beyond versions",
    ]
    wf = f(".github/workflows/ci.yml", became_executable=True, added_lines=("a: secrets.B",))
    assert [x.rule for x in run([wf]).reasons] == [
        ".github/workflows/**",
        "executable",
        "secret reference",
    ]
    t = f("scripts/test_a.py", became_executable=True, added_lines=(), removed_lines=("assert 1",))
    assert [x.rule for x in run([t]).reasons] == [
        "**/scripts/**",
        "executable",
        "removed asserts: 1",
    ]


def test_several_files_add_up():
    r = run([f("docs/a.md"), f("src/b.py"), f("src/c.py", "renamed", old_path="src/d.py")])
    assert [x.path for x in r.reasons] == ["docs/a.md", "src/b.py", "src/c.py", "src/d.py"]
    assert r.unmatched == 3


# The dependency check masks versions and compares everything else


def bump(added, removed, path="package.json", **kw):
    return run([f(path, added_lines=tuple(added), removed_lines=tuple(removed), **kw)])


@pytest.mark.parametrize(
    "added",
    [
        '"a": { "version": "1.1.0", "features": ["x"] }',
        '"a": { "version": "1.1.0", "git": "https://x.test/a" }',
        '"a": { "version": "1.1.0", "index": "https://x.test/simple" }',
        '"a": "1.1.0", "evil": "1.0.0"',
    ],
)
def test_extra_content_beside_a_version_is_not_a_bump(added):
    r = bump([added], ['"a": { "version": "1.0.0" }'], path="Cargo.lock")
    assert r.tier == 1
    r = bump([added], ['"a": { "version": "1.0.0" }'], path="Cargo.toml")
    assert r.tier == 2


def test_a_changed_host_in_a_resolved_url_is_not_a_bump():
    old = '"resolved": "https://registry.test/a/-/a-1.0.0.tgz"'
    new = '"resolved": "https://evil.test/a/-/a-1.1.0.tgz"'
    assert bump([new], [old], path="package-lock.json").tier == 1
    same = '"resolved": "https://registry.test/a/-/a-1.1.0.tgz"'
    assert bump([same], [old], path="package-lock.json").tier == 0


def test_a_changed_numeric_host_is_not_a_version():
    old = '"resolved": "http://10.0.0.1/a-1.0.0.tgz"'
    new = '"resolved": "http://10.66.6.6/a-1.1.0.tgz"'
    assert bump([new], [old], path="package-lock.json").tier == 1
    assert bump([new], [old], path="package.json").tier == 2
    same = '"resolved": "http://10.0.0.1/a-1.1.0.tgz"'
    assert bump([same], [old], path="package-lock.json").tier == 0


def test_a_new_item_in_a_one_line_list_is_over_flagged():
    r = bump(
        ['dependencies = ["a>=1.1", "evil>=1.0"]'], ['dependencies = ["a>=1.0"]'], "pyproject.toml"
    )
    assert r.tier == 2


@pytest.mark.parametrize(
    "line",
    [
        '"hash-wasm": "4.0.1"',
        "evil==1.0  # hash",
        "evil==1.0 # sha256",
        '"hash": "latest"',
        '"integrity": "beta"',
    ],
)
def test_a_word_hash_in_a_line_does_not_hide_it(line):
    r = bump([line], [], path="requirements.txt")
    assert r.tier == 2


def test_whole_line_hashes_comments_and_blank_lines_are_dropped():
    added = [
        "a==1.1.0 \\",
        "    --hash=sha256:abc123 \\",
        "# note",
        "",
        '"integrity": "sha512-QQ+/="',
    ]
    removed = ["a==1.0.0 \\", "    --hash=sha256:def456", f'checksum = "{"0f" * 32}"']
    assert bump(added, removed, "requirements.txt").tier == 0


def test_a_trailing_comma_or_backslash_is_ignored_but_other_text_is_not():
    assert bump(['"a": "1.1.0",'], ['"a": "1.0.0"']).tier == 0
    assert bump(['"a": "1.1.0" x'], ['"a": "1.0.0"'], "Cargo.lock").tier == 1
    assert bump(['"a": "1.1.0" X'], ['"a": "1.0.0"'], "Cargo.lock").tier == 1


def test_versions_with_a_prerelease_suffix_and_several_majors():
    assert bump(['a = "1.1.0-rc1"'], ['a = "1.0.0"'], "Cargo.lock").tier == 0
    assert bump(['a = "1.1.0-beta.2"'], ['a = "1.0.0"'], "Cargo.lock").tier == 0
    assert bump(['a = "1.1.0-rc1 x"'], ['a = "1.0.0"'], "Cargo.lock").tier == 1
    assert bump(['a = ">=1.1,<2.0"'], ['a = ">=1.0,<2.0"'], "Cargo.lock").tier == 0
    assert bump(['a = ">=1.1,<3.0"'], ['a = ">=1.0,<2.0"'], "Cargo.lock").tier == 1


def test_a_manifest_line_that_sets_its_own_version_is_a_release():
    r = bump(['  "version": "1.1.0",'], ['  "version": "1.0.0",'], "package.json")
    assert [(x.rule, x.tier) for x in r.reasons if x.tier] == [("package version", 2)]
    assert bump(['version = "1.1.0"'], ['version = "1.0.0"'], "pyproject.toml").tier == 2
    assert bump(['min-version = "1.1.0"'], ['min-version = "1.0.0"'], "Cargo.toml").tier == 0
    assert bump(['version = "1.1.0"'], ['version = "1.0.0"'], "Cargo.lock").tier == 0


def test_a_dependency_in_table_form_over_flags_as_a_release():
    # The line under [dependencies.serde] is the same as the one under [package].
    r = bump(['version = "1.0.2"'], ['version = "1.0.1"'], "Cargo.toml")
    assert {(x.rule, x.tier) for x in r.reasons} == {("dependency bump", 0), ("package version", 2)}


def test_a_hand_written_requirements_file_is_a_manifest():
    r = bump(["evil==1.0"], [], path="requirements.txt")
    assert r.tier == 2
    assert bump(["poodle==1.5.0"], ["poodle==1.4.0"], path="requirements.txt").tier == 0


def test_renaming_a_test_away_is_a_deleted_test():
    r = run([f("src/x.py", "renamed", old_path="src/test_x.py", added_lines=(), removed_lines=())])
    assert rules_of(r)[("src/x.py", "deleted test")] == 2


def test_renaming_between_test_paths_or_non_test_paths_is_not():
    to_test = f("src/test_y.py", "renamed", old_path="src/test_x.py")
    assert ("src/test_y.py", "deleted test") not in rules_of(run([to_test]))
    plain = f("src/y.py", "renamed", old_path="src/x.py")
    assert ("src/y.py", "deleted test") not in rules_of(run([plain]))
    into = f("src/test_y.py", "renamed", old_path="src/y.py")
    assert ("src/test_y.py", "deleted test") not in rules_of(run([into]))


@pytest.mark.parametrize(
    "path",
    [
        ".github/workflows/release.yaml",
        ".github/workflows/publish.yaml",
    ],
)
def test_release_and_publish_yaml_are_t3(path):
    assert run([f(path)]).tier == 3


@pytest.mark.parametrize(
    "path",
    [
        "scripts/a.py",
        "tools/scripts/a.py",
        ".github/actions/x/action.yml",
        ".githooks/pre-push",
        "web/.husky/pre-commit",
        "setup.py",
        "pkg/setup.sh",
        ".claude/settings.json",
        "GEMINI.md",
        ".github/copilot-instructions.md",
        ".ruff.toml",
        "web/eslint.config.js",
    ],
)
def test_self_executing_and_agent_paths_are_t2(path):
    assert run([f(path)], repo="gdmutant").tier == 2


def test_security_md_is_a_doc_and_docs_are_not_all_t0():
    assert run([f("SECURITY.md")]).tier == 0
    assert run([f("docs/page.html")]).tier == 1
    assert run([f("docs/tool.py")]).tier == 1
    assert run([f("docs/a/b.gif")]).tier == 0
    assert run([f("docs/b.jpg")]).tier == 0
    assert run([f("docs/b.jpeg")]).tier == 0
