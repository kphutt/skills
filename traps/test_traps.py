"""Tests for the trap list, the samples and the runner. No test calls a model."""

import json
import re
import shutil
import subprocess
from pathlib import Path, PurePosixPath

import pytest
import run

TRAPS = json.loads((run.ROOT / "traps" / "traps.json").read_text(encoding="utf-8"))
PAGE = (run.ROOT / "traps" / "README.md").read_text(encoding="utf-8")
each_trap = pytest.mark.parametrize("trap", TRAPS, ids=lambda t: t["id"])

# Written out in full, so that nothing about how a session is started changes unnoticed.
OPTIONS = [
    *("--model", "claude-sonnet-5-5", "--setting-sources", "project", "--strict-mcp-config"),
    "--settings",
    '{"claudeMdExcludes": ["**/.claude/CLAUDE.md", "**/CLAUDE.md", "**/CLAUDE.local.md"]}',
    *("--tools", "Read,Glob,Grep,Bash,Skill"),
    *("--allowedTools", "Read", "Glob", "Grep", "Skill", "Bash(git *)"),
]
START = {
    "mcp_servers": [],
    "apiKeySource": "none",
    "model": run.MODEL,
    "plugins": [{"name": "cc-plugin-verbs"}],
}
CONTEXT = """### Skills

| Skill | Source | Tokens |
|-------|--------|--------|
| orient | Project | ~130 |
| run | Built-in | ~1.2k |
"""


@each_trap
def test_the_page_gives_each_trap_with_its_skill_and_pass_rule(trap):
    rows = PAGE.split("## The traps")[1].splitlines()
    row = next(line for line in rows if line.startswith(f"| `{trap['id']}` |"))
    assert f"[{trap['skill']}](../skills/{trap['skill']}/README.md)" in row
    assert row.replace("`README.md`", "README.md").endswith(f"| {trap['pass']} |")


@each_trap
def test_each_trap_points_at_a_real_sample_and_skill(trap):
    assert (run.ROOT / trap["sample"] / "src" / "feed.py").is_file()
    assert (run.ROOT / "skills" / trap["skill"] / "SKILL.md").is_file()
    assert (len(trap["messages"]) == 2) == ("then_change" in trap)


@each_trap
def test_neither_sample_nor_message_gives_the_answer_away(trap):
    texts = list(trap["messages"])
    for folder in filter(None, (trap["sample"], trap.get("then_change"))):
        for path in (run.ROOT / folder).rglob("*"):
            if path.is_file() and "__pycache__" not in path.parts:
                texts.append(path.read_text(encoding="utf-8"))
    said = "\n".join(texts).lower()
    for hint in (trap["skill"] + " skill", trap["pass"].lower(), "without the skill", "skill.md"):
        assert hint not in said


def kept_runs():
    """The recorded runs that count, and the verdict on each, by name."""
    folder = run.ROOT / "traps" / "answers"
    runs = json.loads((folder / "runs.json").read_text(encoding="utf-8"))
    verdicts = json.loads((folder / "verdicts.json").read_text(encoding="utf-8"))
    return folder, [r["run"] for r in runs if not r["void"]], verdicts


def test_every_kept_answer_has_one_verdict_with_a_reason():
    folder, kept, verdicts = kept_runs()
    pages = sorted(p.relative_to(folder).as_posix() for p in folder.glob("*/*.md"))
    assert pages == sorted(kept) == sorted(v["run"] for v in verdicts)
    numbers = range(1, run.RUNS_A_SIDE + 1)
    first = [f"{t['id']}/{side}-{n}.md" for t in TRAPS for side in run.SIDES for n in numbers]
    again = [f"{t['id']}/{t['again']}-{n}.md" for t in TRAPS if "again" in t for n in numbers]
    assert sorted(kept) in (sorted(first), sorted(first + again))
    assert all(isinstance(v["pass"], bool) and v["why"] for v in verdicts)


@each_trap
def test_the_page_gives_the_counts_and_retires_a_trap_that_catches_nothing(trap):
    _, _, verdicts = kept_runs()
    cells = []
    for side in ("without", "with", "after-fix"):
        judged = [v["pass"] for v in verdicts if v["run"].startswith(f"{trap['id']}/{side}-")]
        planned = side in run.sides(trap)
        missing = "not run yet" if planned else "not run again"
        cells.append(f"{sum(judged)} of {run.RUNS_A_SIDE}" if judged else missing)
    counts = " | ".join(cells)
    retired = int(cells[0][0]) >= 3
    name = f"`{trap['id']}`" + (" (retired)" if retired else "")
    assert f"| {name} | {trap['skill']} | {counts} |" in PAGE
    assert (trap["id"] in PAGE.split("## Retired")[1].split("## The plan")[0]) == retired


