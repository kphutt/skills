"""Tests for the Vale style itself. Each rule file holds its own cases, and Vale runs them."""

import re
import subprocess
from pathlib import Path

import lint
import pytest

KIT = Path(__file__).resolve().parent.parent
RULES = sorted((KIT / "vale" / "styles" / "ShipText").glob("*.yml"))
PLAYBOOK = (KIT / "references" / "playbook.md").read_text(encoding="utf-8")


@pytest.mark.needs_vale
def test_every_case_in_every_rule_holds():
    done = subprocess.run(
        [lint.vale_binary(), "test", "--coverage", "styles/ShipText"],
        cwd=KIT / "vale",
        capture_output=True,
        text=True,
        encoding="utf-8",
    )
    assert done.returncode == 0, done.stdout + done.stderr
    assert f"{len(RULES)} files" in done.stdout


def test_there_are_rules():
    assert len(RULES) == 18


@pytest.mark.parametrize("rule", RULES, ids=lambda p: p.stem)
def test_a_rule_has_cases_and_names_a_playbook_rule_that_names_it(rule):
    text = rule.read_text(encoding="utf-8")
    assert "\ntests:\n" in text
    cited = re.search(r'^message: "(PROSE-\d+)\b', text, re.MULTILINE).group(1)
    entry = re.search(rf"^- \*\*{cited}\.\*\* .*$", PLAYBOOK, re.MULTILINE).group(0)
    assert f"`{rule.stem}`" in entry


def test_an_inline_flag_covers_its_own_pattern_only():
    """Vale joins a rule's tokens into one pattern, so an open `(?i)` spreads to the later ones."""
    for rule in RULES:
        tokens = rule.read_text(encoding="utf-8").partition("\ntokens:\n")[2]
        assert not re.search(r"\(\?[a-zA-Z]+\)", tokens.partition("\ntests:\n")[0]), rule.stem


def test_the_playbook_names_no_check_that_does_not_exist():
    named = set(re.findall(r"Countable[^(]*\(((?:`\w+`(?:, | and )?)+)", PLAYBOOK))
    checks = {check for group in named for check in re.findall(r"\w+", group)} - {"and"}
    assert checks and checks <= {rule.stem for rule in RULES}


def test_each_playbook_id_is_used_once():
    ids = re.findall(r"^- \*\*(PROSE-\d+)\.", PLAYBOOK, re.MULTILINE)
    assert len(ids) == len(set(ids)) == 53
