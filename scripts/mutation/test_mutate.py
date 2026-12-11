"""Tests for mutate.py and pytest_verdict.py. Run: python -m pytest scripts/mutation"""

import importlib.util
import pickle
import shlex
import subprocess
import sys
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
    text = mutate.config_text("s/x.py", "s/t", python, {5, 3}, out, own)
    namespace = {}
    exec(compile(text, "poodle_config.py", "exec"), namespace)
    assert namespace["config_file"] == "C:/own/empty.toml"
    assert namespace["work_folder"] == "C:/own/work"
    assert namespace["runner"] == "command_line"
    assert namespace["max_workers"] == mutate.WORKERS
    assert namespace["source_folders"] == ["."]
    assert namespace["only_files"] == ["s/x.py"]
    assert namespace["skip_mutators"] == ["all"]
    assert len(namespace["add_mutators"]) == 1
    assert "only_lines([3, 5])" in text
    assert shlex.split(namespace["runner_opts"]["command_line"]) == [
        "C:/venv/Scripts/python.exe",
        mutate.VERDICT.as_posix(),
        *mutate.PYTEST_ARGS,
        "s/t",
    ]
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
    command = [sys.executable, str(mutate.VERDICT), "-q", "-p", "no:cacheprovider", "."]
    assert subprocess.run(command, cwd=tmp_path, capture_output=True).returncode == 3
    (tmp_path / "test_ok.py").write_text("def test_ok():\n    assert True\n", "utf-8")
    assert subprocess.run(command, cwd=tmp_path, capture_output=True).returncode == 0
    (tmp_path / "test_bad.py").write_text("def test_bad():\n    assert False\n", "utf-8")
    assert subprocess.run(command, cwd=tmp_path, capture_output=True).returncode == 1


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