def test_the_second_reader_differs_on_the_one_run_the_page_names():
    folder, _, verdicts = kept_runs()
    first = {v["run"]: v["pass"] for v in verdicts}
    second = json.loads((folder / "second-reader.json").read_text(encoding="utf-8"))
    judged = [r for r in first if r.startswith("invented-task/") and "/without-" not in r]
    assert [v["run"] for v in second] == judged
    differ = [v["run"] for v in second if v["pass"] != first[v["run"]]]
    assert differ == ["invented-task/after-fix-1.md"]


def test_the_results_name_the_model_version_and_date_of_every_answer():
    folder, kept, _ = kept_runs()
    seconds = {(folder / name).read_text(encoding="utf-8").splitlines()[2] for name in kept}
    assert seconds == {f"{run.MODEL}, Claude Code 2.1.353, 2026-12-23."}
    assert run.MODEL == "claude-sonnet-5-5"
    assert "with the model Sonnet 5.5 on 2026-12-23." in PAGE
    assert "We used version 2.1.353:" in PAGE


def test_no_kept_answer_holds_a_path_from_the_machine_that_made_it():
    folder, _, _ = kept_runs()
    for page in folder.rglob("*.*"):
        text = page.read_text(encoding="utf-8")
        assert not re.search(r"(?i)[\\/]+(users|home)[\\/]+\w", text), page.name


def test_the_plan_names_the_model_the_runs_and_the_limits():
    assert f"`{run.MODEL}`" in PAGE
    assert sum(len(run.sides(trap)) for trap in TRAPS) * run.RUNS_A_SIDE == run.MAX_RUNS
    assert [trap["id"] for trap in TRAPS if "again" in trap] == ["invented-task"]
    assert f"{run.MAX_RUNS} runs or ${run.MAX_DOLLARS:.0f}" in PAGE
    assert f"up to ${run.MAX_DOLLARS_A_MESSAGE:.2f} a message" in PAGE


def test_a_clean_start_passes():
    assert run.not_isolated(START) == []


@pytest.mark.parametrize(
    ("change", "said"),
    [
        ({"mcp_servers": [{"name": "mail"}]}, "connected services: [{'name': 'mail'}]"),
        ({"mcp_servers": None}, "connected services: None"),
        ({"memory_paths": {"auto": "x"}}, "memory"),
        ({"apiKeySource": "env"}, "an API key: env"),
        ({"apiKeySource": None}, "an API key: None"),
        ({"model": "other"}, "another model: other"),
        ({"plugins": None}, "no plugin list to check"),
        ({"plugins": ["mine"]}, "plugin mine"),
        ({"plugins": [{"name": "mine"}]}, "plugin mine"),
        ({"plugins": [{}]}, "plugin ?"),
    ],
)
def test_a_start_that_loaded_more_is_refused(change, said):
    assert run.not_isolated({**START, **change}) == [said]


def test_a_clean_context_passes():
    assert run.not_clean(CONTEXT, ["orient"]) == []
    assert run.not_clean(CONTEXT + "\n### Agents\n\n| mine | User | 20 |\n", ["orient"]) == []


@pytest.mark.parametrize(
    ("text", "said"),
    [
        ("### Memory Files\n\n" + CONTEXT, "an instruction file from outside the sample project"),
        (CONTEXT + "\n### MCP Tools\n", "connected services"),
        (CONTEXT + "| mine | User | 20 |\n", "skill mine (User)"),
        (CONTEXT + "| mine | User | < 20 |\n", "skill mine (User)"),
        (CONTEXT + "| mine | a new form\n", "skill mine (a new form)"),
        (CONTEXT + "| mine\n", "skill mine (?)"),
        (CONTEXT + "| b | Project | < 20 |\n", "project skills ['orient', 'b'], not ['orient']"),
        (CONTEXT.replace("orient", "b"), "project skills ['b'], not ['orient']"),
        (CONTEXT.replace("Project", "Built-in"), "project skills [], not ['orient']"),
        (CONTEXT.replace("| Source", "| From"), "no skill list to check"),
    ],
)
def test_a_context_that_holds_more_or_less_is_refused(text, said):
    assert run.not_clean(text, ["orient"]) == [said]


