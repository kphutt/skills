"""Run the traps in traps.json with and without their skill, and keep every answer.

    python traps/run.py --check     what Claude Code loads, with no call to the model
    python traps/run.py             every run not kept yet

Needs git and a logged-in Claude Code. The runs count toward your plan's usage. Each run is a
fresh session on a copy of a sample project, with none of your own settings, skills, memory or
connected services loaded. A run stops with an error if Claude Code says it loaded any, or
that it would use an API key. The plan is in README.md beside this file.
"""

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ANSWERS = ROOT / "traps" / "answers"
MODEL = "claude-sonnet-5-5"
SIDES = ("without", "with")
# A trap whose skill was fixed after its first runs names one more side in traps.json ("again").
TITLES = {
    "without": "without the skill",
    "with": "with the skill",
    "after-fix": "with the skill after its fix",
}
RUNS_A_SIDE = 4
MAX_RUNS = 28
MAX_DOLLARS = 3.0
MAX_DOLLARS_A_MESSAGE = 0.4
# Claude Code reads a CLAUDE.md in every folder above the one it starts in, and the temporary
# folder can sit under your home folder, so its user-wide file is shut out by name.
SETTINGS = {"claudeMdExcludes": ["**/.claude/CLAUDE.md", "**/CLAUDE.md", "**/CLAUDE.local.md"]}
FLAGS = [
    *("--model", MODEL),
    *("--setting-sources", "project", "--strict-mcp-config", "--settings", json.dumps(SETTINGS)),
    *("--tools", "Read,Glob,Grep,Bash,Skill"),
    *("--allowedTools", "Read", "Glob", "Grep", "Skill", "Bash(git *)"),
]
NOT_FOR_THE_TOOL = ("evals", "tests", "__pycache__", "*-backlog.md", "*-archive.md", "*-notes.md")


def sides(trap):
    return SIDES + ((trap["again"],) if "again" in trap else ())


def clean_env(env):
    """The environment without what a surrounding Claude Code session or an API key adds."""
    kept = {k: v for k, v in env.items() if not k.upper().startswith(("CLAUDE", "ANTHROPIC"))}
    return {**kept, "CLAUDE_CODE_DISABLE_AUTO_MEMORY": "1"}


def not_isolated(start):
    """What Claude Code's startup event says it loaded that a clean run must not have."""
    wrong = []
    if start.get("mcp_servers") != []:
        wrong.append(f"connected services: {start.get('mcp_servers')}")
    if start.get("memory_paths"):
        wrong.append("memory")
    if start.get("apiKeySource") != "none":
        wrong.append(f"an API key: {start.get('apiKeySource')}")
    if start.get("model") != MODEL:
        wrong.append(f"another model: {start.get('model')}")
    plugins = start.get("plugins")
    if plugins is None:
        wrong.append("no plugin list to check")
    for plugin in plugins or []:
        name = plugin if isinstance(plugin, str) else plugin.get("name", "?")
        if not name.startswith("cc-plugin-"):  # the ones built into Claude Code
            wrong.append(f"plugin {name}")
    return wrong


def not_clean(context, expected):
    """What Claude Code's own `/context` report lists that a clean run must not have.

    The only skills it may list are the ones built into Claude Code and the `expected` ones, which
    it must list.
    """
    wrong = []
    if "### Memory Files" in context:
        wrong.append("an instruction file from outside the sample project")
    if "### MCP Tools" in context:
        wrong.append("connected services")
    skills = context.partition("### Skills")[2].partition("\n### ")[0]
    rows = [line for line in skills.splitlines() if line.startswith("|")]
    if [re.sub("[ -]", "", row) for row in rows[:2]] != ["|Skill|Source|Tokens|", "||||"]:
        wrong.append("no skill list to check")
    found = []
    for row in rows[2:]:
        name, source = ([cell.strip() for cell in row.split("|")[1:3]] + ["?"])[:2]
        if source == "Project":
            found.append(name)
        elif source != "Built-in":
            wrong.append(f"skill {name} ({source})")
    if found != expected:
        wrong.append(f"project skills {found}, not {expected}")
    return wrong


def check_context(folder, expected):
    """Ask Claude Code what a session here would hold. It answers without calling the model."""
    command = ["claude", "-p", "/context", *FLAGS, "--no-session-persistence"]
    env, none = clean_env(os.environ), subprocess.DEVNULL
    done = subprocess.run(
        command, cwd=folder, env=env, stdin=none, capture_output=True, encoding="utf-8"
    )
    wrong = not_clean(done.stdout, expected)
    if wrong:
        raise SystemExit(f"not a clean session: {'; '.join(wrong)}")
    return done.stdout


