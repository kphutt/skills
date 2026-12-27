"""The memory check runs before `fix`, which refuses to start among an eval's own files."""

import json

import cases
import judge
import memory
import run


def test_the_memory_check_leaves_nothing_that_stops_fix(tmp_path, monkeypatch):
    for module in (cases, judge):
        monkeypatch.setattr(module, "HERE", tmp_path)
    monkeypatch.setattr(judge, "PRE", "")
    (tmp_path / "test.json").write_text('{"version": "1"}', encoding="utf-8")
    monkeypatch.setattr(cases, "load", lambda: {"a": {"project": "o/n", "title": "t", "group": "fine"}})
    said = {"fault": None, "version": "1", "answer": '{"known": true}', "calls": [], "back": []}
    monkeypatch.setattr(judge.clean, "ask", lambda *_: said)
    memory.main()
    assert json.loads((tmp_path / "memory.json").read_text(encoding="utf-8"))["a"]["known"] is True
    assert (tmp_path / "memory-replies.jsonl").exists()
    assert not [name for name in run.MADE if (tmp_path / name).exists()]