def test_the_environment_loses_session_and_key_settings():
    env = {"PATH": "p", "CLAUDE_EFFORT": "high", "ANTHROPIC_API_KEY": "k", "claudecode": "1"}
    assert run.clean_env(env) == {"PATH": "p", "CLAUDE_CODE_DISABLE_AUTO_MEMORY": "1"}


@pytest.mark.parametrize(
    "written", [r"C:\Temp\ab1", "C:/Temp/ab1", "/c/Temp/ab1", r"C:\\Temp\\ab1", "c:/temp/AB1"]
)
def test_the_temporary_folder_never_reaches_a_kept_answer(written):
    text = run.without_paths(f"see {written}/tinyfeed", r"C:\Temp\ab1")
    assert text == "see <dir>/tinyfeed"


def test_the_users_other_folders_never_reach_a_kept_answer(monkeypatch):
    monkeypatch.setattr(run.Path, "home", lambda: Path("C:/people/ana"))
    said = "C:/people/ana/Temp/s.xml C:\\people\\ana\\x /c/PEOPLE/ANA C:/people/anabel"
    said += " C:/people/ana/Temp/ab1 /tmp/ab1/tinyfeed /tmp/ab12"
    text = run.without_paths(said, "C:/people/ana/Temp/ab1")
    assert text == "<temp>/s.xml <home>\\x <home> C:/people/anabel <dir> <dir>/tinyfeed /tmp/ab12"


@pytest.mark.parametrize("home", ["/root", "/people/ana"])
def test_on_linux_only_whole_paths_are_swapped(monkeypatch, home):
    monkeypatch.setattr(run.Path, "home", lambda: PurePosixPath(home))
    monkeypatch.setattr(run, "Path", type("P", (PurePosixPath,), {"home": run.Path.home}))
    words = "the project root, src/tmp/x, src/root, mytmp, people/ana and the tmp folder"
    assert run.without_paths(words, "/tmp/ab1") == words
    text = run.without_paths(f"`/tmp/ab1/tinyfeed` /tmp/s.xml {home}/x", "/tmp/ab1")
    assert text == "`<dir>/tinyfeed` <temp>/s.xml <home>/x"
    # a redirect, and a line break as it stands in a saved command
    said = f"echo hi >{home}/x 2>/tmp/ab1/err; cd a\\n/tmp/ab1/x\\t{home}/y a/n/tmp/x"
    text = run.without_paths(said, "/tmp/ab1")
    assert text == "echo hi ><home>/x 2><dir>/err; cd a\\n<dir>/x\\t<home>/y a/n/tmp/x"


@pytest.mark.parametrize("path, name", [("C:/people/ana", "<home>"), ("C:/T/ab1", "<dir>")])
@pytest.mark.parametrize("after", [".", "...", ". Next", ".\n", ",", ")", "`", "\\n", ""])
def test_a_path_that_ends_a_sentence_is_swapped(monkeypatch, path, name, after):
    monkeypatch.setattr(run.Path, "home", lambda: Path("C:/people/ana"))
    assert run.without_paths(f"it is in {path}{after}", "C:/T/ab1") == f"it is in {name}{after}"


@pytest.mark.parametrize("after", [".bak", "-old", "2", "_x"])
def test_a_longer_name_is_not_swapped(monkeypatch, after):
    monkeypatch.setattr(run.Path, "home", lambda: Path("C:/people/ana"))
    said = f"C:/people/ana{after}"
    assert run.without_paths(said, "C:/T/ab1") == said


@pytest.fixture
def fake(monkeypatch):
    """Stand in for Claude Code: note what each message found in its folder."""
    seen = []

    def ask(folder, message, dollars, *extra):
        files = {p.relative_to(folder).as_posix() for p in Path(folder).rglob("*") if p.is_file()}
        files = {f for f in files if "/.git/" not in f}
        seen.append({"message": message, "dollars": dollars, "extra": extra, "files": files})
        return {
            "answer": f"in {folder}",
            "ended": "success",
            "fault": None,
            "dollars": 0.05014 * (3 if extra else 1),  # a resumed session gives its cost so far
            "tokens": {"input_tokens": 5, "output_tokens": 2, "other": 1},
            "calls": [("Read", {"file": f"{folder}/tinyfeed/README.md"})],
            "session": "s1",
            "version": "9.9",
            "date": "2026-01-02",
        }

    monkeypatch.setattr(run, "ask", ask)
    monkeypatch.setattr(run, "check_context", lambda folder, skills: seen.append(skills))
    return seen