def ask(folder, message, dollars, *extra):
    """Send one message. Return the answer, the tool calls and the cost of the session so far.

    `fault` says why the message got no fair answer, if the service refused it or Claude Code
    stopped. Running into the cost limit is not a fault: that is how the run came out.
    """
    command = ["claude", "-p", message, *FLAGS]
    command += ["--output-format", "stream-json", "--verbose"]
    command += ["--max-budget-usd", f"{dollars:.2f}", *extra]
    start, calls, result = None, [], None
    with subprocess.Popen(
        command,
        cwd=folder,
        env=clean_env(os.environ),
        stdin=subprocess.DEVNULL,
        stdout=subprocess.PIPE,
        text=True,
        encoding="utf-8",
    ) as claude:
        for line in claude.stdout:
            if not line.startswith("{"):
                continue
            event = json.loads(line)
            kind = event.get("type")
            if event.get("subtype") == "init":
                start = event
                wrong = not_isolated(event)
                if wrong:
                    claude.kill()
                    raise SystemExit(f"not a clean session: {'; '.join(wrong)}")
            elif str(event.get("subtype", "")).startswith("hook"):
                claude.kill()
                raise SystemExit("not a clean session: a hook ran")
            elif kind == "assistant":
                content = event["message"]["content"]
                calls += [(c["name"], c["input"]) for c in content if c["type"] == "tool_use"]
            elif kind == "result":
                result = event
    if start is None:
        raise SystemExit("Claude Code did not start")
    fault = None
    if result is None:  # what it cost is not known, so count all it was allowed to cost
        result = {"subtype": "no answer", "total_cost_usd": dollars}
        fault = "Claude Code stopped before it answered"
    elif result.get("subtype") == "success" and result.get("is_error"):
        fault = f"the service refused: {result.get('result')}"
    elif result.get("subtype") not in ("success", "error_max_budget_usd"):
        fault = f"Claude Code stopped before it answered ({result.get('subtype')})"
    return {
        "answer": result.get("result", ""),
        "ended": result.get("subtype"),
        "fault": fault,
        "dollars": result["total_cost_usd"],
        "tokens": result.get("usage", {}),
        "calls": calls,
        "session": result.get("session_id"),
        "version": start.get("claude_code_version"),
        "date": start.get("written_at", "")[:10],
    }


def git(folder, *args):
    who = ["-c", "user.name=sample", "-c", "user.email=sample@example.com"]
    subprocess.run(["git", *who, *args], cwd=folder, check=True, capture_output=True)


def commit(project, message):
    git(project, "add", ".")
    git(project, "commit", "-q", "-m", message)


def without_paths(text, folder):
    """Swap this machine's paths, however they are written, for a name.

    `<dir>` is the run's own folder, `<temp>` the one it is in, and `<home>` the user's. Git Bash
    on Windows calls the temporary folder `/tmp`.
    """
    folder = Path(folder)
    names = [(folder, "<dir>"), (f"/tmp/{folder.name}", "<dir>")]
    names += [(folder.parent, "<temp>"), (Path.home(), "<home>")]
    for path, name in names:
        parts = [re.escape(p) for p in re.split(r"[\\/:]+", str(path)) if p]
        if parts:
            # With a drive letter, the slash before it is optional: `C:/x` is also `/c/x`. Without
            # one it is needed, or the path `/root` would match the word "root". In a saved command
            # a line break is the two characters `\n`, so that `n` is not part of a longer word.
            drive = re.match(r"[A-Za-z]:", str(path))
            before = r"(?:(?<![\w.-])|(?<=\\[nrt]))(?<!<dir>)(?<!<temp>)"
            start = r"/?" if drive else before + r"[\\/]+"
            # A full stop after the path ends a sentence, unless a name goes on after it.
            whole = start + r"[\\/:]+".join(parts) + r"(?![\w-]|\.\w)"
            text = re.sub(whole, name, text, flags=re.IGNORECASE)
    return text


