"""No test may call a real model: each one has to put a stand-in there."""

import shutil

import pytest


@pytest.fixture(autouse=True)
def no_real_model(monkeypatch):
    monkeypatch.setenv("SKILL_TEST_CLAUDE", "no-real-claude-in-tests")
    monkeypatch.setattr(shutil, "which", lambda name, *_, **__: f"no-real-{name}-in-tests")
