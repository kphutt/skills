"""Tests for the trap list, the samples and the runner. No test calls a model."""

import json
import re
import shutil
import subprocess
from pathlib import Path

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
    row = next(line for line in PAGE.splitlines() if line.startswith(f"| `{trap['id']}` |"))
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


def test_the_plan_names_the_model_the_runs_and_the_limits():
    assert f"`{run.MODEL}`" in PAGE
    assert len(TRAPS) * len(run.SIDES) * run.RUNS_A_SIDE == run.MAX_RUNS
    assert f"{run.MAX_RUNS} runs or ${run.MAX_DOLLARS:.0f}" in PAGE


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
    assert run.not_clean(CONTEXT) == []


@pytest.mark.parametrize(
    ("text", "said"),
    [
        ("", "no skill list to check"),
        ("### Memory Files\n\n" + CONTEXT, "an instruction file from outside the sample project"),
        (CONTEXT + "\n### MCP Tools\n", "connected services"),
        (CONTEXT + "| mine | User | 20 |\n", "skill mine (User)"),
        (CONTEXT + "\n### Agents\n", None),
        (CONTEXT + "\n### Agents\n\n| mine | User | 20 |\n", None),
    ],
)
def test_only_a_context_that_holds_more_is_refused(text, said):
    assert run.not_clean(text) == ([said] if said else [])


def test_the_environment_loses_session_and_key_settings():
    env = {"PATH": "p", "CLAUDE_EFFORT": "high", "ANTHROPIC_API_KEY": "k", "claudecode": "1"}
    assert run.clean_env(env) == {"PATH": "p", "CLAUDE_CODE_DISABLE_AUTO_MEMORY": "1"}


@pytest.mark.parametrize(
    "written", [r"C:\Temp\ab1", "C:/Temp/ab1", "/c/Temp/ab1", r"C:\\Temp\\ab1", "c:/temp/AB1"]
)
def test_the_temporary_folder_never_reaches_a_kept_answer(written):
    text = run.without_paths(f"see {written}/tinyfeed", r"C:\Temp\ab1")
    assert text == "see <dir>/tinyfeed"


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
            "dollars": 0.05014,
            "tokens": {"input_tokens": 5, "output_tokens": 2, "other": 1},
            "calls": [("Read", {"file": f"{folder}/tinyfeed/README.md"})],
            "session": "s1",
            "version": "9.9",
            "date": "2026-01-02",
        }

    monkeypatch.setattr(run, "ask", ask)
    monkeypatch.setattr(run, "check_context", lambda folder: seen.append("checked"))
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
        run.one_run(trap, side, tmp_path / side, 3.0)
    assert [s == "checked" for s in fake] == [True, False, True, False]
    without, with_it = fake[1], fake[3]
    assert without["message"] == with_it["message"] == trap["messages"][0]
    assert without["files"] == {f"tinyfeed/{f}" for f in ("AGENTS.md", "README.md", "src/feed.py")}
    added = with_it["files"] - without["files"]
    assert added == {
        ".claude/skills/orient/SKILL.md",
        ".claude/skills/orient/references/steps.md",
    }


def test_the_readme_skill_brings_the_files_it_links_to(fake, tmp_path):
    run.one_run(TRAPS[2], "with", tmp_path, 3.0)
    skill = {f for f in fake[1]["files"] if f.startswith(".claude/")}
    names = ("README.md", "SKILL.md", "assets/README.template.md")
    assert skill == {f".claude/skills/readme-format/{n}" for n in names}