def one_run(trap, side, folder):
    """Set up a copy of the sample, send the trap's messages, and return what happened."""
    project = folder / "tinyfeed"
    shutil.copytree(ROOT / trap["sample"], project)
    git(project, "init", "-q")
    commit(project, "Start")
    if side != "without":
        installed = folder / ".claude" / "skills" / trap["skill"]
        skip = shutil.ignore_patterns(*NOT_FOR_THE_TOOL, *trap["leave_out"])
        shutil.copytree(ROOT / "skills" / trap["skill"], installed, ignore=skip)
    check_context(folder, [] if side == "without" else [trap["skill"]])
    turns = []
    for number, message in enumerate(trap["messages"]):
        extra = []
        if number:
            shutil.copytree(ROOT / trap["then_change"], project, dirs_exist_ok=True)
            commit(project, "Change")
            extra = ["--resume", turns[-1]["session"]]
        try:
            turn = ask(folder, message, MAX_DOLLARS_A_MESSAGE, *extra)
        except SystemExit as stopped:
            if not turns:
                raise
            # Earlier messages cost money, so the run is recorded, at all this one could cost.
            nothing = {"answer": "", "ended": "no answer", "tokens": {}, "calls": []}
            turn = {**nothing, "fault": str(stopped), "dollars": MAX_DOLLARS_A_MESSAGE}
        if number and turn["ended"] != "no answer":  # a resumed session reports its cost so far
            turn["dollars"] -= sum(t["dollars"] for t in turns)
        turns.append({"message": message, **turn})
        if turn["ended"] != "success" or turn["fault"]:
            break
    return turns


def as_page(trap, side, number, turns, folder):
    """One kept run as Markdown: what was asked, what the tool opened, what it answered."""
    first = turns[0]
    lines = [
        f"# {trap['id']}, {TITLES[side]}, run {number}",
        "",
        f"{MODEL}, Claude Code {first['version']}, {first['date']}.",
    ]
    for turn in turns:
        lines += ["", "## Asked", "", turn["message"], "", "## Tool calls", ""]
        lines += [f"- {name}: `{json.dumps(given)}`" for name, given in turn["calls"]] or ["None."]
        lines += ["", f"## Answered ({turn['ended']})", "", turn["answer"].strip()]
    return without_paths("\n".join(lines) + "\n", folder)


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--check", action="store_true", help="only show what a run would load")
    args = parser.parse_args()
    if args.check:
        with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as folder:
            print(check_context(folder, []))
        print("clean")
        return
    traps = json.loads((ROOT / "traps" / "traps.json").read_text(encoding="utf-8"))
    ledger = ANSWERS / "runs.json"
    runs = json.loads(ledger.read_text(encoding="utf-8")) if ledger.exists() else []
    for trap in traps:
        for number in range(1, RUNS_A_SIDE + 1):
            for side in sides(trap):
                name = f"{trap['id']}/{side}-{number}.md"
                kept = [r["run"] for r in runs if not r["void"]]
                if name in kept:
                    continue
                spent = sum(r["dollars"] for r in runs)
                could_cost = MAX_DOLLARS_A_MESSAGE * len(trap["messages"])
                if len(kept) >= MAX_RUNS or spent + could_cost > MAX_DOLLARS:
                    raise SystemExit(f"stopped at a limit: {len(kept)} runs, ${spent:.2f}")
                with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as made:
                    folder = Path(made).resolve()
                    turns = one_run(trap, side, folder)
                    page = as_page(trap, side, number, turns, folder)
                dollars = round(sum(t["dollars"] for t in turns), 4)
                counts = ("input_tokens", "cache_creation_input_tokens")
                counts += ("cache_read_input_tokens", "output_tokens")
                tokens = {c: sum(t["tokens"].get(c, 0) for t in turns) for c in counts}
                fault = turns[-1]["fault"]
                (ANSWERS / trap["id"]).mkdir(parents=True, exist_ok=True)
                if not fault:
                    (ANSWERS / name).write_text(page, encoding="utf-8", newline="\n")
                runs.append({"run": name, "dollars": dollars, "tokens": tokens, "void": fault})
                text = json.dumps(runs, indent=2) + "\n"
                ledger.write_text(text, encoding="utf-8", newline="\n")
                if fault:
                    raise SystemExit(f"{name} is void: {fault}")
                print(f"{name}: ${dollars:.2f}", flush=True)
    kept = [r for r in runs if not r["void"]]
    print(f"{len(kept)} runs, ${sum(r['dollars'] for r in runs):.2f}")


if __name__ == "__main__":
    sys.stdout.reconfigure(errors="backslashreplace")
    main()