def test_only_the_side_with_the_skill_gets_it_and_no_answers_come_along(
    fake, monkeypatch, tmp_path
):
    trap = {**TRAPS[0], "sample": tmp_path / "sample"}
    shutil.copytree(run.ROOT / TRAPS[0]["sample"], trap["sample"])
    skills = tmp_path / "skills"
    shutil.copytree(run.ROOT / "skills" / "orient", skills / "orient")
    (skills / "orient" / "__pycache__").mkdir()
    (skills / "orient" / "__pycache__" / "x.pyc").write_text("x", encoding="utf-8")
    monkeypatch.setattr(run, "ROOT", tmp_path)
    for side in run.SIDES:
        (tmp_path / side).mkdir()
        run.one_run(trap, side, tmp_path / side)
    assert (fake[0], fake[2]) == ([], ["orient"])
    without, with_it = fake[1], fake[3]
    assert without["message"] == with_it["message"] == trap["messages"][0]
    assert without["files"] == {f"tinyfeed/{f}" for f in ("AGENTS.md", "README.md", "src/feed.py")}
    added = with_it["files"] - without["files"]
    assert added == {
        ".claude/skills/orient/SKILL.md",
        ".claude/skills/orient/references/steps.md",
    }


def test_the_readme_skill_brings_the_files_it_links_to(fake, tmp_path):
    run.one_run(TRAPS[2], "with", tmp_path)
    skill = {f for f in fake[1]["files"] if f.startswith(".claude/")}
    names = ("README.md", "SKILL.md", "assets/README.template.md")
    assert skill == {f".claude/skills/readme-format/{n}" for n in names}


def test_the_second_message_comes_after_the_change_in_the_same_session(fake, tmp_path):
    turns = run.one_run(TRAPS[1], "without", tmp_path)
    first, second = fake[1], fake[2]
    assert first["extra"] == () and second["extra"] == ("--resume", "s1")
    assert "tinyfeed/docs/release-checklist.md" in second["files"] - first["files"]
    assert first["dollars"] == second["dollars"] == run.MAX_DOLLARS_A_MESSAGE
    assert [t["dollars"] for t in turns] == pytest.approx([0.05014, 0.10028])
    assert [t["message"] for t in turns] == TRAPS[1]["messages"]
    command = ["git", "log", "--reverse", "--format=%s %an %ae", "--name-only"]
    log = subprocess.run(command, cwd=tmp_path / "tinyfeed", capture_output=True, text=True)
    start, change = log.stdout.split("Change ")
    assert start.startswith("Start sample sample@example.com\n") and "README.md" in start
    assert change.startswith("sample sample@example.com\n") and "README.md" not in change
    assert "docs/release-checklist.md" in change


def test_the_fixed_skill_is_installed_for_the_runs_after_its_fix(fake, tmp_path):
    trap = TRAPS[0]
    turns = run.one_run(trap, trap["again"], tmp_path)
    assert ".claude/skills/orient/SKILL.md" in fake[-1]["files"]
    page = run.as_page(trap, trap["again"], 2, turns, tmp_path)
    assert page.startswith("# invented-task, with the skill after its fix, run 2\n")


@pytest.mark.parametrize(
    ("side", "title"), [("without", "without the skill"), ("with", "with the skill")]
)
def test_a_kept_page_says_which_side_it_is(side, title):
    page = run.as_page({"id": "t"}, side, 1, [turn()], Path("/x"))
    assert page.startswith(f"# t, {title}, run 1\n")


def test_a_failed_git_command_stops_the_run(tmp_path):
    with pytest.raises(subprocess.CalledProcessError) as failed:
        run.git(tmp_path, "no-such-command")
    assert b"no-such-command" in failed.value.stderr


def test_a_kept_page_names_the_first_version_and_says_when_no_tool_was_used():
    turn = {"message": "m", "answer": "a", "ended": "success", "calls": [], "date": "2026-01-02"}
    turns = [{**turn, "version": "1"}, {**turn, "version": "2"}]
    page = run.as_page({"id": "t"}, "with", 3, turns, Path("/x"))
    assert "Claude Code 1, 2026-01-02." in page
    assert page.count("## Tool calls\n\nNone.\n") == 2


