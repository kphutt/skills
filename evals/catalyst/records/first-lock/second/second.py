"""The same asks through a second tool, promptfoo, to see whether the tool changes the answer.

    python second/second.py <promptfoo folder> <case folder>...     each has plan.md and repo/

The promptfoo folder holds node_modules with promptfoo and @anthropic-ai/claude-agent-sdk, at the
versions in its lock file. Needs a Node that promptfoo accepts first on PATH. Answers land in
uncounted/second/<case>/. They never count toward the score.
"""

import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import cases as c  # noqa: E402
import run  # noqa: E402
from cases import SIDES  # noqa: E402
from tool.traps_run import clean_env  # noqa: E402

# Nothing is sent to promptfoo's makers, and nothing is answered from an earlier run.
QUIET = {
    "PROMPTFOO_DISABLE_TELEMETRY": "1",
    "PROMPTFOO_DISABLE_UPDATE": "1",
    "PROMPTFOO_DISABLE_SHARING": "1",
    "PROMPTFOO_DISABLE_REMOTE_GENERATION": "1",
    "PROMPTFOO_CACHE_ENABLED": "false",
}


def set_up(side, test, src, folder):
    shutil.copytree(src, folder)
    if side == "skill":
        repo = c.clone(test["project"])
        for path, to in test["files"].items():
            to = folder / ".claude" / to
            to.parent.mkdir(parents=True, exist_ok=True)
            to.write_bytes(c.git("show", f"{test['commit']}:{path}", folder=repo))


def config(test, folder):
    asks = {s: "/catalyst plan.md" if s == "skill" else run.words(s, test) for s in SIDES}
    return {
        "description": "second check",
        # promptfoo reads a prompt that starts with "/" as a file, so each ask goes in as a variable.
        "prompts": [{"label": s, "raw": "{{" + s + "}}"} for s in SIDES],
        "providers": [
            {
                "id": "anthropic:claude-agent-sdk",
                "label": s,
                "prompts": [s],
                "config": {
                    "apiKeyRequired": False,
                    "model": run.MODEL,
                    "working_dir": str(folder / s),
                    "setting_sources": ["project"],
                    "append_allowed_tools": run.TOOLS,
                    "disallowed_tools": run.WEB,
                    "max_turns": 100,
                },
            }
            for s in SIDES
        ],
        "tests": [{"vars": asks}],
        "sharing": False,
    }


def once(tool, test, src):
    folder = Path(tempfile.mkdtemp(prefix="second-"))
    try:
        for side in SIDES:
            set_up(side, test, src, folder / side)
        (folder / "c.json").write_text(json.dumps(config(test, folder)), encoding="utf-8")
        entry = tool / "node_modules" / "promptfoo" / "dist" / "src" / "entrypoint.js"
        env = {**clean_env(os.environ), **QUIET, "PROMPTFOO_CONFIG_DIR": str(folder / "home")}
        command = ["node", str(entry), "eval", "-c", str(folder / "c.json"), "-o", str(folder / "o.json")]
        done = subprocess.run(
            [*command, "--no-cache", "--no-share", "-j", "1"],
            cwd=tool,
            env=env,
            stdin=subprocess.DEVNULL,
            capture_output=True,
            encoding="utf-8",
        )
        if not (folder / "o.json").exists():
            raise SystemExit(f"promptfoo left no result: {(done.stderr or done.stdout)[-800:]}")
        for r in json.loads((folder / "o.json").read_text(encoding="utf-8"))["results"]["results"]:
            side, said = r["provider"]["label"], r["response"]
            got = {"answer": said.get("output"), "fault": said.get("error"), "dollars": r.get("cost")}
            run.keep(got, f"{side}.1.json", run.HERE / "uncounted" / "second" / src.name)
            print(src.name, side, got["fault"] or "ok", got["dollars"], flush=True)
    finally:
        shutil.rmtree(folder, ignore_errors=True)


if __name__ == "__main__":
    test = json.loads((run.HERE / "test.json").read_text(encoding="utf-8"))
    for case in sys.argv[2:]:
        once(Path(sys.argv[1]).resolve(), test, Path(case).resolve())
