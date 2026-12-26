"""One message to Claude Code in a clean session: none of this PC's settings, skills, memory or keys."""

import json
import os
import shutil
import subprocess
import tempfile
import uuid
from pathlib import Path

from . import traps_run as t

LONGEST = 1800  # seconds one reply may take


def ask(folder, message, model, tools="", dollars=4.0):
    """The answer, or a `fault` if there was no fair one. A run at the cost limit is a fault too."""
    command = [
        os.environ.get("SKILL_TEST_CLAUDE", "claude"),
        "-p",
        message,
        "--model",
        model,
        "--setting-sources",
        "project",
    ]
    command += ["--strict-mcp-config", "--settings", json.dumps(t.SETTINGS), "--tools", tools]
    command += ["--allowedTools", *tools.split(",")] if tools else []
    command += ["--output-format", "stream-json", "--verbose", "--no-session-persistence"]
    command += ["--max-budget-usd", f"{dollars:.2f}"]
    env = {**t.clean_env(os.environ), "DISABLE_AUTOUPDATER": "1"}
    try:
        done = finish(command, LONGEST, cwd=folder, env=env, stdin=subprocess.DEVNULL)
    except subprocess.TimeoutExpired:
        return {"answer": "", "fault": f"no reply in {LONGEST} seconds"}
    events = [json.loads(line) for line in done.stdout.splitlines() if line.startswith("{")]
    return read(events, model)


def finish(command, seconds, **how):
    """Like `subprocess.run`, but a command that hangs is ended, with every program it started."""
    pipes = {"stdout": subprocess.PIPE, "stderr": subprocess.PIPE, "encoding": "utf-8"}
    said = how.pop("input", None)
    if said is not None:
        how["stdin"] = subprocess.PIPE
    with subprocess.Popen(command, **pipes, **how) as made:
        try:
            out, err = made.communicate(said, timeout=seconds)
        except subprocess.TimeoutExpired:
            if os.name == "nt":  # ending only the first program would leave its children holding the pipes
                subprocess.run(["taskkill", "/T", "/F", "/PID", str(made.pid)], capture_output=True)
            made.kill()
            made.communicate()
            raise
    return subprocess.CompletedProcess(command, made.returncode, out, err)


def own_folder(prefix):
    """A new empty temp folder with the usual rights. Python's own `mkdtemp` shuts everyone else out of it on
    Windows, and Codex's sandbox counts as someone else: it could not open one file there."""
    folder = Path(tempfile.gettempdir()) / f"{prefix}{uuid.uuid4().hex}"
    folder.mkdir()
    return folder


def works(model, how=None):
    """Can this model be reached right now, and open a file? Asked after a fault, to tell a stuck case
    from a bad hour."""
    folder = own_folder("works-")
    try:
        (folder / "note.txt").write_text("The word is plover.", encoding="utf-8")
        got = (how or ask)(folder, "Open note.txt. Reply with only the word it gives.", model, "Read")
        return not got["fault"] and "plover" in got["answer"].lower()
    except (Exception, SystemExit):
        return False
    finally:
        shutil.rmtree(folder, ignore_errors=True)


def parts(e):
    """What a message is made of. Some events, such as a refused tool call, hold plain text there instead."""
    message = e.get("message")
    content = message.get("content") if isinstance(message, dict) else None
    return content if isinstance(content, list) else []


def read(events, model):
    start = next((e for e in events if e.get("subtype") == "init"), None)
    if start is None:
        raise SystemExit("Claude Code did not start")
    t.MODEL = model
    wrong = t.not_isolated(start)
    if any(str(e.get("subtype", "")).startswith("hook") for e in events):
        wrong.append("a hook ran")
    if wrong:
        raise SystemExit(f"not a clean session: {'; '.join(wrong)}")
    result = next((e for e in reversed(events) if e.get("type") == "result"), {})
    # Helpers' messages are in the stream too, so this also catches a helper on another model.
    said = [e.get("message") for e in events if e.get("type") == "assistant"]
    models = sorted({str(m.get("model")) if isinstance(m, dict) else "no model" for m in said})
    answer = (result.get("result") or "").strip()
    fault = None
    if result.get("subtype") != "success" or result.get("is_error"):
        fault = f"ended with {result.get('subtype', 'no result')}: {answer[:200]}"
    elif not answer:
        fault = "an empty answer"
    elif models != [model]:
        fault = f"answered by {models}, not {model}"
    used = result.get("modelUsage") or {}
    kinds = ("inputTokens", "outputTokens", "cacheReadInputTokens", "cacheCreationInputTokens")
    return {
        "answer": answer,
        "fault": fault,
        "calls": [
            part.get("input")
            for e in events
            for part in parts(e)
            if isinstance(part, dict) and part.get("type") == "tool_use"
        ],
        "back": [
            part
            for e in events
            for part in parts(e)
            if isinstance(part, dict) and part.get("type") == "tool_result"
        ],
        "models": models,
        "tokens": sum(u.get(k, 0) for u in used.values() for k in kinds),
        "dollars": result.get("total_cost_usd"),
        "seconds": round(result.get("duration_ms", 0) / 1000),
        "version": start.get("claude_code_version"),
    }