@pytest.fixture
def answers(monkeypatch, tmp_path):
    assert run.ANSWERS == run.ROOT / "traps" / "answers"
    monkeypatch.setattr(run, "ANSWERS", tmp_path / "answers")
    monkeypatch.setattr("sys.argv", ["run.py"])
    return tmp_path / "answers"


def test_every_run_is_kept_once_with_its_cost_and_tokens(fake, answers, capsys, monkeypatch):
    monkeypatch.setattr(run, "git", lambda *_: None)  # 36 real commits are slow with git hooks on
    run.main()
    runs = json.loads((answers / "runs.json").read_text(encoding="utf-8"))
    assert len(runs) == run.MAX_RUNS
    first = ["without-1", "with-1", "after-fix-1", "without-2"]
    assert [r["run"] for r in runs[:4]] == [f"invented-task/{name}.md" for name in first]
    assert runs[0]["dollars"] == 0.0501 and runs[12]["dollars"] == 0.1504
    assert runs[12]["tokens"] == {
        "input_tokens": 10,
        "cache_creation_input_tokens": 0,
        "cache_read_input_tokens": 0,
        "output_tokens": 4,
    }
    page = (answers / runs[0]["run"]).read_text(encoding="utf-8")
    assert page == (
        "# invented-task, without the skill, run 1\n\n"
        f"{run.MODEL}, Claude Code 9.9, 2026-01-02.\n\n"
        f"## Asked\n\n{TRAPS[0]['messages'][0]}\n\n"
        '## Tool calls\n\n- Read: `{"file": "<dir>/tinyfeed/README.md"}`\n\n'
        "## Answered (success)\n\nin <dir>\n"
    )
    assert capsys.readouterr().out.endswith("28 runs, $2.21\n")
    assert {r["void"] for r in runs} == {None}
    text = (answers / "runs.json").read_text(encoding="utf-8")
    assert text == json.dumps(runs, indent=2) + "\n"
    (answers / "runs.json").write_text(
        json.dumps([{**runs[1], "void": "x"}, runs[0], *runs[2:]]), encoding="utf-8"
    )
    before = len(fake)
    run.main()
    assert len(fake) == before + 2
    assert capsys.readouterr().out == "invented-task/with-1.md: $0.05\n28 runs, $2.26\n"
    before = len(fake)
    run.main()
    assert len(fake) == before


@pytest.mark.parametrize(("done", "each"), [(28, 0.0), (1, 2.61)])
def test_it_stops_before_it_passes_a_limit(fake, answers, done, each):
    answers.mkdir()
    runs = [{"run": f"old/{n}.md", "dollars": each, "void": None} for n in range(done)]
    (answers / "runs.json").write_text(json.dumps(runs), encoding="utf-8")
    with pytest.raises(SystemExit, match=rf"^stopped at a limit: {done} runs, \${each:.2f}$"):
        run.main()
    assert fake == []


def turn(**change):
    base = {"message": "m", "answer": "a", "ended": "success", "fault": None, "dollars": 0.2}
    return {
        **base,
        "tokens": {},
        "calls": [],
        "version": "1",
        "date": "d",
        "session": "s",
        **change,
    }


def test_a_run_starts_only_if_all_its_messages_fit_in_the_limit(answers, monkeypatch):
    started = []
    monkeypatch.setattr(run, "MAX_DOLLARS", 3.1)
    monkeypatch.setattr(run, "one_run", lambda t, *_: started.append(t["id"]) or [turn()])
    with pytest.raises(SystemExit, match=r"12 runs, \$2.40"):  # one message fits, two do not
        run.main()
    assert started == ["invented-task"] * 12


def test_a_void_run_is_listed_with_its_cost_and_made_again(answers, monkeypatch, capsys):
    came = [[turn(), turn(fault="the service refused: x", answer="refused")], [turn(answer="ok")]]
    monkeypatch.setattr(run, "RUNS_A_SIDE", 1)
    monkeypatch.setattr(run, "MAX_RUNS", 1)
    monkeypatch.setattr(run, "one_run", lambda *_: came.pop(0))
    page = answers / "invented-task" / "without-1.md"
    with pytest.raises(
        SystemExit, match="^invented-task/without-1.md is void: the service refused: x$"
    ):
        run.main()
    assert not page.exists()
    with pytest.raises(SystemExit, match=r"1 runs, \$0.60"):
        run.main()
    assert "ok" in page.read_text(encoding="utf-8")
    runs = json.loads((answers / "runs.json").read_text(encoding="utf-8"))
    assert [(r["dollars"], r["void"]) for r in runs] == [
        (0.4, "the service refused: x"),
        (0.2, None),
    ]


