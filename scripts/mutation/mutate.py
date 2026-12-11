"""Mutation-test the lines a branch changed in one Python file, with Cosmic Ray.

Run from anywhere inside the repo, after committing:

    python scripts/mutation/mutate.py skills/backlogs/scripts/check_backlog.py

It mutates the file as committed at HEAD, only on the lines that differ from the base
(origin/main unless --base says otherwise), and runs the tests on each mutant. The tests are
`pytest -x -q <folder>`, where the folder is the file's own unless --tests names another.

It exits 0 only when every mutant on the changed lines was killed. It exits 1 when one
survived, timed out or broke the run, when the tests fail with no mutant, when no mutant
lands on a changed line, or when the file or its tests have uncommitted changes.

It needs uv. The first run builds a virtualenv in .mutation/ from requirements.txt, every
package pinned by hash and installed from wheels only. Cosmic Ray's docs:
https://cosmic-ray.readthedocs.io/en/latest/
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path, PurePath, PureWindowsPath

HERE = Path(__file__).resolve().parent
LOCK = HERE / "requirements.txt"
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


def config_text(module: str, tests: str, python: PurePath, base: str) -> str:
    """The Cosmic Ray config, as TOML. json.dumps writes valid TOML basic strings.

    Cosmic Ray splits the test command with shlex, which drops backslashes, so the
    interpreter path is written with forward slashes, which Windows also accepts.
    """
    command = f'"{python.as_posix()}" -m pytest -x -q -p no:cacheprovider {tests}'
    return (
        "[cosmic-ray]\n"
        f"module-path = {json.dumps(module)}\n"
        f"timeout = {TIMEOUT_SECONDS}.0\n"
        "excluded-modules = []\n"
        f"test-command = {json.dumps(command)}\n"
        "\n[cosmic-ray.distributor]\n"
        'name = "local"\n'
        "\n[cosmic-ray.filters.git-filter]\n"
        f"branch = {json.dumps(base)}\n"
    )


def summarize(dump: str) -> tuple[int, list[str], int]:
    """Read `cosmic-ray dump` output: (killed, problems, skipped).

    A problem is any mutant not killed: a survivor, a timeout, a worker error, or one
    never run. Each problem line names the file, line, operator and outcome, with the diff.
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
        elif worker == "normal" and test == "killed":
            killed += 1
        else:
            m = item["mutations"][0]
            # Cosmic Ray writes the path with the platform's separator; PureWindowsPath
            # reads both kinds, so the report is the same on every platform.
            where = f"{PureWindowsPath(m['module_path']).as_posix()}:{m['start_pos'][0]}"
            outcome = f"{worker or 'not run'}/{test or '-'}"
            problems.append(f"{where} {m['operator_name']} {outcome}\n{result.get('diff', '')}")
    return killed, problems, skipped


def run(module: str, tests: str, base: str) -> int:
    root = Path(git("rev-parse", "--show-toplevel", cwd=Path.cwd()))
    for path in (module, tests):
        if not (root / path).exists():
            print(f"no such path: {path}")
            return 1
    if git("status", "--porcelain", "--", module, tests, cwd=root):
        print(f"{module} or {tests} has uncommitted changes; commit them first")
        return 1
    venv = ensure_venv(root)
    cosmic_ray = str(venv_bin(venv, "cosmic-ray"))
    with tempfile.TemporaryDirectory(prefix="mutate-") as tmp:
        tree, cfg, session = Path(tmp) / "tree", Path(tmp) / "cr.toml", Path(tmp) / "s.sqlite"
        git("worktree", "add", "--quiet", "--detach", str(tree), "HEAD", cwd=root)
        try:
            cfg.write_text(config_text(module, tests, venv_bin(venv, "python"), base), "utf-8")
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
            if subprocess.run([cosmic_ray, "baseline", str(cfg)], cwd=tree).returncode:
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
    killed, problems, _ = summarize(dump)
    for problem in problems:
        print(problem)
    print(f"{killed} killed, {len(problems)} not killed")
    return 1 if problems else 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("module", help="the Python file to mutate, relative to the repo root")
    parser.add_argument("--tests", help="the test folder or file (default: the file's folder)")
    parser.add_argument("--base", default="origin/main", help="the ref to diff against")
    args = parser.parse_args(argv)
    tests = args.tests or Path(args.module).parent.as_posix()
    return run(Path(args.module).as_posix(), tests, args.base)


if __name__ == "__main__":
    sys.exit(main())
