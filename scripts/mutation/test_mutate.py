"""Tests for mutate.py and pytest_verdict.py. Run: python -m pytest scripts/mutation"""

import importlib.util
import json
import shlex
import subprocess
import sys
import tomllib
from pathlib import Path, PureWindowsPath

import pytest


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


mutate = load("mutate", Path(__file__).with_name("mutate.py"))
pytest_verdict = load("pytest_verdict", mutate.VERDICT)


def entry(line, worker, test, path="a\\b.py", diff="-x\n+y", output="log"):
    item = {
        "job_id": "j",
        "mutations": [
            {"module_path": path, "operator_name": "core/AddNot", "start_pos": [line, 4]}
        ],
    }
    result = (
        None
        if worker is None
        else {"worker_outcome": worker, "test_outcome": test, "diff": diff, "output": output}
    )
    return json.dumps([item, result])


def test_summarize_counts_each_outcome():
    dump = "\n".join(
        [
            entry(1, "skipped", None),
            entry(2, "normal", "killed"),
            entry(3, "normal", "killed"),
            entry(4, "normal", "survived"),
            entry(5, "timeout", None),
            entry(6, None, None),
            "",
        ]
    )
    killed, problems, skipped = mutate.summarize(dump)
    assert (killed, skipped) == (2, 1)
    assert [p.split("\n")[0] for p in problems] == [
        "a/b.py:4 core/AddNot normal/survived",
        "a/b.py:5 core/AddNot timeout/-",
        "a/b.py:6 core/AddNot not run/-",
    ]
    assert problems[0].endswith("-x\n+y")


@pytest.mark.parametrize("worker", ["exception", "abnormal"])
def test_summarize_never_counts_a_broken_run_as_killed(worker):
    killed, problems, _ = mutate.summarize(entry(7, worker, "killed"))
    assert killed == 0
    assert problems[0].startswith(f"a/b.py:7 core/AddNot {worker}/killed")


def test_summarize_never_counts_a_timeout_as_killed():
    # Cosmic Ray records a timeout as killed, with the output "timeout".
    killed, problems, _ = mutate.summarize(entry(8, "normal", "killed", output="timeout"))
    assert killed == 0
    assert problems[0].startswith("a/b.py:8 core/AddNot timeout\n")


def test_summarize_names_a_pytest_error():
    output = f"pytest exit 3: {pytest_verdict.NOT_CAUGHT}"
    _, problems, _ = mutate.summarize(entry(9, "normal", "survived", output=output))
    assert problems[0].startswith("a/b.py:9 core/AddNot normal/survived (pytest error)\n")


def test_summarize_of_nothing_is_empty():
    assert mutate.summarize("") == (0, [], 0)


@pytest.mark.parametrize(("code", "status"), [(0, 0), (1, 1), (2, 1), (3, 0), (4, 0), (5, 0)])
def test_verdict_counts_only_a_failing_or_stopped_test_run_as_caught(code, status, capsys):
    assert pytest_verdict.verdict(code) == status
    assert (pytest_verdict.NOT_CAUGHT in capsys.readouterr().out) == (code > 2)


def test_verdict_script_runs_as_a_command(tmp_path):
    (tmp_path / "test_ok.py").write_text("def test_ok():\n    assert True\n", "utf-8")
    command = [sys.executable, str(mutate.VERDICT), "-q", "-p", "no:cacheprovider", "."]
    assert subprocess.run(command, cwd=tmp_path, capture_output=True).returncode == 0
    (tmp_path / "test_bad.py").write_text("def test_bad():\n    assert False\n", "utf-8")
    assert subprocess.run(command, cwd=tmp_path, capture_output=True).returncode == 1


def test_report_fails_when_a_pending_mutant_has_no_result(capsys):
    assert mutate.report(entry(1, "normal", "killed"), pending=2) == 1
    assert "2 mutants were pending, but only 1 have a result" in capsys.readouterr().out


def test_report_passes_only_when_every_pending_mutant_was_killed(capsys):
    dump = "\n".join([entry(1, "normal", "killed"), entry(2, "normal", "killed")])
    assert mutate.report(dump, pending=2) == 0
    assert "2 killed, 0 not killed" in capsys.readouterr().out
    assert mutate.report(entry(1, "normal", "survived"), pending=1) == 1


@pytest.mark.parametrize(("outcome", "expected"), [(0, True), (1, False), ("timeout", False)])
def test_baseline_passes_only_on_a_clean_run(outcome, expected, tmp_path, monkeypatch):
    def run(command, **kwargs):
        if outcome == "timeout":
            raise subprocess.TimeoutExpired(command, kwargs["timeout"])
        return subprocess.CompletedProcess(command, outcome)

    monkeypatch.setattr(mutate.subprocess, "run", run)
    assert mutate.baseline_passes(["x"], tmp_path) is expected


def test_config_text_is_toml_cosmic_ray_reads():
    python = PureWindowsPath("C:\\venv\\Scripts\\python.exe")
    verdict = PureWindowsPath("C:\\my repo\\v.py")
    cfg = tomllib.loads(mutate.config_text("s/x.py", "s/t", python, verdict, "abc123"))
    cr = cfg["cosmic-ray"]
    assert cr["module-path"] == "s/x.py"
    assert shlex.split(cr["test-command"]) == [
        "C:/venv/Scripts/python.exe",
        "C:/my repo/v.py",
        *mutate.PYTEST_ARGS,
        "s/t",
    ]
    assert cr["timeout"] == mutate.TIMEOUT_SECONDS
    assert cr["excluded-modules"] == []
    assert cr["distributor"] == {"name": "local"}
    assert cr["filters"]["git-filter"] == {"branch": "abc123"}


def test_venv_bin_names_the_platform_path(monkeypatch):
    venv = Path("v")  # made before os.name is patched: Path reads it
    monkeypatch.setattr(mutate.os, "name", "nt")
    assert mutate.venv_bin(venv, "python").as_posix() == "v/Scripts/python.exe"
    monkeypatch.setattr(mutate.os, "name", "posix")
    assert mutate.venv_bin(venv, "python").as_posix() == "v/bin/python"


def test_main_refuses_a_missing_file(capsys):
    assert mutate.main(["no/such/file.py"]) == 1
    assert "no such path: no/such/file.py" in capsys.readouterr().out


@pytest.mark.parametrize("path", ["a b/x.py", 'a"b.py', "x.py;rm", "a'b.py"])
def test_main_refuses_a_path_cosmic_ray_would_misread(path, capsys):
    assert mutate.main([path, "--tests", "scripts"]) == 1
    assert "path has a character this command refuses" in capsys.readouterr().out