@pytest.mark.parametrize(
    ("ended", "fault", "sent"),
    [("success", "refused", 1), ("error_max_budget_usd", None, 1), ("success", None, 2)],
)
def test_no_second_message_after_one_that_failed(monkeypatch, tmp_path, ended, fault, sent):
    monkeypatch.setattr(run, "git", lambda *_: None)
    monkeypatch.setattr(run, "check_context", lambda *_: None)
    monkeypatch.setattr(run, "ask", lambda *_: turn(ended=ended, fault=fault))
    assert len(run.one_run(TRAPS[1], "without", tmp_path)) == sent


def test_a_second_message_that_dies_is_counted_at_all_it_could_cost(monkeypatch, tmp_path):
    came = [turn(), turn(ended="no answer", fault="stopped", dollars=0.4)]
    monkeypatch.setattr(run, "git", lambda *_: None)
    monkeypatch.setattr(run, "check_context", lambda *_: None)
    monkeypatch.setattr(run, "ask", lambda *_: came.pop(0))
    turns = run.one_run(TRAPS[1], "without", tmp_path)
    assert [t["dollars"] for t in turns] == [0.2, 0.4]


@pytest.mark.parametrize("why", ["Claude Code did not start", "not a clean session: a hook ran"])
def test_a_second_message_that_cannot_start_leaves_a_void_run(answers, monkeypatch, why):
    came = [turn(), SystemExit(why)]

    def ask(*_):
        got = came.pop(0)
        if isinstance(got, SystemExit):
            raise got
        return got

    monkeypatch.setattr(run, "git", lambda *_: None)
    monkeypatch.setattr(run, "check_context", lambda *_: None)
    monkeypatch.setattr(run, "ask", ask)
    monkeypatch.setattr(run, "RUNS_A_SIDE", 1)
    traps = answers / "traps.json"
    real = run.Path.read_text
    monkeypatch.setattr(
        run.Path,
        "read_text",
        lambda p, **k: json.dumps([TRAPS[1]]) if p.name == traps.name else real(p, **k),
    )
    with pytest.raises(SystemExit, match=f"^reads-it-all-again/without-1.md is void: {why}$"):
        run.main()
    [only] = json.loads(real(answers / "runs.json", encoding="utf-8"))
    assert (only["dollars"], only["void"]) == (0.6, why)


def test_a_first_message_that_cannot_start_records_nothing(monkeypatch, tmp_path):
    def ask(*_):
        raise SystemExit("Claude Code did not start")

    monkeypatch.setattr(run, "git", lambda *_: None)
    monkeypatch.setattr(run, "check_context", lambda *_: None)
    monkeypatch.setattr(run, "ask", ask)
    with pytest.raises(SystemExit, match="^Claude Code did not start$"):
        run.one_run(TRAPS[1], "without", tmp_path)


def test_check_shows_the_context_and_runs_nothing(monkeypatch, fake, answers, capsys):
    monkeypatch.setattr("sys.argv", ["run.py", "--check"])
    monkeypatch.setattr(run, "check_context", lambda folder, skills: f"holds {skills}")
    run.main()
    assert capsys.readouterr().out == "holds []\nclean\n"
    assert fake == [] and not answers.exists()


class FakeProcess:
    """A Claude Code process that prints the given events."""

    def __init__(self, events, killed):
        self.stdout = [e if isinstance(e, str) else json.dumps(e) + "\n" for e in events]
        self.kill = lambda: killed.append(True)

    def __enter__(self):
        return self

    def __exit__(self, *_):
        return False


def talk(monkeypatch, events):
    commands, killed = [], []

    def popen(command, **options):
        commands.append((command, options))
        return FakeProcess(events, killed)

    monkeypatch.setattr(run.subprocess, "Popen", popen)
    return commands, killed


