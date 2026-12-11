"""Mutation-test the lines a branch changed in one Python file, with poodle.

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
package pinned by hash and installed from wheels only. poodle runs each mutant in its own
copy of a temporary checkout, so the working tree is never mutated. poodle's docs:
https://poodle.readthedocs.io/en/main/
"""

from __future__ import annotations

import argparse
import functools
import hashlib
import json
import os
import re
import subprocess
import sys
import tempfile
from copy import deepcopy
from pathlib import Path, PurePath, PureWindowsPath

HERE = Path(__file__).resolve().parent
LOCK = HERE / "requirements.txt"
VERDICT = HERE / "pytest_verdict.py"
PYTHON = "3.13"
PYTEST_ARGS = ["-x", "-q", "-p", "no:cacheprovider"]
# poodle splits the test command with shlex, so a path with a space, quote or backslash
# would break it. Such paths are refused.
PLAIN_PATH = re.compile(r"[\w./-]+")
HUNK = re.compile(r"^@@ -\S+ \+(\d+)(?:,(\d+))? @@", re.M)
FOUND = "Mutant Found"  # poodle's MutantTrialResult.RC_FOUND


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
    install += ["--require-hashes", "--only-binary", ":all:", "--no-deps", "-r", str(LOCK)]
    subprocess.run(install, check=True)
    stamp.write_text(digest, encoding="utf-8")
    return venv


def changed_lines(diff: str) -> set[int]:
    """The new-side line numbers of a `git diff -U0` for one file."""
    lines: set[int] = set()
    for start, count in HUNK.findall(diff):
        first = int(start)
        lines.update(range(first, first + (1 if count == "" else int(count))))
    return lines


def keep_changed(lines, config, parsed_ast, file_lines, *_, **__):
    """Every built-in poodle mutator's mutants that touch one of `lines`."""
    from poodle.mutate import builtin_mutators

    kept = []
    for cls in builtin_mutators.values():
        mutator = cls(config=config, echo=print)
        made = mutator.create_mutations(parsed_ast=deepcopy(parsed_ast), file_lines=file_lines)
        kept += [m for m in made or [] if set(lines) & set(range(m.lineno, m.end_lineno + 1))]
    return kept


def only_lines(lines: list[int]):
    """A poodle mutator for `lines`. poodle pickles it into each worker, so no closure."""
    return functools.partial(keep_changed, tuple(sorted(lines)))


def config_text(module: str, tests: str, python: PurePath, lines: set[int], out: PurePath) -> str:
    """poodle's config, a Python file it imports from the folder it runs in.

    poodle splits the test command with shlex, which drops backslashes, so the interpreter
    and script paths are written with forward slashes, which Windows also accepts.
    """
    paths = [f'"{python.as_posix()}"', f'"{VERDICT.as_posix()}"']
    command = " ".join([*paths, *PYTEST_ARGS, tests])
    return (
        "import sys\n"
        f"sys.path.insert(0, {json.dumps(HERE.as_posix())})\n"
        "from mutate import only_lines\n"
        # "." and not the file's folder: poodle runs the tests in its copy only when the
        # source folder is the folder it runs in.
        'source_folders = ["."]\n'
        f"only_files = [{json.dumps(module)}]\n"
        'skip_mutators = ["all"]\n'
        f"add_mutators = [only_lines({sorted(lines)!r})]\n"
        f'runner_opts = {{"command_line": {json.dumps(command)}}}\n'
        'reporters = ["json"]\n'
        f'reporter_opts = {{"json_report_file": {json.dumps(out.as_posix())}, '
        '"json_report_found": True, "json_report_not_found": True}\n'
    )


def report(results: dict) -> int:
    """Print poodle's JSON results; 0 only when a test killed every mutant."""
    trials = results.get("mutant_trials") or []
    expected = (results.get("summary") or {}).get("trials")
    problems = []
    for trial in trials:
        mutant, result = trial["mutant"], trial["result"]
        if result.get("found") and result.get("reason_code") == FOUND:
            continue
        # poodle writes the path with the platform's separator; PureWindowsPath reads both.
        where = f"{PureWindowsPath(mutant['source_file']).as_posix()}:{mutant['lineno']}"
        diff = mutant.get("unified_diff") or ""
        problems.append(f"{where} {mutant['mutator_name']} {result.get('reason_code')}\n{diff}")
    for problem in problems:
        print(problem)
    print(f"{len(trials) - len(problems)} killed, {len(problems)} not killed")
    if not trials or expected != len(trials):
        print(f"poodle counted {expected} mutants but reported {len(trials)}")
        return 1
    return 1 if problems else 0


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
    lines = changed_lines(git("diff", "-U0", fork, "HEAD", "--", module, cwd=root))
    if not lines:
        print(f"{module} has no line changed since {base}")
        return 1
    print(f"mutating lines {sorted(lines)} of {module}")
    venv = ensure_venv(root)
    with tempfile.TemporaryDirectory(prefix="mutate-") as tmp:
        tree, out = Path(tmp) / "tree", Path(tmp) / "poodle.json"
        git("worktree", "add", "--quiet", "--detach", str(tree), "HEAD", cwd=root)
        try:
            config = config_text(module, tests, venv_bin(venv, "python"), lines, out)
            (tree / "poodle_config.py").write_text(config, encoding="utf-8")
            code = subprocess.run([str(venv_bin(venv, "poodle"))], cwd=tree).returncode
            if code == 5:  # poodle's "no mutants found"
                print(f"no mutant on the lines {module} changed since {base}")
                return 1
            if code:
                print(f"poodle exited {code}: the tests failed with no mutant, or it broke")
                return 1
            results = json.loads(out.read_text(encoding="utf-8"))
        finally:
            git("worktree", "remove", "--force", str(tree), cwd=root)
    return report(results)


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
