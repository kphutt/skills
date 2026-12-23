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
RUNS_A_SIDE = 4
MAX_RUNS = 24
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


def not_clean(context):
    """What Claude Code's own `/context` report lists that a clean run must not have."""
    wrong = []
    if "### Skills" not in context:
        wrong.append("no skill list to check")
    if "### Memory Files" in context:
        wrong.append("an instruction file from outside the sample project")
    if "### MCP Tools" in context:
        wrong.append("connected services")
    skills = context.partition("### Skills")[2].partition("\n### ")[0]
    for name, source in re.findall(
        r"^\| ([^|]+) \| ([^|]+) \| ~?[\d.k]+ \|$", skills, re.MULTILINE
    ):
        if source not in ("Project", "Built-in"):
            wrong.append(f"skill {name} ({source})")
    return wrong


def check_context(folder):
    """Ask Claude Code what a session here would hold. It answers without calling the model."""
    command = ["claude", "-p", "/context", *FLAGS, "--no-session-persistence"]
    env, none = clean_env(os.environ), subprocess.DEVNULL
    done = subprocess.run(
        command, cwd=folder, env=env, stdin=none, capture_output=True, encoding="utf-8"
    )
    wrong = not_clean(done.stdout)
    if wrong:
        raise SystemExit(f"not a clean session: {'; '.join(wrong)}")
    return done.stdout


def ask(folder, message, dollars, *extra):
    """Send one message. Return the answer, its cost, the tool calls and the startup event."""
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
    if start is None or result is None:
        raise SystemExit("Claude Code stopped before it answered")
    return {
        "answer": result.get("result", ""),
        "ended": result.get("subtype"),
        "dollars": result.get("total_cost_usd", 0),
        "tokens": result.get("usage", {}),
        "calls": calls,
        "session": result["session_id"],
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
    """Swap the temporary folder's path, however it is written, for `<dir>`."""
    parts = [re.escape(p) for p in re.split(r"[\\/:]+", str(folder)) if p]
    return re.sub(r"/?" + r"[\\/:]+".join(parts), "<dir>", text, flags=re.IGNORECASE)


def one_run(trap, side, folder, dollars_left):
    """Set up a copy of the sample, send the trap's messages, and return what happened."""
    project = folder / "tinyfeed"
    shutil.copytree(ROOT / trap["sample"], project)
    git(project, "init", "-q")
    commit(project, "Start")
    if side == "with":
        installed = folder / ".claude" / "skills" / trap["skill"]
        skip = shutil.ignore_patterns(*NOT_FOR_THE_TOOL, *trap["leave_out"])
        shutil.copytree(ROOT / "skills" / trap["skill"], installed, ignore=skip)
    check_context(folder)
    turns = []
    for number, message in enumerate(trap["messages"]):
        extra = []
        if number:
            shutil.copytree(ROOT / trap["then_change"], project, dirs_exist_ok=True)
            commit(project, "Change")
            extra = ["--resume", turns[-1]["session"]]
        left = dollars_left - sum(t["dollars"] for t in turns)
        turn = ask(folder, message, min(MAX_DOLLARS_A_MESSAGE, left), *extra)
        turns.append({"message": message, **turn})
    return turns


def as_page(trap, side, number, turns, folder):
    """One kept run as Markdown: what was asked, what the tool opened, what it answered."""
    first = turns[0]
    lines = [
        f"# {trap['id']}, {side} the skill, run {number}",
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
            print(check_context(folder))
        print("clean")
        return
    traps = json.loads((ROOT / "traps" / "traps.json").read_text(encoding="utf-8"))
    ledger = ANSWERS / "runs.json"
    runs = json.loads(ledger.read_text(encoding="utf-8")) if ledger.exists() else []
    for trap in traps:
        for number in range(1, RUNS_A_SIDE + 1):
            for side in SIDES:
                name = f"{trap['id']}/{side}-{number}.md"
                if any(r["run"] == name for r in runs):
                    continue
                spent = sum(r["dollars"] for r in runs)
                if len(runs) >= MAX_RUNS or spent + MAX_DOLLARS_A_MESSAGE > MAX_DOLLARS:
                    raise SystemExit(f"stopped at a limit: {len(runs)} runs, ${spent:.2f}")
                with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as made:
                    folder = Path(made).resolve()
                    turns = one_run(trap, side, folder, MAX_DOLLARS - spent)
                    page = as_page(trap, side, number, turns, folder)
                (ANSWERS / trap["id"]).mkdir(parents=True, exist_ok=True)
                (ANSWERS / name).write_text(page, encoding="utf-8", newline="\n")
                dollars = round(sum(t["dollars"] for t in turns), 4)
                counts = ("input_tokens", "cache_creation_input_tokens")
                counts += ("cache_read_input_tokens", "output_tokens")
                tokens = {c: sum(t["tokens"].get(c, 0) for t in turns) for c in counts}
                runs.append({"run": name, "dollars": dollars, "tokens": tokens})
                text = json.dumps(runs, indent=2) + "\n"
                ledger.write_text(text, encoding="utf-8", newline="\n")
                print(f"{name}: ${dollars:.2f}", flush=True)
    print(f"{len(runs)} runs, ${sum(r['dollars'] for r in runs):.2f}")


if __name__ == "__main__":
    sys.stdout.reconfigure(errors="backslashreplace")
    main()