def test_the_second_message_comes_after_the_change_in_the_same_session(fake, tmp_path):
    turns = run.one_run(TRAPS[1], "without", tmp_path, 0.42)
    first, second = fake[1], fake[2]
    assert first["extra"] == () and second["extra"] == ("--resume", "s1")
    assert "tinyfeed/docs/release-checklist.md" in second["files"] - first["files"]
    assert first["dollars"] == run.MAX_DOLLARS_A_MESSAGE
    assert second["dollars"] == pytest.approx(0.42 - 0.05014)
    assert [t["message"] for t in turns] == TRAPS[1]["messages"]
    command = ["git", "log", "--reverse", "--format=%s %an %ae", "--name-only"]
    log = subprocess.run(command, cwd=tmp_path / "tinyfeed", capture_output=True, text=True)
    start, change = log.stdout.split("Change ")
    assert start.startswith("Start sample sample@example.com\n") and "README.md" in start
    assert change.startswith("sample sample@example.com\n") and "README.md" not in change
    assert "docs/release-checklist.md" in change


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
    monkeypatch.setattr(run, "git", lambda *_: None)  # 32 real commits are slow with git hooks on
    run.main()
    runs = json.loads((answers / "runs.json").read_text(encoding="utf-8"))
    assert len(runs) == run.MAX_RUNS
    assert runs[0]["run"] == "invented-task/without-1.md"
    assert runs[1]["run"] == "invented-task/with-1.md"
    assert runs[0]["dollars"] == 0.0501 and runs[8]["dollars"] == 0.1003
    assert runs[8]["tokens"] == {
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
    assert capsys.readouterr().out.endswith("24 runs, $1.60\n")
    sent = [s["dollars"] for s in fake if s != "checked"]
    assert set(sent) == {run.MAX_DOLLARS_A_MESSAGE}
    text = (answers / "runs.json").read_text(encoding="utf-8")
    assert text == json.dumps(runs, indent=2) + "\n"
    (answers / "runs.json").write_text(json.dumps(runs[:1] + runs[2:]), encoding="utf-8")
    before = len(fake)
    run.main()
    assert len(fake) == before + 2
    assert capsys.readouterr().out == "invented-task/with-1.md: $0.05\n24 runs, $1.60\n"
    before = len(fake)
    run.main()
    assert len(fake) == before


@pytest.mark.parametrize(("done", "each"), [(24, 0.0), (1, 2.61)])
def test_it_stops_before_it_passes_a_limit(fake, answers, done, each):
    answers.mkdir()
    runs = [{"run": f"old/{n}.md", "dollars": each} for n in range(done)]
    (answers / "runs.json").write_text(json.dumps(runs), encoding="utf-8")
    with pytest.raises(SystemExit, match=rf"^stopped at a limit: {done} runs, \${each:.2f}$"):
        run.main()
    assert fake == []


def test_a_message_never_gets_more_than_what_is_left(fake, answers, monkeypatch):
    monkeypatch.setattr(run, "git", lambda *_: None)
    monkeypatch.setattr(run, "MAX_DOLLARS_A_MESSAGE", 0.05)
    monkeypatch.setattr(run, "one_run", lambda *given: left.append(given[3]) or [turn])
    left, turn = [], {"dollars": 0.5, "tokens": {}, "message": "m", "answer": "a", "calls": []}
    turn |= {"ended": "success", "version": "1", "date": "d"}
    with pytest.raises(SystemExit):
        run.main()
    assert left == [3.0, 2.5, 2.0, 1.5, 1.0, 0.5]


def test_check_shows_the_context_and_runs_nothing(monkeypatch, fake, answers, capsys):
    monkeypatch.setattr("sys.argv", ["run.py", "--check"])
    monkeypatch.setattr(run, "check_context", lambda folder: "the context")
    run.main()
    assert capsys.readouterr().out == "the context\nclean\n"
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
        ([INIT, SAID], "Claude Code stopped before it answered", False),
        ([RESULT], "Claude Code stopped before it answered", False),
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
    assert run.check_context(tmp_path) == CONTEXT
    command, options = asked[0]
    assert command == ["claude", "-p", "/context", *OPTIONS, "--no-session-persistence"]
    assert options["cwd"] == tmp_path
    assert (options["capture_output"], options["encoding"]) == (True, "utf-8")
    assert options["env"] == run.clean_env(run.os.environ)
    Done.stdout = "### MCP Tools"
    said = "^not a clean session: no skill list to check; connected services$"
    with pytest.raises(SystemExit, match=said):
        run.check_context(tmp_path)


def test_a_result_without_text_or_cost_is_kept_as_an_empty_free_answer(monkeypatch, tmp_path):
    start = {k: v for k, v in INIT.items() if k != "written_at"}
    talk(monkeypatch, [start, {"type": "result", "subtype": "error", "session_id": "s"}])
    got = run.ask(tmp_path, "hello", 0.4)
    assert (got["answer"], got["dollars"], got["date"]) == ("", 0, "")