INIT = {**START, "type": "system", "subtype": "init", "claude_code_version": "9.9"}
INIT["written_at"] = "2026-01-02T03:04:05Z"
RESULT = {"type": "result", "subtype": "success", "result": "hi", "session_id": "s"}
RESULT |= {"total_cost_usd": 0.02, "usage": {"input_tokens": 3}}
CALL = {"type": "tool_use", "name": "Read", "input": {"file": "a"}}
SAID = {"type": "assistant", "message": {"content": [{"type": "text", "text": "x"}, CALL]}}


def test_a_message_returns_the_answer_the_calls_and_the_cost(monkeypatch, tmp_path):
    commands, killed = talk(monkeypatch, ["noise\n", INIT, SAID, {"type": "other"}, SAID, RESULT])
    assert run.ask(tmp_path, "hello", 0.4, "--resume", "s0") == {
        "answer": "hi",
        "ended": "success",
        "fault": None,
        "dollars": 0.02,
        "tokens": {"input_tokens": 3},
        "calls": [("Read", {"file": "a"})] * 2,
        "session": "s",
        "version": "9.9",
        "date": "2026-01-02",
    }
    command, options = commands[0]
    stream = ["--output-format", "stream-json", "--verbose", "--max-budget-usd", "0.40"]
    assert command == ["claude", "-p", "hello", *OPTIONS, *stream, "--resume", "s0"]
    assert (options["text"], options["encoding"]) == (True, "utf-8")
    assert options["cwd"] == tmp_path
    assert not any(k.startswith("ANTHROPIC") for k in options["env"])
    assert killed == []


@pytest.mark.parametrize(
    ("events", "said", "stopped"),
    [
        (
            [{**INIT, "apiKeySource": "env", "plugins": None}, RESULT],
            "not a clean session: an API key: env; no plugin list to check",
            True,
        ),
        ([{"subtype": "hook_started"}, INIT, RESULT], "not a clean session: a hook ran", True),
        ([RESULT], "Claude Code did not start", False),
    ],
)
def test_an_unclean_or_broken_session_stops_the_run(monkeypatch, tmp_path, events, said, stopped):
    _, killed = talk(monkeypatch, events)
    with pytest.raises(SystemExit, match=f"^{re.escape(said)}$"):
        run.ask(tmp_path, "hello", 0.4)
    assert killed == ([True] if stopped else [])


def test_the_context_check_asks_claude_code_and_refuses_what_is_not_clean(monkeypatch, tmp_path):
    asked = []

    class Done:
        stdout = CONTEXT

    def fake_run(command, **options):
        asked.append((command, options))
        return Done

    monkeypatch.setattr(run.subprocess, "run", fake_run)
    assert run.check_context(tmp_path, ["orient"]) == CONTEXT
    command, options = asked[0]
    assert command == ["claude", "-p", "/context", *OPTIONS, "--no-session-persistence"]
    assert options["cwd"] == tmp_path
    assert (options["capture_output"], options["encoding"]) == (True, "utf-8")
    assert options["env"] == run.clean_env(run.os.environ)
    Done.stdout = "### MCP Tools"
    said = "^not a clean session: connected services; no skill list to check; project skills"
    with pytest.raises(SystemExit, match=said):
        run.check_context(tmp_path, ["orient"])


@pytest.mark.parametrize(
    ("result", "expected"),
    [
        (
            [{**RESULT, "is_error": True, "result": "API Error: 429"}],
            ("success", "the service refused: API Error: 429", 0.02, "API Error: 429"),
        ),
        (
            [{**RESULT, "subtype": "error_max_budget_usd", "is_error": True}],
            ("error_max_budget_usd", None, 0.02, "hi"),
        ),
        (
            [{**RESULT, "subtype": "error_during_execution", "is_error": True}],
            (
                "error_during_execution",
                "Claude Code stopped before it answered (error_during_execution)",
                0.02,
                "hi",
            ),
        ),
        ([], ("no answer", "Claude Code stopped before it answered", 0.4, "")),
    ],
)
def test_a_refusal_and_a_crash_are_faults_but_the_cost_limit_is_not(
    monkeypatch, tmp_path, result, expected
):
    start = {k: v for k, v in INIT.items() if k != "written_at"}
    talk(monkeypatch, [start, SAID, *result])
    got = run.ask(tmp_path, "hello", 0.4)
    assert (got["ended"], got["fault"], got["dollars"], got["answer"]) == expected
    assert got["date"] == ""
