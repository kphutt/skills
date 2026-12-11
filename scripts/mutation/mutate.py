"""Mutation-test the lines a branch changed in one Python file, with Cosmic Ray.

Run from anywhere inside the repo, after committing:

    python scripts/mutation/mutate.py skills/backlogs/scripts/check_backlog.py

It mutates the file as committed at HEAD, only on the lines HEAD changed since it forked
from the base (origin/main unless --base says otherwise), and runs the tests on each mutant.
The tests are `pytest -x -q <folder>`, where the folder is the file's own unless --tests
names another. A mutant counts as killed only when a test fails or collection stops.

It exits 0 only when every mutant on the changed lines was killed. It exits 1 when one
survived, timed out or broke the run, when the tests fail with no mutant, when no mutant
lands on a changed line, when the file or its tests have uncommitted changes, or when a
path holds anything but letters, digits, `_`, `.`, `/` and `-`.

It needs uv. The first run builds a virtualenv in .mutation/ from requirements.txt, every
package pinned by hash and installed from wheels only. Cosmic Ray's docs:
https://cosmic-ray.readthedocs.io/en/latest/
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path, PurePath, PureWindowsPath

HERE = Path(__file__).resolve().parent
LOCK = HERE / "requirements.txt"
VERDICT = HERE / "pytest_verdict.py"
PYTEST_ARGS = ["-x", "-q", "-p", "no:cacheprovider"]
# Cosmic Ray splits the test command with shlex and reads file names out of `git diff`,
# so a path with a space, quote or backslash would break both. Such paths are refused.
PLAIN_PATH = re.compile(r"[\w./-]+")
PYTHON = "3.13"
TIMEOUT_SECONDS = 900


def git(*args: str, cwd: Path) -> str:
    return subprocess.run(
        ["git", *args], cwd=cwd, check=True, capture_output=True, text=True
    ).stdout.strip()


def venv_bin(venv: Path, name: str) -> Path:
    folder = venv / ("Scripts" if os.name == "nt" else "bin")
    return folder / (name + (".exe" if os.name == "nt" else ""))


def ensure_venv(root: Path) -> Path:
    """Build the pinned virtualenv, or reuse it while the lock file is unchanged."""
    venv = root / ".mutation" / "venv"
    stamp = venv / "lock.sha256"
    digest = hashlib.sha256(LOCK.read_bytes()).hexdigest()
    if stamp.is_file() and stamp.read_text(encoding="utf-8") == digest:
        return venv
    subprocess.run(["uv", "venv", "--quiet", "--clear", "--python", PYTHON, str(venv)], check=True)
    python = venv_bin(venv, "python")
    install = ["uv", "pip", "install", "--quiet", "--python", str(python)]
    # --no-deps: the lock lists every package Cosmic Ray needs except yattag, which has no
    # wheel and is used only by its HTML report.
    install += ["--require-hashes", "--only-binary", ":all:", "--no-deps", "-r", str(LOCK)]
    subprocess.run(install, check=True)
    stamp.write_text(digest, encoding="utf-8")
    return venv


def config_text(module: str, tests: str, python: PurePath, verdict: PurePath, fork: str) -> str:
    """The Cosmic Ray config, as TOML. json.dumps writes valid TOML basic strings.

    Cosmic Ray splits the test command with shlex, which drops backslashes, so the
    interpreter and script paths are written with forward slashes, which Windows accepts.
    """
    args = " ".join([*PYTEST_ARGS, tests])
    command = f'"{python.as_posix()}" "{verdict.as_posix()}" {args}'
    return (
        "[cosmic-ray]\n"
        f"module-path = {json.dumps(module)}\n"
        f"timeout = {TIMEOUT_SECONDS}.0\n"
        "excluded-modules = []\n"
        f"test-command = {json.dumps(command)}\n"
        "\n[cosmic-ray.distributor]\n"
        'name = "local"\n'
        "\n[cosmic-ray.filters.git-filter]\n"
        f"branch = {json.dumps(fork)}\n"
    )


def summarize(dump: str) -> tuple[int, list[str], int]:
    """Read `cosmic-ray dump` output: (killed, problems, skipped).

    A problem is any mutant not killed: a survivor, a timeout, a worker error, or one
    never run. Each problem line names the file, line, operator and outcome, with the diff.
    Cosmic Ray records a timeout as killed with the output "timeout", so that is a problem.
    """
    killed, skipped, problems = 0, 0, []
    for line in dump.splitlines():
        if not line.strip():
            continue
        item, result = json.loads(line)
        result = result or {}
        worker, test = result.get("worker_outcome"), result.get("test_outcome")
        if worker == "skipped":
            skipped += 1
        elif worker == "normal" and test == "killed" and result.get("output") != "timeout":
            killed += 1
        else:
            m = item["mutations"][0]
            # Cosmic Ray writes the path with the platform's separator; PureWindowsPath
            # reads both kinds, so the report is the same on every platform.
            where = f"{PureWindowsPath(m['module_path']).as_posix()}:{m['start_pos'][0]}"
            outcome = f"{worker or 'not run'}/{test or '-'}"
            if result.get("output") == "timeout":
                outcome = "timeout"
            elif "not a test failure" in (result.get("output") or ""):
                outcome += " (pytest error)"
            problems.append(f"{where} {m['operator_name']} {outcome}\n{result.get('diff', '')}")
    return killed, problems, skipped


def report(dump: str, pending: int) -> int:
    """Print the outcome of a run; 0 only when every pending mutant was killed."""
    killed, problems, _ = summarize(dump)
    for problem in problems:
        print(problem)
    print(f"{killed} killed, {len(problems)} not killed")
    if not problems and killed != pending:
        print(f"{pending} mutants were pending, but only {killed} have a result")
        return 1
    return 1 if problems else 0


def baseline_passes(command: list[str], cwd: Path) -> bool:
    """Run the tests with no mutant; only a clean pass within the timeout counts."""
    try:
        return subprocess.run(command, cwd=cwd, timeout=TIMEOUT_SECONDS).returncode == 0
    except subprocess.TimeoutExpired:
        return False


def run(module: str, tests: str, base: str) -> int:
    root = Path(git("rev-parse", "--show-toplevel", cwd=Path.cwd()))
    for path in (module, tests):
        if not PLAIN_PATH.fullmatch(path):
            print(f"path has a character this command refuses: {path}")
            return 1
        if not (root / path).exists():
            print(f"no such path: {path}")
            return 1
    if git("status", "--porcelain", "--", module, tests, cwd=root):
        print(f"{module} or {tests} has uncommitted changes; commit them first")
        return 1
    fork = git("merge-base", base, "HEAD", cwd=root)
    venv = ensure_venv(root)
    python = venv_bin(venv, "python")
    cosmic_ray = str(venv_bin(venv, "cosmic-ray"))
    with tempfile.TemporaryDirectory(prefix="mutate-") as tmp:
        tree, cfg, session = Path(tmp) / "tree", Path(tmp) / "cr.toml", Path(tmp) / "s.sqlite"
        git("worktree", "add", "--quiet", "--detach", str(tree), "HEAD", cwd=root)
        try:
            cfg.write_text(config_text(module, tests, python, VERDICT, fork), "utf-8")
            steps = [
                [cosmic_ray, "init", str(cfg), str(session)],
                [str(venv_bin(venv, "cr-filter-git")), "--config", str(cfg), str(session)],
            ]
            for step in steps:
                subprocess.run(step, cwd=tree, check=True)
            dump = subprocess.run(
                [cosmic_ray, "dump", str(session)],
                cwd=tree,
                check=True,
                capture_output=True,
                text=True,
            ).stdout
            _, pending, _ = summarize(dump)
            if not pending:
                print(f"no mutant on the lines {module} changed since {base}")
                return 1
            print(f"{len(pending)} mutants on the changed lines; checking the tests pass first")
            if not baseline_passes([str(python), "-m", "pytest", *PYTEST_ARGS, tests], tree):
                print("the tests fail with no mutant")
                return 1
            subprocess.run([cosmic_ray, "exec", str(cfg), str(session)], cwd=tree, check=True)
            dump = subprocess.run(
                [cosmic_ray, "dump", str(session)],
                cwd=tree,
                check=True,
                capture_output=True,
                text=True,
            ).stdout
        finally:
            git("worktree", "remove", "--force", str(tree), cwd=root)
    return report(dump, len(pending))


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("module", help="the Python file to mutate, relative to the repo root")
    parser.add_argument("--tests", help="the test folder or file (default: the file's folder)")
    parser.add_argument("--base", default="origin/main", help="the ref to diff against")
    args = parser.parse_args(argv)
    tests = Path(args.tests).as_posix() if args.tests else Path(args.module).parent.as_posix()
    return run(Path(args.module).as_posix(), tests, args.base)


if __name__ == "__main__":
    sys.exit(main())
