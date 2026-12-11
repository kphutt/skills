"""Tests for mutate.py. Run: python -m pytest scripts/mutation"""

import importlib.util
import json
import tomllib
from pathlib import Path, PureWindowsPath

import pytest

SPEC = importlib.util.spec_from_file_location("mutate", Path(__file__).with_name("mutate.py"))
mutate = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(mutate)


def entry(line, worker, test, path="a\\b.py", diff="-x\n+y"):
    item = {
        "job_id": "j",
        "mutations": [
            {"module_path": path, "operator_name": "core/AddNot", "start_pos": [line, 4]}
        ],
    }
    result = (
        None if worker is None else {"worker_outcome": worker, "test_outcome": test, "diff": diff}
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


def test_summarize_of_nothing_is_empty():
    assert mutate.summarize("") == (0, [], 0)


def test_config_text_is_toml_cosmic_ray_reads():
    python = PureWindowsPath("C:\\venv\\Scripts\\python.exe")
    cfg = tomllib.loads(mutate.config_text("s/x.py", "s/t dir", python, "origin/main"))
    cr = cfg["cosmic-ray"]
    assert cr["module-path"] == "s/x.py"
    assert (
        cr["test-command"]
        == '"C:/venv/Scripts/python.exe" -m pytest -x -q -p no:cacheprovider s/t dir'
    )
    assert cr["timeout"] == mutate.TIMEOUT_SECONDS
    assert cr["excluded-modules"] == []
    assert cr["distributor"] == {"name": "local"}
    assert cr["filters"]["git-filter"] == {"branch": "origin/main"}


def test_venv_bin_names_the_platform_path(monkeypatch):
    venv = Path("v")  # made before os.name is patched: Path reads it
    monkeypatch.setattr(mutate.os, "name", "nt")
    assert mutate.venv_bin(venv, "python").as_posix() == "v/Scripts/python.exe"
    monkeypatch.setattr(mutate.os, "name", "posix")
    assert mutate.venv_bin(venv, "python").as_posix() == "v/bin/python"


def test_main_refuses_a_missing_file(capsys):
    assert mutate.main(["no/such/file.py"]) == 1
    assert "no such path: no/such/file.py" in capsys.readouterr().out
