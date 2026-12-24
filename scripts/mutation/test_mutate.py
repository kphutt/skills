"""Tests for mutate.py and pytest_verdict.py. Run: python -m pytest scripts/mutation"""

import hashlib
import importlib.util
import io
import json
import os
import pickle
import re
import runpy
import shlex
import shutil
import subprocess
import sys
import threading
import time
import types
from pathlib import Path, PureWindowsPath

import pytest


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module  # pickle finds functions through sys.modules
    spec.loader.exec_module(module)
    return module


mutate = load("mutate", Path(__file__).with_name("mutate.py"))
pytest_verdict = load("pytest_verdict", mutate.VERDICT)


@pytest.fixture(autouse=True)
def fake_wcmatch(monkeypatch):
    """The config imports wcmatch, which only the command's own virtualenv holds."""
    fake = types.ModuleType("wcmatch")
    fake.glob = types.SimpleNamespace(GLOBSTAR=1, NODIR=2, DOTGLOB=4, FOLLOW=8)
    monkeypatch.setitem(sys.modules, "wcmatch", fake)


def trial(line, found, code, path="a\\b.py"):
    mutant = {"source_file": path, "lineno": line, "end_lineno": line, "mutator_name": "String"}
    mutant["unified_diff"] = "-x"
    return {"mutant": mutant, "result": {"found": found, "reason_code": code}}


def report(data, lines=(1, 2, 7)):
    return mutate.report(data, "a/b.py", set(lines))


def results(*trials, count=None):
    return {
        "mutant_trials": list(trials),
        "summary": {"trials": len(trials) if count is None else count},
    }


KILLED = (True, mutate.FOUND)


def test_report_passes_only_when_a_test_killed_every_mutant(capsys):
    assert report(results(trial(1, *KILLED), trial(2, *KILLED))) == 0
    assert "2 killed, 0 not killed" in capsys.readouterr().out


@pytest.mark.parametrize(
    ("found", "code"),
    [
        (False, "Mutant Not Found"),
        (False, "Trial Exceeded Timeout"),
        (True, "Other, See Description"),  # pytest_verdict's exit 3: not a test failure
        (False, "Testing Incomplete"),
    ],
)
def test_report_fails_on_any_mutant_a_test_did_not_kill(found, code, capsys):
    assert report(results(trial(1, *KILLED), trial(7, found, code))) == 1
    out = capsys.readouterr().out
    assert f"a/b.py:7 String {code}\n-x" in out
    assert "1 killed, 1 not killed" in out


@pytest.mark.parametrize(
    "data",
    [
        results(),
        results(trial(1, *KILLED), count=2),
        {},
        results(trial(1, *KILLED, path="x\\a\\b.py")),  # another file with the same ending
        results(trial(5, *KILLED)),  # on no changed line
    ],
)
def test_report_fails_when_mutants_are_missing(data):
    assert report(data) == 1


@pytest.mark.parametrize(
    ("diff", "lines"),
    [
        ("@@ -3 +3 @@ x\n-a\n+b\n", {3}),
        ("@@ -1,0 +2,3 @@\n+a\n+b\n+c\n@@ -9 +12,2 @@\n", {2, 3, 4, 12, 13}),
        ("@@ -5,2 +4,0 @@\n-a\n-b\n", set()),
        ("", set()),
    ],
)
def test_changed_lines_reads_the_new_side_of_each_hunk(diff, lines):
    assert mutate.changed_lines(diff) == lines


def test_only_lines_keeps_mutants_that_touch_a_changed_line(monkeypatch):
    def made(lineno, end):
        return types.SimpleNamespace(lineno=lineno, end_lineno=end)

    class Fake:
        def __init__(self, config, echo):
            pass

        def create_mutations(self, parsed_ast, file_lines):
            return [made(1, 1), made(3, 5), made(6, 6), made(9, 9)]

    class Empty(Fake):
        def create_mutations(self, parsed_ast, file_lines):
            return None

    fake = types.ModuleType("poodle.mutate")
    fake.builtin_mutators = {"F": Fake, "E": Empty}
    monkeypatch.setitem(sys.modules, "poodle.mutate", fake)
    kept = mutate.only_lines([4, 6])(config=None, parsed_ast=None, file_lines=[])
    assert [(m.lineno, m.end_lineno) for m in kept] == [(3, 5), (6, 6)]


def test_only_lines_survives_the_pickle_poodle_sends_to_each_worker():
    mutator = pickle.loads(pickle.dumps(mutate.only_lines([5, 3])))
    assert mutator.func is mutate.keep_changed
    assert mutator.args == ((3, 5),)


def test_config_text_is_a_config_poodle_reads(tmp_path):
    python = PureWindowsPath("C:\\venv\\Scripts\\python.exe")
    out = PureWindowsPath("C:\\my tmp\\p.json")
    own = PureWindowsPath("C:\\own")
    text = mutate.config_text("s/x.py", "s/t", python, {5, 3}, out, own, "s")
    namespace = {}
    exec(compile(text, "poodle_config.py", "exec"), namespace)
    assert namespace["config_file"] == "C:/own/empty.toml"
    assert namespace["work_folder"] == "C:/own/work"
    assert namespace["runner"] == "command_line"
    assert namespace["max_workers"] == mutate.WORKERS
    assert namespace["source_folders"] == ["."]
    assert namespace["file_copy_flags"] == 1 | 2 | 4
    assert namespace["file_copy_filters"] == [".git", "__pycache__/**"]
    assert namespace["only_files"] == ["s/x.py"]
    assert namespace["skip_mutators"] == ["all"]
    assert len(namespace["add_mutators"]) == 1
    assert "only_lines([3, 5])" in text
    assert shlex.split(namespace["runner_opts"]["command_line"]) == [
        "C:/venv/Scripts/python.exe",
        "-I",
        mutate.VERDICT.as_posix(),
        *mutate.PYTEST_ARGS,
        "s/t",
    ]
    assert namespace["runner_opts"]["command_line_env"] == {
        "MUTATE_MODULE": "s/x.py",
        "MUTATE_IMPORT_ROOT": "s",
    }
    assert set(namespace["runner_opts"]) == {"command_line", "command_line_env"}
    assert namespace["reporters"] == ["json"]
    assert namespace["reporter_opts"] == {
        "json_report_file": "C:/my tmp/p.json",
        "json_report_found": True,
        "json_report_not_found": True,
    }


@pytest.mark.parametrize(("code", "status"), [(0, 0), (1, 1), (2, 1), (3, 3), (4, 3), (5, 3)])
def test_verdict_counts_only_a_failing_or_stopped_test_run_as_caught(code, status, capsys):
    assert pytest_verdict.verdict(code) == status
    assert (pytest_verdict.NOT_CAUGHT in capsys.readouterr().out) == (code > 2)


def test_verdict_script_runs_as_a_command(tmp_path):
    command = [sys.executable, "-I", str(mutate.VERDICT), "-q", "-p", "no:cacheprovider", "."]
    env = {**os.environ, "MUTATE_MODULE": "m.py", "MUTATE_IMPORT_ROOT": "."}

    def status():
        return subprocess.run(command, cwd=tmp_path, env=env, capture_output=True).returncode

    assert status() == 3
    (tmp_path / "test_ok.py").write_text("def test_ok():\n    assert True\n", "utf-8")
    assert status() == 0
    (tmp_path / "test_bad.py").write_text("def test_bad():\n    assert False\n", "utf-8")
    assert status() == 1


def test_verdict_script_fails_when_the_tests_load_the_file_from_outside_its_copy(tmp_path):
    """An editable install points at the working tree; its unmutated file must not pass."""
    tree, copy = tmp_path / "tree", tmp_path / "copy"
    for folder in (tree / "src" / "pkg", copy / "src" / "pkg", copy / "tests"):
        folder.mkdir(parents=True)
    (tree / "src" / "pkg" / "__init__.py").write_text("", "utf-8")
    (tree / "src" / "pkg" / "mod.py").write_text("X = 1\n", "utf-8")
    (copy / "src" / "pkg" / "__init__.py").write_text("", "utf-8")
    (copy / "src" / "pkg" / "mod.py").write_text("X = 2\n", "utf-8")
    test = "from pkg.mod import X\n\n\ndef test_x():\n    assert X == 1\n"
    (copy / "tests" / "test_mod.py").write_text(test, "utf-8")
    command = [sys.executable, str(mutate.VERDICT), "-q", "-p", "no:cacheprovider", "tests"]
    env = {**os.environ, "MUTATE_MODULE": "src/pkg/mod.py", "PYTHONPATH": str(tree / "src")}

    def run(root):
        done = subprocess.run(
            command,
            cwd=copy,
            env={**env, "MUTATE_IMPORT_ROOT": root},
            capture_output=True,
            text=True,
        )
        return done.returncode, done.stdout

    # The copy's folder goes first on the import path, so the test sees the mutant and fails.
    assert run("src")[0] == 1
    # With the copy's folder left out, the test imports the tree's file and passes, which
    # would hide the mutant: the verdict names the file and counts the run as not caught.
    code, out = run("tests")
    assert code == 3
    outside = str((tree / "src" / "pkg" / "mod.py").resolve())
    assert f"the tests loaded src/pkg/mod.py from outside poodle's copy: [{outside!r}]" in out


@pytest.mark.parametrize("unset", ["MUTATE_MODULE", "MUTATE_IMPORT_ROOT"])
def test_verdict_refuses_to_run_without_the_paths_it_checks(monkeypatch, capsys, unset):
    monkeypatch.setenv("MUTATE_MODULE", "m.py")
    monkeypatch.setenv("MUTATE_IMPORT_ROOT", ".")
    monkeypatch.delenv(unset)
    monkeypatch.setattr(pytest, "main", lambda args: pytest.fail("ran pytest"))
    assert pytest_verdict.main(["x"]) == 3
    assert capsys.readouterr().out == (
        "MUTATE_MODULE and MUTATE_IMPORT_ROOT must be set: not a test failure\n"
    )


def test_verdict_puts_the_import_root_in_the_copy_first(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(sys, "path", list(sys.path))
    monkeypatch.setenv("MUTATE_MODULE", "a/b/m.py")
    monkeypatch.setenv("MUTATE_IMPORT_ROOT", "a/b")
    seen = []
    monkeypatch.setattr(pytest, "main", lambda args: seen.append(sys.path[0]) or 0)
    assert pytest_verdict.main([]) == 0
    assert seen == [str(tmp_path.resolve() / "a" / "b")]


def test_loaded_outside_matches_the_whole_path_ending_and_only_outside_the_copy(
    tmp_path, monkeypatch
):
    copy = tmp_path / "copy"
    files = {
        "in": copy / "a" / "m.py",
        "out": tmp_path / "tree" / "a" / "m.py",
        "other": tmp_path / "tree" / "b" / "m.py",
        "longer": tmp_path / "tree" / "xa" / "m.py",
    }
    fakes = {name: types.SimpleNamespace(__file__=str(path)) for name, path in files.items()}
    fakes["none"] = types.SimpleNamespace(__file__=None)
    fakes["missing"] = types.SimpleNamespace()
    monkeypatch.setattr(sys, "modules", fakes)
    assert pytest_verdict.loaded_outside("a/m.py", copy.resolve()) == [str(files["out"].resolve())]


def test_loaded_outside_leaves_out_the_verdict_script_itself(tmp_path, monkeypatch):
    """When the file under test is pytest_verdict.py, the copy that runs the tests is not it."""
    own = Path(pytest_verdict.__file__)
    twin = tmp_path / "tree" / own.parent.name / own.name
    fakes = {"me": types.SimpleNamespace(__file__=str(own))}
    fakes["twin"] = types.SimpleNamespace(__file__=str(twin))
    fakes["again"] = types.SimpleNamespace(__file__=str(twin))
    monkeypatch.setattr(sys, "modules", fakes)
    module = f"{own.parent.name}/{own.name}"
    assert pytest_verdict.loaded_outside(module, (tmp_path / "copy").resolve()) == [
        str(twin.resolve())
    ]


def test_venv_bin_names_the_platform_path(monkeypatch):
    venv = Path("v")  # made before os.name is patched: Path reads it
    monkeypatch.setattr(mutate.os, "name", "nt")
    assert mutate.venv_bin(venv, "python").as_posix() == "v/Scripts/python.exe"
    monkeypatch.setattr(mutate.os, "name", "posix")
    assert mutate.venv_bin(venv, "python").as_posix() == "v/bin/python"


def test_main_refuses_a_missing_file(tmp_path, monkeypatch, capsys):
    # The repo root comes from git; poodle runs these tests in a copy that is not a checkout.
    monkeypatch.setattr(mutate, "git", lambda *args, cwd: str(tmp_path))
    (tmp_path / "s").mkdir()
    assert mutate.main(["no/such/file.py", "--tests", "s"]) == 1
    assert "no such path: no/such/file.py" in capsys.readouterr().out


@pytest.mark.parametrize("path", ["a b/x.py", 'a"b.py', "x.py;rm", "a'b.py", "a{0}.py"])
def test_main_refuses_a_path_poodle_would_misread(path, capsys):
    assert mutate.main([path, "--tests", "scripts"]) == 1
    assert "path has a character this command refuses" in capsys.readouterr().out


@pytest.mark.parametrize(
    ("line", "hides"),
    [
        ("x = 1  # nomut", True),
        ("x = 1  #nomut: start", True),
        ("x = 1  # pragma: no mutate", True),
        ("x = 1  # Pragma:  No Mutate", True),
        ("x = 1  # no mutation here", False),
        ("x = 'nomut'", False),
    ],
)
def test_no_mutate_finds_the_comments_poodle_obeys(line, hides):
    assert bool(mutate.NO_MUTATE.search(line)) == hides


@pytest.mark.parametrize(
    ("path", "unsafe"),
    [("C:/v/python.exe", False), ("/a b/python", True), ("/a{x}/python", True), ('/a"/p', True)],
)
def test_unsafe_in_command_finds_what_poodle_would_misread(path, unsafe):
    assert bool(mutate.UNSAFE_IN_COMMAND.search(path)) == unsafe


def test_main_refuses_a_tests_path_pytest_would_read_as_an_option(capsys):
    assert mutate.main(["scripts/mutation/mutate.py", "--tests=-q"]) == 1
    assert "path has a character this command refuses: -q" in capsys.readouterr().out


# ---- constants, exact messages and small branches ----

REAL_RUN = subprocess.run  # the tests below replace subprocess.run; git helpers use this one
REAL_POPEN = subprocess.Popen  # the harness below replaces Popen too; subprocess.run uses it


def test_constants_are_the_values_the_command_documents():
    assert mutate.PYTHON == "3.13"
    assert mutate.WORKERS == 4
    assert mutate.TIMEOUT_SECONDS == 3600
    assert mutate.IDENTIFIED.pattern == r"Identified (\d+) mutants"
    assert mutate.PYTEST_ARGS == ["-x", "-q", "-p", "no:cacheprovider"]
    assert mutate.FOUND == "Mutant Found"
    assert mutate.LOCK == mutate.HERE / "requirements.txt"
    assert mutate.LOCK.is_file()


def test_report_names_the_count_poodle_gave_when_it_differs(capsys):
    assert report(results(trial(1, *KILLED), count=2)) == 1
    assert "poodle counted 2 mutants but reported 1\n" in capsys.readouterr().out
    assert report({}) == 1
    assert "poodle counted None mutants but reported 0\n" in capsys.readouterr().out


def test_report_prints_an_empty_diff_for_a_mutant_without_one(capsys):
    data = results(trial(7, False, "Mutant Not Found"))
    del data["mutant_trials"][0]["mutant"]["unified_diff"]
    assert report(data) == 1
    out = capsys.readouterr().out
    assert out == "a/b.py:7 String Mutant Not Found\n\n0 killed, 1 not killed\n"


def test_report_does_not_count_a_mutant_that_ends_before_a_changed_line():
    assert report(results(trial(1, *KILLED)), lines=(2,)) == 1


def test_only_lines_drops_a_mutant_that_ends_before_a_changed_line(monkeypatch):
    class Fake:
        def __init__(self, config, echo):
            pass

        def create_mutations(self, parsed_ast, file_lines):
            return [types.SimpleNamespace(lineno=1, end_lineno=3)]

    fake = types.ModuleType("poodle.mutate")
    fake.builtin_mutators = {"F": Fake}
    monkeypatch.setitem(sys.modules, "poodle.mutate", fake)
    assert mutate.only_lines([4])(config=None, parsed_ast=None, file_lines=[]) == []


def test_config_text_puts_this_folder_first_on_the_import_path(monkeypatch):
    monkeypatch.setattr(sys, "path", list(sys.path))
    text = mutate.config_text("s/x.py", "s/t", Path("p"), {1}, Path("o.json"), Path("own"), ".")
    exec(compile(text, "poodle_config.py", "exec"), {})
    assert sys.path[0] == mutate.HERE.as_posix()


def test_git_returns_stripped_text_and_raises_when_git_fails(tmp_path, clean_git):
    git_in(tmp_path, "init", "-q", "-b", "main")
    assert mutate.git("rev-parse", "--is-inside-work-tree", cwd=tmp_path) == "true"
    with pytest.raises(subprocess.CalledProcessError):
        mutate.git("rev-parse", "no-such-ref", cwd=tmp_path)


def test_verdict_prints_the_exact_not_caught_line(capsys):
    assert pytest_verdict.NOT_CAUGHT == "not a test failure"
    assert pytest_verdict.verdict(5) == 3
    assert capsys.readouterr().out == "pytest exit 5: not a test failure\n"
    assert pytest_verdict.verdict(1) == 1
    assert capsys.readouterr().out == ""


@pytest.mark.parametrize(("code", "status"), [(1, 1), (0, 0), (5, 3)])
def test_verdict_script_hands_its_arguments_to_pytest(monkeypatch, code, status, tmp_path):
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(sys, "path", list(sys.path))
    monkeypatch.setenv("MUTATE_MODULE", "m.py")
    monkeypatch.setenv("MUTATE_IMPORT_ROOT", ".")
    seen = []
    monkeypatch.setattr(pytest, "main", lambda args: seen.append(args) or code)
    monkeypatch.setattr(sys, "argv", ["pytest_verdict.py", "-q", "x"])
    with pytest.raises(SystemExit) as stop:
        runpy.run_path(str(mutate.VERDICT), run_name="__main__")
    assert stop.value.code == status
    assert seen == [["-q", "x"]]


def test_verdict_script_does_nothing_when_imported(monkeypatch):
    monkeypatch.setattr(pytest, "main", lambda args: pytest.fail("ran on import"))
    runpy.run_path(str(mutate.VERDICT), run_name="not_main")


def test_mutate_script_exits_with_main_status(monkeypatch, capsys):
    monkeypatch.setattr(sys, "argv", ["mutate.py", "a b"])
    with pytest.raises(SystemExit) as stop:
        runpy.run_path(str(mutate.HERE / "mutate.py"), run_name="__main__")
    assert stop.value.code == 1
    assert "path has a character this command refuses: a b" in capsys.readouterr().out


def test_mutate_script_does_nothing_when_imported(monkeypatch, capsys):
    monkeypatch.setattr(sys, "argv", ["mutate.py", "a b"])
    runpy.run_path(str(mutate.HERE / "mutate.py"), run_name="not_main")
    assert capsys.readouterr().out == ""


def test_main_hands_its_arguments_to_run(monkeypatch):
    seen = []
    monkeypatch.setattr(mutate, "run", lambda *args: seen.append(args) or 7)
    assert mutate.main(["pkg/mod.py"]) == 7
    assert mutate.main(["mod.py"]) == 7
    assert mutate.main(["pkg/mod.py", "--tests", "t/u", "--base", "dev"]) == 7
    assert mutate.main(["pkg/mod.py", "--python", "v/python"]) == 7
    assert mutate.main(["pkg/mod.py", "--timeout", "1"]) == 7
    assert seen == [
        ("pkg/mod.py", "pkg", "origin/main", None, 3600),
        ("mod.py", ".", "origin/main", None, 3600),
        ("pkg/mod.py", "t/u", "dev", None, 3600),
        ("pkg/mod.py", "pkg", "origin/main", "v/python", 3600),
        ("pkg/mod.py", "pkg", "origin/main", None, 1),
    ]


@pytest.mark.parametrize("value", ["0", "-5", "1.5", "soon", ""])
def test_main_refuses_a_timeout_that_is_not_a_whole_number_of_seconds(value, monkeypatch, capsys):
    monkeypatch.setattr(mutate, "run", lambda *args: pytest.fail("ran"))
    with pytest.raises(SystemExit) as stop:
        mutate.main(["pkg/mod.py", f"--timeout={value}"])
    assert stop.value.code == 2
    assert "argument --timeout: " in capsys.readouterr().err


def test_timeout_seconds_names_the_value_it_refuses():
    assert mutate.timeout_seconds("1") == 1
    assert mutate.timeout_seconds("7200") == 7200
    with pytest.raises(mutate.argparse.ArgumentTypeError) as refused:
        mutate.timeout_seconds("0")
    assert str(refused.value) == "not a whole number of seconds above 0: 0"


def test_main_reads_sys_argv_when_given_no_arguments(monkeypatch):
    seen = []
    monkeypatch.setattr(mutate, "run", lambda *args: seen.append(args) or 0)
    monkeypatch.setattr(sys, "argv", ["mutate.py", "pkg/mod.py", "--base", "x"])
    assert mutate.main() == 0
    assert seen == [("pkg/mod.py", "pkg", "x", None, 3600)]


def test_main_help_describes_the_command_and_each_argument(monkeypatch, capsys):
    monkeypatch.setenv("COLUMNS", "500")
    with pytest.raises(SystemExit) as stop:
        mutate.main(["--help"])
    assert stop.value.code == 0
    out = " ".join(capsys.readouterr().out.split())
    assert "Mutation-test the lines a branch changed in one Python file, with poodle." in out
    assert "poodle.readthedocs.io" not in out
    assert out.endswith(
        "module the Python file to mutate, relative to the repo root "
        "options: -h, --help show this help message and exit "
        "--tests TESTS the test folder or file (default: the file's folder) "
        "--base BASE the ref to diff against "
        "--python PYTHON the interpreter to run the tests with (default: the command's own) "
        "--timeout TIMEOUT stop poodle after this many seconds (default: 3600)"
    )
    assert "the ref to diff against" in out


# ---- ensure_venv ----


@pytest.fixture
def uv(monkeypatch, tmp_path):
    lock = tmp_path / "requirements.txt"
    lock.write_bytes(b"pkg==1 --hash=sha256:ab\n")
    monkeypatch.setattr(mutate, "LOCK", lock)
    calls = []

    def fake(cmd, **kwargs):
        calls.append((cmd, kwargs))
        if cmd[1] == "venv":
            Path(cmd[-1]).mkdir(parents=True, exist_ok=True)

    monkeypatch.setattr(mutate.subprocess, "run", fake)
    root = tmp_path / "root"
    venv = root / ".mutation" / "venv"
    return types.SimpleNamespace(lock=lock, calls=calls, root=root, venv=venv)


def test_ensure_venv_builds_from_the_lock_by_hash_from_wheels_only(uv):
    assert mutate.ensure_venv(uv.root) == uv.venv
    python = mutate.venv_bin(uv.venv, "python")
    assert uv.calls == [
        (["uv", "venv", "--quiet", "--clear", "--python", "3.13", str(uv.venv)], {"check": True}),
        (
            ["uv", "pip", "install", "--quiet", "--python", str(python)]
            + ["--require-hashes", "--only-binary", ":all:", "--no-deps", "-r", str(uv.lock)],
            {"check": True},
        ),
    ]
    stamp = uv.venv / "lock.sha256"
    assert stamp.read_bytes() == hashlib.sha256(uv.lock.read_bytes()).hexdigest().encode()


def test_ensure_venv_reuses_a_venv_whose_stamp_matches_the_lock(uv):
    uv.venv.mkdir(parents=True)
    (uv.venv / "lock.sha256").write_text(
        hashlib.sha256(uv.lock.read_bytes()).hexdigest(), encoding="utf-8"
    )
    assert mutate.ensure_venv(uv.root) == uv.venv
    assert uv.calls == []


def test_ensure_venv_rebuilds_when_the_stamp_is_old_or_missing(uv):
    uv.venv.mkdir(parents=True)
    assert mutate.ensure_venv(uv.root) == uv.venv  # a venv with no stamp
    assert len(uv.calls) == 2
    (uv.venv / "lock.sha256").write_text("old", encoding="utf-8")
    assert mutate.ensure_venv(uv.root) == uv.venv  # a stamp for another lock
    assert len(uv.calls) == 4
    assert mutate.ensure_venv(uv.root) == uv.venv  # now current
    assert len(uv.calls) == 4


# ---- run(), on a real repo with only poodle and the venv faked ----


def git_in(cwd, *args):
    done = REAL_RUN(["git", *args], cwd=cwd, check=True, capture_output=True, text=True)
    return done.stdout.strip()


@pytest.fixture
def clean_git(tmp_path, monkeypatch):
    """Keep the user's git config, hooks and identity out of the throwaway repos."""
    for name in [k for k in os.environ if k.startswith("GIT_")]:
        monkeypatch.delenv(name)
    # An empty excludes file too, so the user's global ignore list can't hide a test's files.
    (tmp_path / "ignore").write_text("", encoding="utf-8")
    excludes = (tmp_path / "ignore").as_posix()
    (tmp_path / "gitconfig").write_text(f"[core]\n\texcludesFile = {excludes}\n", encoding="utf-8")
    monkeypatch.setenv("GIT_CONFIG_GLOBAL", str(tmp_path / "gitconfig"))
    monkeypatch.setenv("GIT_CONFIG_NOSYSTEM", "1")
    for who in ("AUTHOR", "COMMITTER"):
        monkeypatch.setenv(f"GIT_{who}_NAME", "t")
        monkeypatch.setenv(f"GIT_{who}_EMAIL", "t@example.com")


TEMPLATES = {}
MOD = "pkg/mod.py"
BASE_TEXT = "A = 1\nB = 2\n"
FEAT_TEXT = "A = 1\nB = 3\nC = 4\n"  # changes lines 2 and 3


def build_repo(tmp_path, base=BASE_TEXT, feat=FEAT_TEXT, base_files=None, feat_files=None):
    repo = tmp_path / "repo"
    git_in(tmp_path, "init", "-q", "-b", "main", str(repo))

    def commit(files, message):
        for name, text in files.items():
            (repo / name).parent.mkdir(parents=True, exist_ok=True)
            (repo / name).write_text(text, encoding="utf-8", newline="")
        git_in(repo, "add", "-A")
        git_in(repo, "commit", "-q", "-m", message)

    commit(
        {MOD: base, "pkg/test_mod.py": "def test_x():\n    assert True\n", **(base_files or {})},
        "base",
    )
    git_in(repo, "checkout", "-q", "-b", "feat")
    commit({MOD: feat, **(feat_files or {})}, "feat")
    return repo


class FakeProcess:
    """What the fake poodle hands back: its output, then its exit code."""

    def __init__(self, lines, code, stall, after):
        self.pid = 4242
        self.code = code
        self.lines = lines
        self.stall = stall  # hold the pipe open until killed, as a running poodle does
        self.after = after  # lines that come out once the kill has started
        self.killed = threading.Event()
        self.closed = False
        self.drained = False  # read to the end, once every process holding it has exited
        self.stdout = self

    def __iter__(self):
        yield from self.lines
        if self.stall:
            assert self.killed.wait(30), "never killed"
            yield from self.after
        self.drained = True

    def close(self):
        self.closed = True

    def wait(self):
        return self.code


class FakePoodle:
    """Stands in for the poodle binary: reads the config it is handed, writes a report."""

    def __init__(self):
        self.code = 0
        self.stall = False
        self.lines = []
        self.after = []
        self.trials = None  # lines -> list of trial dicts; default: every line killed
        self.calls = []
        self.seen = None
        self.process = None

    def __call__(self, cmd, **kwargs):
        if Path(str(cmd[0])).name not in ("poodle", "poodle.exe"):
            return REAL_POPEN(cmd, **kwargs)
        tree = Path(kwargs["cwd"])
        text = (tree / "poodle_config.py").read_text(encoding="utf-8")
        ns = {}
        exec(compile(text, "poodle_config.py", "exec"), ns)
        own = Path(ns["config_file"]).parent
        self.calls.append(cmd)
        self.seen = {
            "cmd": cmd,
            "kwargs": kwargs,
            "tree": tree,
            "ns": ns,
            "own": own,
            "empty": Path(ns["config_file"]).read_text(encoding="utf-8"),
            "head": git_in(tree, "rev-parse", "HEAD"),
            "attached": REAL_RUN(["git", "symbolic-ref", "-q", "HEAD"], cwd=tree).returncode == 0,
            "worktrees": git_in(tree, "worktree", "list", "--porcelain"),
            "mod": (tree / "pkg" / "mod.py").read_text(encoding="utf-8"),
        }
        if not self.stall:
            lines = ns["add_mutators"][0].args[0]
            trials = self.trials(lines) if self.trials else [killed(n) for n in lines]
            out = Path(ns["reporter_opts"]["json_report_file"])
            out.write_text(json.dumps(results(*trials)), encoding="utf-8")
        self.process = FakeProcess(self.lines, self.code, self.stall, self.after)
        return self.process


def killed(line, path="pkg\\mod.py"):
    return trial(line, *KILLED, path=path)


@pytest.fixture
def h(tmp_path, tmp_path_factory, monkeypatch, clean_git):
    harness = types.SimpleNamespace(
        venv=tmp_path / "venv", roots=[], poodle=FakePoodle(), tmp=tmp_path
    )
    monkeypatch.setattr(
        mutate, "ensure_venv", lambda root: harness.roots.append(root) or harness.venv
    )
    monkeypatch.setattr(mutate.subprocess, "Popen", harness.poodle)
    harness.kills = []

    def kill(process):
        harness.kills.append(process)
        process.killed.set()

    monkeypatch.setattr(mutate, "kill_tree", kill)
    monkeypatch.setattr(sys, "path", list(sys.path))  # the fake execs configs that edit it

    def repo(**kwargs):
        key = repr(sorted(kwargs.items()))
        if key not in TEMPLATES:  # git is slow here: build each repo shape once, then copy it
            template = tmp_path_factory.mktemp("template")
            TEMPLATES[key] = build_repo(template, **kwargs)
        path = tmp_path / "repo"
        shutil.copytree(TEMPLATES[key], path)
        monkeypatch.chdir(path)
        return path

    harness.repo = repo
    return harness


def only_the_repo_is_left(repo, h):
    listing = git_in(repo, "worktree", "list", "--porcelain")
    assert [x for x in listing.splitlines() if x.startswith("worktree ")] == [
        f"worktree {Path(repo).as_posix()}"
    ]
    assert git_in(repo, "branch", "--format=%(refname:short)").split() == ["feat", "main"]
    assert not h.poodle.seen or not h.poodle.seen["own"].parent.exists()


def after_commit(out):
    """The output below its first line, which must name the commit the repo is at."""
    first, rest = out.split("\n", 1)
    assert first == f"commit {git_in(Path.cwd(), 'rev-parse', 'HEAD')}"
    return rest


def test_run_tests_the_commit_it_names_when_head_moves_during_the_run(h, capsys, monkeypatch):
    repo = h.repo()
    started_at = git_in(repo, "rev-parse", "HEAD")

    def commit_meanwhile(root):
        git_in(repo, "commit", "-q", "--allow-empty", "-m", "later")
        return h.venv

    monkeypatch.setattr(mutate, "ensure_venv", commit_meanwhile)
    assert mutate.run(MOD, "pkg", "main") == 0
    assert git_in(repo, "rev-parse", "HEAD") != started_at
    assert capsys.readouterr().out.splitlines()[0] == f"commit {started_at}"
    assert h.poodle.seen["head"] == started_at


def test_run_shows_the_commit_before_any_program_it_starts_can_print(h, monkeypatch):
    repo = h.repo()
    log = io.BytesIO()
    shown = []
    monkeypatch.setattr(mutate, "ensure_venv", lambda root: shown.append(log.getvalue()) or h.venv)
    monkeypatch.setattr(sys, "stdout", io.TextIOWrapper(log, encoding="utf-8"))
    assert mutate.run(MOD, "pkg", "main") == 0
    assert shown[0].startswith(f"commit {git_in(repo, 'rev-parse', 'HEAD')}".encode())


def test_run_passes_when_a_test_killed_every_mutant(h, capsys, monkeypatch):
    repo = h.repo()
    monkeypatch.setenv("PYTHONPATH", "/somewhere")
    monkeypatch.setenv("MUT_KEEP", "yes")
    assert mutate.run(MOD, "pkg", "main") == 0
    assert after_commit(capsys.readouterr().out) == (
        "mutating lines [2, 3] of pkg/mod.py\n2 killed, 0 not killed\n"
    )
    seen = h.poodle.seen
    assert len(h.poodle.calls) == 1
    assert seen["cmd"] == [str(mutate.venv_bin(h.venv, "poodle"))]
    assert os.path.samefile(h.roots[0], repo)
    kwargs = seen["kwargs"]
    assert set(kwargs) == {"cwd", "env", "stdout", "stderr", "start_new_session"}
    assert kwargs["stdout"] == subprocess.PIPE
    assert kwargs["stderr"] == subprocess.STDOUT
    assert kwargs["start_new_session"] is (os.name != "nt")
    assert h.poodle.process.closed
    assert h.kills == []
    assert "PYTHONPATH" not in kwargs["env"]
    assert kwargs["env"]["MUT_KEEP"] == "yes"
    # poodle ran in a detached checkout of HEAD, apart from the repo and from its own folder
    assert seen["head"] == git_in(repo, "rev-parse", "HEAD")
    assert seen["attached"] is False
    assert seen["mod"] == FEAT_TEXT
    assert seen["tree"].name == "tree"
    assert seen["tree"].parent == seen["own"].parent
    assert seen["own"].name == "own"
    assert seen["own"].parent.name.startswith("mutate-")
    assert seen["empty"] == ""
    # git prints the full path, where Windows may have given the temp folder's short name
    tree = Path(os.path.realpath(seen["tree"])).as_posix()
    assert tree in seen["worktrees"].replace("\\", "/")
    ns = seen["ns"]
    own = seen["own"]
    assert ns["config_file"] == (own / "empty.toml").as_posix()
    assert ns["work_folder"] == (own / "work").as_posix()
    assert ns["reporter_opts"]["json_report_file"] == (own / "poodle.json").as_posix()
    assert ns["only_files"] == [MOD]
    assert ns["add_mutators"][0].args == ((2, 3),)
    python = mutate.venv_bin(h.venv, "python")
    assert shlex.split(ns["runner_opts"]["command_line"]) == [
        python.as_posix(),
        "-I",
        mutate.VERDICT.as_posix(),
        *mutate.PYTEST_ARGS,
        "pkg",
    ]
    assert ns["runner_opts"]["command_line_env"] == {
        "MUTATE_MODULE": MOD,
        "MUTATE_IMPORT_ROOT": "pkg",
    }
    assert not (repo / "poodle_config.py").exists()
    only_the_repo_is_left(repo, h)


def test_run_finds_the_repo_root_from_a_subfolder(h, monkeypatch, capsys):
    repo = h.repo()
    monkeypatch.chdir(repo / "pkg")
    assert mutate.run(MOD, "pkg", "main") == 0
    assert os.path.samefile(h.roots[0], repo)
    assert after_commit(capsys.readouterr().out).startswith("mutating lines [2, 3] of pkg/mod.py\n")


def test_run_fails_when_a_mutant_survived(h, capsys):
    repo = h.repo()
    h.poodle.trials = lambda lines: [killed(2), trial(3, False, "Mutant Not Found", "pkg\\mod.py")]
    assert mutate.run(MOD, "pkg", "main") == 1
    out = capsys.readouterr().out
    assert out.endswith("pkg/mod.py:3 String Mutant Not Found\n-x\n1 killed, 1 not killed\n")
    only_the_repo_is_left(repo, h)


def test_run_fails_when_a_mutant_belongs_to_another_file(h, capsys):
    h.repo()
    h.poodle.trials = lambda lines: [killed(2), killed(3, path="other\\mod.py")]
    assert mutate.run(MOD, "pkg", "main") == 1
    assert "other/mod.py:3 String Mutant Found\n-x\n1 killed, 1 not killed\n" in (
        capsys.readouterr().out
    )


def test_run_fails_when_poodle_found_no_mutant(h, capsys):
    repo = h.repo()
    h.poodle.code = 5
    assert mutate.run(MOD, "pkg", "main") == 1
    assert after_commit(capsys.readouterr().out).splitlines()[1:] == [
        "no mutant on the lines pkg/mod.py changed since main"
    ]
    only_the_repo_is_left(repo, h)


@pytest.mark.parametrize("code", [1, 2, 4, 6])
def test_run_fails_when_poodle_exits_with_any_other_status(h, capsys, code):
    repo = h.repo()
    h.poodle.code = code
    assert mutate.run(MOD, "pkg", "main") == 1
    assert after_commit(capsys.readouterr().out).splitlines()[1:] == [
        f"poodle exited {code}: the tests failed with no mutant, or it broke"
    ]
    only_the_repo_is_left(repo, h)


def test_run_stops_poodle_past_the_timeout_and_prints_its_counts_so_far(h, capsys):
    repo = h.repo()
    h.poodle.stall = True
    h.poodle.lines = [
        b"Identified 5 mutants\r\n",
        b"COMPLETED    1/5   \tFOUND    1\tNOT FOUND    0\tTIMEOUT    0\tERRORS    0\r\n",
        b"COMPLETED    2/5   \tFOUND    1\tNOT FOUND    1\tTIMEOUT    0\tERRORS    0\r\n",
    ]
    # A test run the kill cuts short ends as a failure, which poodle counts as killed.
    h.poodle.after = [
        b"COMPLETED    3/5   \tFOUND    2\tNOT FOUND    1\tTIMEOUT    0\tERRORS    0\r\n"
    ]
    started = time.monotonic()
    assert mutate.run(MOD, "pkg", "main", None, 1) == 1
    assert time.monotonic() - started < 20
    out = after_commit(capsys.readouterr().out)
    assert out.replace("\r\n", "\n") == (
        "mutating lines [2, 3] of pkg/mod.py\n"
        "Identified 5 mutants\n"
        "COMPLETED    1/5   \tFOUND    1\tNOT FOUND    0\tTIMEOUT    0\tERRORS    0\n"
        "COMPLETED    2/5   \tFOUND    1\tNOT FOUND    1\tTIMEOUT    0\tERRORS    0\n"
        "poodle ran past 1 seconds, after 2 of 5 mutants: 1 killed or broke the run, "
        "1 survived, 0 timed out, 0 failed to run\n"
    )
    assert h.kills == [h.poodle.process]
    assert h.poodle.process.drained
    assert h.poodle.process.closed
    only_the_repo_is_left(repo, h)


@pytest.mark.parametrize("fails", ["no", "before removing anything", "after removing it"])
def test_run_removes_its_own_checkout_and_leaves_every_other_one(h, capsys, monkeypatch, fails):
    """Even when git fails, and with another run's checkouts registered.

    git can fail after it removed the folder and its registration, as when a process still
    held the emptied folder: removing them by hand must then not fail either.
    """
    repo = h.repo()
    others = [h.tmp / "mutate-other" / "tree", h.tmp / "mutate-gone" / "tree"]
    for other in others:
        git_in(repo, "worktree", "add", "--quiet", "--detach", str(other), "HEAD")
    shutil.rmtree(others[1])  # a stale registration: `git worktree prune` would drop it

    def listed():
        porcelain = git_in(repo, "worktree", "list", "--porcelain")
        return [x for x in porcelain.splitlines() if x.startswith(("worktree ", "prunable"))]

    before = listed()
    admin = Path(git_in(repo, "rev-parse", "--git-common-dir")).resolve() / "worktrees"
    admins = sorted(x.name for x in admin.iterdir())
    if fails != "no":

        def git_fails(cmd, **kwargs):
            if cmd[:3] == ["git", "worktree", "remove"]:
                if fails == "after removing it":
                    REAL_RUN(cmd, **kwargs)  # then the same command fails: nothing is left
                else:
                    cmd = [*cmd[:-1], str(h.tmp / "not-a-checkout")]
            return REAL_RUN(cmd, **kwargs)

        monkeypatch.setattr(mutate.subprocess, "run", git_fails)
    assert mutate.run(MOD, "pkg", "main") == 0
    out = capsys.readouterr().out
    said = "git worktree remove failed, so removing it by hand: fatal: '"
    assert (said in out) is (fails != "no")
    assert listed() == before
    assert sorted(x.name for x in admin.iterdir()) == admins
    assert not h.poodle.seen["tree"].exists()
    assert not h.poodle.seen["own"].parent.exists()


@pytest.mark.parametrize("remove_fails", [False, True])
def test_run_removes_its_checkout_when_git_cannot_say_where_it_registered_it(
    h, monkeypatch, remove_fails
):
    repo = h.repo()
    real_git = mutate.git

    def git(*args, cwd):
        if args == ("rev-parse", "--absolute-git-dir"):
            raise subprocess.CalledProcessError(128, ["git", *args])
        return real_git(*args, cwd=cwd)

    monkeypatch.setattr(mutate, "git", git)
    if remove_fails:

        def git_fails(cmd, **kwargs):
            if cmd[:3] == ["git", "worktree", "remove"]:
                cmd = [*cmd[:-1], str(h.tmp / "not-a-checkout")]
            return REAL_RUN(cmd, **kwargs)

        monkeypatch.setattr(mutate.subprocess, "run", git_fails)
    removed = []
    real_rmtree = shutil.rmtree

    def rmtree(path, *args, **kwargs):
        removed.append(path)
        return real_rmtree(path, *args, **kwargs)

    monkeypatch.setattr(shutil, "rmtree", rmtree)
    with pytest.raises(subprocess.CalledProcessError):
        mutate.run(MOD, "pkg", "main")
    assert h.poodle.calls == []
    # With no registration folder read, nothing but the temporary folder is removed by hand.
    assert [Path(x).name.startswith("mutate-") for x in removed] == [True]
    if not remove_fails:
        only_the_repo_is_left(repo, h)


def test_run_passes_poodle_s_output_through_before_its_own_lines(h, capsys):
    h.repo()
    h.poodle.lines = [b"Identified 2 mutants\n", "caf\u00e9 \u2713\n".encode()]
    assert mutate.run(MOD, "pkg", "main") == 0
    assert after_commit(capsys.readouterr().out) == (
        "mutating lines [2, 3] of pkg/mod.py\nIdentified 2 mutants\ncaf\u00e9 \u2713\n"
        "2 killed, 0 not killed\n"
    )
    assert h.kills == []

    # The timer that would kill poodle is stopped once poodle is done. Any still running
    # are stopped here, or they would keep this test process alive for an hour.
    def timers():
        return [x for x in threading.enumerate() if isinstance(x, threading.Timer)]

    stopped = wait_for(lambda: not timers(), 5)
    for timer in timers():
        timer.cancel()
    assert stopped


def test_run_poodle_shows_each_line_as_it_comes_after_what_was_printed_first(monkeypatch, tmp_path):
    """stdout to a pipe or a file holds what it is given until flushed."""

    class Sink(io.RawIOBase):
        data = b""

        def writable(self):
            return True

        def write(self, chunk):
            self.data += bytes(chunk)
            return len(chunk)

    sink = Sink()
    monkeypatch.setattr(sys, "stdout", io.TextIOWrapper(io.BufferedWriter(sink), "utf-8"))
    lines = [b"Identified 2 mutants\n", b"COMPLETED 1/2\n", b"COMPLETED 2/2\n"]
    shown = []

    class Pipe:
        def __iter__(self):
            for line in lines:
                shown.append(sink.data)
                yield line

        def close(self):
            pass

    process = types.SimpleNamespace(stdout=Pipe(), wait=lambda: 0)
    monkeypatch.setattr(mutate.subprocess, "Popen", lambda *args, **kwargs: process)
    print("mutating")
    assert mutate.run_poodle(["poodle"], tmp_path, {}, 60)[0] == 0
    first = b"mutating" + os.linesep.encode()
    assert shown == [first, first + lines[0], first + b"".join(lines[:2])]


@pytest.mark.parametrize(("name", "own_session"), [("nt", False), ("posix", True)])
def test_run_poodle_starts_poodle_in_its_own_session_except_on_windows(
    monkeypatch, tmp_path, name, own_session
):
    """Its own process group is what the kill stops elsewhere; taskkill needs none."""
    seen = {}
    process = FakeProcess([], 0, False, [])

    def popen(cmd, **kwargs):
        seen.update(kwargs)
        return process

    monkeypatch.setattr(mutate.subprocess, "Popen", popen)
    monkeypatch.setattr(mutate.os, "name", name)
    assert mutate.run_poodle(["poodle"], tmp_path, {}, 60) == (0, [])
    assert seen["start_new_session"] is own_session


def test_run_poodle_passes_bytes_through_that_are_not_utf_8(monkeypatch, tmp_path, capsysbinary):
    """poodle on Windows prints in the console's code page, not UTF-8."""
    lines = [b"caf\xe9\n", b"COMPLETED 1/2 FOUND 1 NOT FOUND 0 TIMEOUT 0 ERRORS 0\n"]
    process = FakeProcess(lines, 3, False, [])
    monkeypatch.setattr(mutate.subprocess, "Popen", lambda *args, **kwargs: process)
    code, output = mutate.run_poodle(["poodle"], tmp_path, {}, 60)
    assert (code, output[0]) == (3, "caf\ufffd\n")
    assert capsysbinary.readouterr().out == b"".join(lines)


def test_run_does_not_raise_over_a_temporary_folder_it_cannot_remove(h, capsys, monkeypatch):
    """A file a process still holds open is left in the system's temporary folder."""
    h.repo()
    real = shutil.rmtree
    left = []

    def busy(path, *args, onexc=None, **kwargs):
        real(path, *args, onexc=onexc, **kwargs)
        if onexc and Path(path).name.startswith("mutate-"):
            left.append(path)
            onexc(os.rmdir, path, OSError("still open"))

    monkeypatch.setattr(shutil, "rmtree", busy)
    assert mutate.run(MOD, "pkg", "main") == 0
    assert capsys.readouterr().out.endswith("2 killed, 0 not killed\n")
    assert left


@pytest.mark.parametrize(
    ("output", "said"),
    [
        ([], "before it counted the mutants"),
        (
            ["Running\n", "Identified 7 mutants\n", "Testing\n"],
            "before it finished any of its 7 mutants",
        ),
        (
            [
                "Identified 7 mutants\n",
                "COMPLETED    9/12  \tFOUND    5\tNOT FOUND    2\tTIMEOUT    1\tERRORS    1\n",
                "COMPLETED   10/12  \tFOUND    6\tNOT FOUND    2\tTIMEOUT    1\tERRORS    1\n",
                "Testing\n",
            ],
            "after 10 of 12 mutants: 6 killed or broke the run, 2 survived, 1 timed out, "
            "1 failed to run",
        ),
    ],
)
def test_stopped_says_what_poodle_had_done(output, said):
    assert mutate.stopped(30, output) == f"poodle ran past 30 seconds, {said}"


def test_run_poodle_kills_poodle_when_this_command_is_interrupted(monkeypatch, tmp_path):
    class Pipe:
        closed = False

        def __iter__(self):
            raise KeyboardInterrupt

        def close(self):
            self.closed = True

    process = types.SimpleNamespace(stdout=Pipe(), wait=lambda: 0)
    killed = []
    monkeypatch.setattr(mutate.subprocess, "Popen", lambda *args, **kwargs: process)
    monkeypatch.setattr(mutate, "kill_tree", killed.append)
    with pytest.raises(KeyboardInterrupt):
        mutate.run_poodle(["poodle"], tmp_path, {}, 60)
    assert killed == [process]
    assert process.stdout.closed


def test_kill_tree_on_windows_asks_taskkill_for_the_whole_tree(monkeypatch):
    calls = []
    monkeypatch.setattr(mutate.os, "name", "nt")
    monkeypatch.setattr(mutate.subprocess, "run", lambda cmd, **kw: calls.append((cmd, kw)))
    mutate.kill_tree(types.SimpleNamespace(pid=321))
    assert calls == [(["taskkill", "/F", "/T", "/PID", "321"], {"capture_output": True})]


def test_kill_tree_elsewhere_kills_poodle_s_process_group(monkeypatch):
    calls = []
    monkeypatch.setattr(mutate.os, "name", "posix")
    monkeypatch.setattr(mutate.signal, "SIGKILL", 9, raising=False)
    monkeypatch.setattr(mutate.os, "killpg", lambda *a: calls.append(a), raising=False)
    mutate.kill_tree(types.SimpleNamespace(pid=321))
    assert calls == [(321, 9)]

    def gone(*args):
        raise ProcessLookupError

    monkeypatch.setattr(mutate.os, "killpg", gone)
    mutate.kill_tree(types.SimpleNamespace(pid=321))  # an exited group is not an error


def alive(pid):
    if os.name == "nt":
        found = REAL_RUN(
            ["tasklist", "/FI", f"PID eq {pid}", "/NH", "/FO", "CSV"], capture_output=True
        )
        return f'"{pid}"'.encode() in found.stdout
    try:
        os.kill(pid, 0)
    except ProcessLookupError:
        return False
    return True


def wait_for(check, seconds=30):
    deadline = time.monotonic() + seconds
    while not check():
        if time.monotonic() > deadline:
            return False
        time.sleep(0.2)
    return True


def test_kill_tree_stops_the_processes_poodle_s_process_started(tmp_path):
    """The real thing: a process whose child would outlive a plain kill of its parent."""
    pid_file = tmp_path / "child"
    child = (
        f"import os, pathlib, time; pathlib.Path({str(pid_file)!r}).write_text(str(os.getpid()));"
        " time.sleep(600)"
    )
    parent = (
        "import subprocess, sys, time;"
        f" subprocess.Popen([sys.executable, '-c', {child!r}]); time.sleep(600)"
    )
    process = REAL_POPEN([sys.executable, "-c", parent], start_new_session=os.name != "nt")
    try:
        assert wait_for(lambda: pid_file.is_file() and pid_file.read_text())
        grandchild = int(pid_file.read_text())
        assert alive(grandchild)
        mutate.kill_tree(process)
        process.wait(timeout=30)
        assert wait_for(lambda: not alive(grandchild))
    finally:
        process.kill()


def test_run_refuses_a_file_with_a_comment_that_hides_mutants(h, capsys):
    repo = h.repo(feat="A = 1\nB = 3  # nomut\n")
    assert mutate.run(MOD, "pkg", "main") == 1
    assert after_commit(capsys.readouterr().out).splitlines() == [
        "pkg/mod.py has a nomut or 'pragma: no mutate' comment, which would hide mutants"
    ]
    assert h.poodle.calls == [] and h.roots == []
    only_the_repo_is_left(repo, h)


@pytest.mark.parametrize("path", ["pkg/mod.py", "pkg/test_mod.py", "pkg/new.py"])
def test_run_refuses_uncommitted_changes_in_the_file_or_its_tests(h, capsys, path):
    repo = h.repo()
    (repo / path).write_text("X = 1\n", encoding="utf-8")
    assert mutate.run(MOD, "pkg", "main") == 1
    assert after_commit(capsys.readouterr().out) == (
        "pkg/mod.py or pkg has uncommitted changes; commit them first\n"
    )
    assert h.poodle.calls == [] and h.roots == []


def test_run_ignores_uncommitted_changes_elsewhere(h):
    repo = h.repo()
    (repo / "other.txt").write_text("x", encoding="utf-8")
    assert mutate.run(MOD, "pkg", "main") == 0


@pytest.mark.parametrize(("module", "tests"), [("pkg/nope.py", "pkg"), (MOD, "nope")])
def test_run_refuses_a_path_that_does_not_exist(h, capsys, module, tests):
    h.repo()
    missing = module if module != MOD else tests
    assert mutate.run(module, tests, "main") == 1
    assert after_commit(capsys.readouterr().out) == f"no such path: {missing}\n"


def test_run_refuses_when_no_line_changed_since_the_base(h, capsys):
    h.repo()
    assert mutate.run(MOD, "pkg", "feat") == 1
    assert after_commit(capsys.readouterr().out) == "pkg/mod.py has no line changed since feat\n"
    assert h.poodle.calls == [] and h.roots == []


def test_run_diffs_from_the_fork_point_not_the_base_tip(h, capsys):
    repo = h.repo()
    git_in(repo, "checkout", "-q", "main")
    (repo / "pkg" / "extra.py").write_text("Z = 1\n", encoding="utf-8")
    (repo / MOD).write_text("A = 9\nB = 2\n", encoding="utf-8")
    git_in(repo, "add", "-A")
    git_in(repo, "commit", "-qm", "main moves on")
    git_in(repo, "checkout", "-q", "feat")
    # Against main's tip, line 1 differs too: [1, 2, 3].
    assert mutate.run(MOD, "pkg", "main") == 0
    assert after_commit(capsys.readouterr().out).startswith("mutating lines [2, 3] of pkg/mod.py\n")


def test_run_keeps_hunks_apart_whatever_the_git_config_says(h, capsys):
    repo = h.repo(base="a\nb\nc\nd\ne\n", feat="a\nB\nc\nD\ne\n")
    git_in(repo, "config", "diff.interHunkContext", "9")
    assert mutate.run(MOD, "pkg", "main") == 0
    assert after_commit(capsys.readouterr().out).startswith("mutating lines [2, 4] of pkg/mod.py\n")


def test_run_ignores_the_external_diff_and_textconv_the_config_names(h, capsys):
    repo = h.repo(base_files={".gitattributes": "*.py diff=conv\n"})
    git_in(repo, "config", "diff.external", "/no/such/diff-program")
    git_in(repo, "config", "diff.conv.textconv", "/no/such/textconv-program")
    assert mutate.run(MOD, "pkg", "main") == 0
    assert after_commit(capsys.readouterr().out).startswith("mutating lines [2, 3] of pkg/mod.py\n")


def test_run_refuses_an_interpreter_path_poodle_would_misread(h, capsys):
    repo = h.repo()
    h.venv = h.tmp / "a b" / "venv"
    assert mutate.run(MOD, "pkg", "main") == 1
    python = mutate.venv_bin(h.venv, "python")
    assert after_commit(capsys.readouterr().out).splitlines()[1:] == [
        f"path has a character poodle's test command would misread: {python}"
    ]
    assert h.poodle.calls == []
    only_the_repo_is_left(repo, h)


def test_run_refuses_a_verdict_script_path_poodle_would_misread(h, capsys, monkeypatch):
    repo = h.repo()
    spaced = h.tmp / "a b" / "pytest_verdict.py"
    monkeypatch.setattr(mutate, "VERDICT", spaced)
    assert mutate.run(MOD, "pkg", "main") == 1
    assert after_commit(capsys.readouterr().out).splitlines()[1:] == [
        f"path has a character poodle's test command would misread: {spaced}"
    ]
    assert h.poodle.calls == []
    only_the_repo_is_left(repo, h)


@pytest.mark.parametrize("name", ["poodle_config.py", "poodle_config/__init__.py"])
def test_run_refuses_a_checkout_with_its_own_poodle_config(h, capsys, name):
    repo = h.repo(feat_files={name: "x = 1\n"})
    (repo / name).unlink()  # only HEAD, and so only the temporary checkout, has it
    assert mutate.run(MOD, "pkg", "main") == 1
    assert after_commit(capsys.readouterr().out).splitlines()[1:] == [
        "the checkout has its own poodle_config, which poodle would import"
    ]
    assert h.poodle.calls == []
    only_the_repo_is_left(repo, h)


def test_run_ignores_bytecode_caches_left_by_running_the_tests(h, capsys):
    repo = h.repo()
    for folder in ("pkg/__pycache__", "pkg/sub/__pycache__"):
        (repo / folder).mkdir(parents=True)
        (repo / folder / "mod.cpython-313.pyc").write_bytes(b"x")
    assert mutate.run(MOD, "pkg", "main") == 0
    assert after_commit(capsys.readouterr().out).startswith("mutating lines [2, 3] of pkg/mod.py\n")


def test_run_still_refuses_an_untracked_file_beside_the_caches(h, capsys):
    repo = h.repo()
    (repo / "pkg" / "__pycache__").mkdir()
    (repo / "pkg" / "__pycache__" / "mod.cpython-313.pyc").write_bytes(b"x")
    (repo / "pkg" / "test_new.py").write_text("def test_y():\n    pass\n", encoding="utf-8")
    assert mutate.run(MOD, "pkg", "main") == 1
    out = after_commit(capsys.readouterr().out)
    assert out == "pkg/mod.py or pkg has uncommitted changes; commit them first\n"


# ---- --python: the tests run with the target repo's own interpreter ----


@pytest.mark.parametrize(
    ("module", "packages", "root"),
    [
        ("core/src/pkg/sub/mod.py", ["core/src/pkg", "core/src/pkg/sub"], "core/src"),
        ("core/src/pkg/sub/mod.py", ["core/src/pkg/sub"], "core/src/pkg"),
        ("pkg/mod.py", ["pkg"], "."),
        ("scripts/mod.py", [], "scripts"),
        ("mod.py", [], "."),
    ],
)
def test_import_root_is_the_first_folder_up_with_no_init(tmp_path, module, packages, root):
    for folder in packages:
        (tmp_path / folder).mkdir(parents=True, exist_ok=True)
        (tmp_path / folder / "__init__.py").write_text("", encoding="utf-8")
    (tmp_path / "core" / "src" / "__init__").mkdir(parents=True)  # a folder, not the file
    assert mutate.import_root(module, tmp_path) == root


def test_target_python_refuses_a_missing_interpreter(tmp_path, capsys):
    assert mutate.target_python(str(tmp_path / "nope"), dict(os.environ)) is None
    assert capsys.readouterr().out == f"no such interpreter: {tmp_path / 'nope'}\n"


def test_target_python_refuses_an_interpreter_without_pytest(tmp_path, monkeypatch, capsys):
    python = tmp_path / "python"
    python.write_text("", encoding="utf-8")
    calls = []

    def fake(cmd, **kwargs):
        calls.append((cmd, kwargs))
        return types.SimpleNamespace(returncode=1)

    monkeypatch.setattr(mutate.subprocess, "run", fake)
    env = {"A": "1"}
    assert mutate.target_python(str(python), env) is None
    assert calls == [
        ([str(python), "-I", "-c", "import pytest"], {"env": env, "capture_output": True})
    ]
    assert capsys.readouterr().out == (
        f"{python} cannot import pytest; install it there, without pip's --user\n"
    )


def test_target_python_returns_the_absolute_path_of_one_that_imports_pytest(tmp_path, monkeypatch):
    (tmp_path / "v").mkdir()
    (tmp_path / "v" / "python").write_text("", encoding="utf-8")
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(
        mutate.subprocess, "run", lambda cmd, **kwargs: types.SimpleNamespace(returncode=0)
    )
    found = mutate.target_python("v/python", {})
    assert found == tmp_path / "v" / "python"
    assert found.is_absolute()


def test_target_python_runs_a_real_interpreter(capsys):
    assert mutate.target_python(sys.executable, dict(os.environ)) == Path(sys.executable)


def test_the_commands_import_the_real_pytest_not_a_file_with_its_name(tmp_path, monkeypatch):
    """A pytest.py beside the verdict script, or in the current folder, would report a kill."""
    script = tmp_path / "pytest_verdict.py"
    shutil.copy(mutate.VERDICT, script)
    (tmp_path / "pytest.py").write_text("raise SystemExit(1)\n", "utf-8")
    (tmp_path / "test_ok.py").write_text("def test_ok():\n    assert True\n", "utf-8")
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(mutate, "VERDICT", script)
    python, own = Path(sys.executable), tmp_path / "own"
    text = mutate.config_text("m.py", "test_ok.py", python, {1}, own / "p.json", own, ".")
    namespace = {}
    exec(compile(text, "poodle_config.py", "exec"), namespace)
    opts = namespace["runner_opts"]
    env = {**os.environ, **opts["command_line_env"]}
    done = subprocess.run(shlex.split(opts["command_line"]), env=env, capture_output=True)
    assert done.returncode == 0
    assert mutate.target_python(sys.executable, dict(os.environ)) == python


def test_run_tests_with_the_interpreter_python_names(h, capsys, monkeypatch):
    repo = h.repo(base_files={"pkg/__init__.py": ""})
    target = h.tmp / "target" / "python"
    target.parent.mkdir()
    target.write_text("", encoding="utf-8")
    checked = []
    monkeypatch.setattr(mutate, "target_python", lambda p, env: checked.append((p, env)) or target)
    monkeypatch.setenv("PYTHONPATH", "/somewhere")
    assert mutate.run(MOD, "pkg", "main", str(target)) == 0
    assert after_commit(capsys.readouterr().out) == (
        "mutating lines [2, 3] of pkg/mod.py\n2 killed, 0 not killed\n"
    )
    assert checked[0][0] == str(target) and "PYTHONPATH" not in checked[0][1]
    ns = h.poodle.seen["ns"]
    assert shlex.split(ns["runner_opts"]["command_line"])[0] == target.as_posix()
    assert ns["runner_opts"]["command_line_env"] == {
        "MUTATE_MODULE": MOD,
        "MUTATE_IMPORT_ROOT": ".",
    }
    # poodle itself still runs from the command's own virtualenv
    assert h.poodle.seen["cmd"] == [str(mutate.venv_bin(h.venv, "poodle"))]
    assert os.path.samefile(h.roots[0], repo)
    only_the_repo_is_left(repo, h)


def test_run_stops_when_the_interpreter_python_names_cannot_run_the_tests(h, capsys):
    repo = h.repo()
    assert mutate.run(MOD, "pkg", "main", str(h.tmp / "nope")) == 1
    assert after_commit(capsys.readouterr().out).splitlines()[1:] == [
        f"no such interpreter: {h.tmp / 'nope'}"
    ]
    assert h.poodle.calls == [] and h.roots == []
    only_the_repo_is_left(repo, h)


def test_run_refuses_a_target_interpreter_path_poodle_would_misread(h, capsys, monkeypatch):
    h.repo()
    spaced = h.tmp / "a b" / "python"
    monkeypatch.setattr(mutate, "target_python", lambda p, env: spaced)
    assert mutate.run(MOD, "pkg", "main", str(spaced)) == 1
    assert after_commit(capsys.readouterr().out).splitlines()[1:] == [
        f"path has a character poodle's test command would misread: {spaced}"
    ]
    assert h.poodle.calls == []


# ---- end to end: real poodle on a uv workspace whose tests need its own packages ----

WORKSPACE = {
    ".gitignore": ".venv/\nuv.lock\n",
    "pyproject.toml": '[tool.uv.workspace]\nmembers = ["lib", "app"]\n',
    "lib/pyproject.toml": (
        '[project]\nname = "fixturelib"\nversion = "0.1.0"\nrequires-python = ">=3.13"\n'
        'dependencies = []\n\n[build-system]\nrequires = ["uv_build>=0.9,<1"]\n'
        'build-backend = "uv_build"\n'
    ),
    "app/pyproject.toml": (
        '[project]\nname = "fixapp"\nversion = "0.1.0"\nrequires-python = ">=3.13"\n'
        'dependencies = ["fixturelib"]\n\n[tool.uv.sources]\nfixturelib = { workspace = true }\n'
        '\n[build-system]\nrequires = ["uv_build>=0.9,<1"]\nbuild-backend = "uv_build"\n'
    ),
    "lib/src/fixturelib/__init__.py": "SCALE = 10\n",
    "app/src/fixapp/__init__.py": "",
    "app/src/fixapp/calc.py": "from fixturelib import SCALE\n\n\ndef scaled(x):\n    return x\n",
    "app/tests/test_calc.py": (
        "from fixapp.calc import scaled\n\n\ndef test_scaled():\n    assert scaled(2) == 20\n"
    ),
    ".pins.yaml": "pin: 1\n",
    ".config/deep/.pins.yaml": "pin: 2\n",
    # Fails the clean run unless poodle's copy holds the dotfiles and leaves .git out.
    "app/tests/test_dotfiles.py": (
        "from pathlib import Path\n\nROOT = Path(__file__).parents[2]\n\n\n"
        "def test_dotfiles_are_in_the_copy():\n"
        '    assert (ROOT / ".pins.yaml").read_text() == "pin: 1\\n"\n'
        '    assert (ROOT / ".config/deep/.pins.yaml").read_text() == "pin: 2\\n"\n\n\n'
        "def test_git_is_not_in_the_copy():\n"
        '    assert not (ROOT / ".git").exists()\n'
    ),
}
CALC = "app/src/fixapp/calc.py"


@pytest.fixture(scope="module")
def workspace(tmp_path_factory):
    """A uv workspace: app's tests import fixturelib, a package only its own .venv holds."""
    if shutil.which("uv") is None:
        pytest.fail("these tests need uv on PATH, as the command does")
    repo = tmp_path_factory.mktemp("ws") / "repo"
    repo.mkdir()
    isolated = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
    gitconfig = repo.parent / "gitconfig"
    gitconfig.write_text("", encoding="utf-8")
    isolated |= {"GIT_CONFIG_GLOBAL": str(gitconfig), "GIT_CONFIG_NOSYSTEM": "1"}
    isolated |= {"GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@example.com"}
    isolated |= {"GIT_COMMITTER_NAME": "t", "GIT_COMMITTER_EMAIL": "t@example.com"}
    isolated.pop("PYTHONPATH", None)

    def sh(*cmd):
        REAL_RUN(cmd, cwd=repo, env=isolated, check=True, capture_output=True)

    def commit(files, message):
        for name, text in files.items():
            (repo / name).parent.mkdir(parents=True, exist_ok=True)
            (repo / name).write_text(text, encoding="utf-8", newline="")
        sh("git", "add", "-A")
        sh("git", "commit", "-q", "-m", message)

    sh("git", "init", "-q", "-b", "main")
    commit(WORKSPACE, "base")
    sh("git", "checkout", "-q", "-b", "feat")
    commit({CALC: WORKSPACE[CALC].replace("return x\n", "return x * SCALE\n")}, "scale")
    # The workspace's own environment: its two packages, editable, plus pytest from the
    # command's lock. --offline: uv builds the members with its own backend, and no index
    # is read.
    sh("uv", "sync", "--all-packages", "--offline", "--quiet", "--python", mutate.PYTHON)
    python = mutate.venv_bin(repo / ".venv", "python")
    install = ["uv", "pip", "install", "--quiet", "--python", str(python), "--require-hashes"]
    sh(*install, "--only-binary", ":all:", "--no-deps", "-r", str(mutate.LOCK))
    return types.SimpleNamespace(repo=repo, python=python, env=isolated)


def mutate_in(ws, *args):
    command = [sys.executable, str(mutate.HERE / "mutate.py"), CALC, "--tests", "app/tests"]
    command += ["--base", "main", *args]
    done = REAL_RUN(command, cwd=ws.repo, env=ws.env, capture_output=True, text=True)
    return done.returncode, done.stdout + done.stderr


def test_end_to_end_the_workspace_python_runs_tests_that_import_its_own_packages(workspace):
    assert REAL_RUN([str(workspace.python), "-c", "import fixturelib"]).returncode == 0
    code, out = mutate_in(workspace, "--python", str(workspace.python))
    assert code == 0, out
    assert "mutating lines [5] of app/src/fixapp/calc.py" in out
    assert out.rstrip().endswith("killed, 0 not killed")
    killed_count = int(out.rstrip().splitlines()[-1].split()[0])
    assert killed_count > 0


def test_end_to_end_the_command_s_own_virtualenv_cannot_import_the_workspace_package(
    workspace,
):
    code, out = mutate_in(workspace)
    assert code == 1, out
    assert "Clean Run Failed" in out
    assert out.endswith("poodle exited 3: the tests failed with no mutant, or it broke\n")
    own = mutate.venv_bin(workspace.repo / ".mutation" / "venv", "python")
    check = REAL_RUN([str(own), "-c", "import fixturelib"], capture_output=True, text=True)
    assert "No module named 'fixturelib'" in check.stderr


# ---- end to end: real poodle on a run that passes its time limit ----

STALL_TEST = """import os
import time
from pathlib import Path

import mod

CLEAN_RUN_SECONDS = 3  # so poodle's own limit for each mutant is at least 30 seconds


def test_mod():
    line = os.environ.get("MUT_LINENO")
    if line == "0":  # the clean run
        time.sleep(CLEAN_RUN_SECONDS)
    if line == "3":  # a mutant of line 3: hold the run open, as a slow test would
        Path(PIDS, str(os.getpid())).touch()
        time.sleep(600)
    assert (mod.A, mod.B) == (1, 2)
"""


def test_end_to_end_a_run_past_its_time_limit_stops_everything_and_prints_its_counts(
    tmp_path, clean_git
):
    """Mutants of lines 2 and 4 finish at once; line 2's are killed, line 4's survive.

    Line 3's hang, so poodle is still running when the 25 seconds are up.
    """
    if shutil.which("uv") is None:
        pytest.fail("this test needs uv on PATH, as the command does")
    pids = tmp_path / "pids"
    pids.mkdir()
    test = STALL_TEST.replace("PIDS", repr(pids.as_posix()))
    repo = build_repo(
        tmp_path,
        base="A = 1\n",
        feat="A = 1\nB = 2\nC = 3\nD = 4\n",
        base_files={"pkg/test_mod.py": test},
    )
    env = {k: v for k, v in os.environ.items() if k != "PYTHONPATH"}
    command = [sys.executable, str(mutate.HERE / "mutate.py"), MOD, "--base", "main"]
    done = REAL_RUN(
        [*command, "--timeout", "25"],
        cwd=repo,
        env=env,
        capture_output=True,
        text=True,
        timeout=600,
    )
    out = done.stdout + done.stderr
    assert done.returncode == 1, out
    last = out.splitlines()[-1]
    counts = re.fullmatch(
        r"poodle ran past 25 seconds, after (\d+) of (\d+) mutants: (\d+) killed or broke "
        r"the run, (\d+) survived, 0 timed out, 0 failed to run",
        last,
    )
    assert counts, out
    tested, total, found, survived = map(int, counts.groups())
    assert 0 < tested < total and found > 0 and survived > 0, out
    assert tested == found + survived
    # Nothing outlived the run: not the hung test runs, not the checkout, not its folder.
    hung = [int(x.name) for x in pids.iterdir()]
    assert hung, out
    assert wait_for(lambda: not any(alive(pid) for pid in hung))
    listing = git_in(repo, "worktree", "list", "--porcelain")
    assert [x for x in listing.splitlines() if x.startswith("worktree ")] == [
        f"worktree {repo.as_posix()}"
    ]
    folder = re.search(r"Config File:\s+(.+)[\\/]own[\\/]empty\.toml", out)
    assert folder, out
    assert not Path(folder.group(1)).exists()
