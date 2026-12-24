"""Tests that read the backlogs kit's own files: its templates and the make-public skill's
backlog template. They need the whole kit beside them, so they stay here and are not copied.
Run: python -m pytest skills/backlogs/scripts/test_kit_layout.py"""

import importlib.util
import os
import re
import shutil
import subprocess
import sys
import types

import pytest
import test_check_backlog
from test_check_backlog import (
    DEFERRED_NOTES,
    HEAD,
    NEED_HEAD,
    ON_HOLD_HEAD,
    ROW_TWO,
    SCRIPT,
    assert_only,
    backlog,
    checker_digest,
    run,
    run_script,
    with_on_hold,
)


def template_subs():
    """The guide's step 2 substitutions, and a declared checker edit.

    The declaration holds the script's hash worked out here, so these tests pass for a mutant of
    the script too, and the mutation run is not blinded by them.
    """
    sha = f"1234567.\nLocal edit: checker sha256 {checker_digest()}."
    subs = {"<project>": "demo", "<PREFIX>": "DM", "<prefix>": "dm", "<owner>": "o", "<repo>": "r"}
    return {**subs, "<sha>.": sha}


def test_script_tests_pass_when_copied_alone_with_the_script(tmp_path):
    # A repo that copies the script also copies its tests, and has none of the kit's other files.
    # Copy the two files into an empty folder and run the tests there; a failed copy fails here.
    here = SCRIPT.parent
    for name in ("check_backlog.py", "test_check_backlog.py"):
        shutil.copy(here / name, tmp_path / name)
    cmd = [sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider", "test_check_backlog.py"]
    done = subprocess.run(
        cmd, cwd=tmp_path, capture_output=True, text=True, encoding="utf-8", check=False
    )
    assert done.returncode == 0, done.stdout[-3000:] + done.stderr[-1000:]
    assert sorted(p.name for p in tmp_path.iterdir() if p.suffix == ".py") == [
        "check_backlog.py",
        "test_check_backlog.py",
    ]


def process_state():
    return sys.stdin, sys.stdout, sys.stderr, sys.argv, os.getcwd(), dict(os.environ)


def test_run_script_puts_everything_back_when_its_folder_does_not_exist(tmp_path):
    before = process_state()
    with pytest.raises(FileNotFoundError):
        run_script("demo", "DM", env={"EXTRA": "1"}, cwd=tmp_path / "missing")
    assert process_state() == before


def test_run_script_gives_the_script_the_callers_environment(tmp_path, monkeypatch):
    monkeypatch.setenv("FROM_CALLER", "kept")
    monkeypatch.setenv("CHECK_BACKLOG_PRIVATE_FILE", "never passed on")
    seen = {}

    def main(argv):
        seen.update(os.environ)
        return 0

    script = types.SimpleNamespace(main=main)
    monkeypatch.setattr(test_check_backlog, "_script_module", lambda: script)
    assert run_script(env={"EXTRA": "1"}, cwd=tmp_path) == (0, "")
    assert (seen["FROM_CALLER"], seen["EXTRA"]) == ("kept", "1")
    assert "CHECK_BACKLOG_PRIVATE_FILE" not in seen


def test_templates_followed_as_the_guide_says(tmp_path):
    assets = SCRIPT.parent.parent / "assets"
    subs = template_subs()
    first_row = (
        "| DM-1 | Start the backlog | agent | The three files, `demo-backlog.md` and two more. "
        "| Merge the seeding PR | The check passes |"
    )
    for kind in ("backlog", "archive", "notes"):
        text = (assets / f"project-{kind}.md").read_text(encoding="utf-8")
        for k, v in subs.items():
            text = text.replace(k, v)
        if kind == "backlog":
            text = text.replace("Next ID: DM-1", "Next ID: DM-2")
            ready = "## Ready to build\n\n" + HEAD
            text = text.replace(ready, ready + first_row + "\n")
        (tmp_path / f"demo-{kind}.md").write_text(text, encoding="utf-8")
    code, out = run_script("demo", "DM", tmp_path)
    assert code == 0, out


def filled_template(tmp_path, move_rules_to_top):
    assets = SCRIPT.parent.parent / "assets"
    subs = template_subs()
    for kind in ("backlog", "archive", "notes"):
        text = (assets / f"project-{kind}.md").read_text(encoding="utf-8")
        for k, v in subs.items():
            text = text.replace(k, v)
        if kind == "backlog" and move_rules_to_top:
            start = text.index("## How this file works")
            rules, text = text[start:], text[:start]
            text = text.replace("## Links", rules + "\n## Links", 1)
        (tmp_path / f"demo-{kind}.md").write_text(text, encoding="utf-8")
    return run_script("demo", "DM", tmp_path)


def test_template_has_its_rules_block_last_and_links_to_it_from_the_top():
    text = (SCRIPT.parent.parent / "assets" / "project-backlog.md").read_text(encoding="utf-8")
    headings = [ln for ln in text.split(chr(10)) if ln.startswith("## ")]
    assert headings[-1] == "## How this file works"
    assert "(#how-this-file-works)" in "".join(text.split(chr(10))[:6])


@pytest.mark.parametrize("move_rules_to_top", [False, True])
def test_template_passes_with_its_rules_block_at_either_end(tmp_path, move_rules_to_top):
    code, out = filled_template(tmp_path, move_rules_to_top)
    assert code == 0, out


def test_templates_carry_the_supported_format_marker():
    spec = importlib.util.spec_from_file_location("check_backlog", SCRIPT)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    for kind in ("backlog", "archive", "notes"):
        text = (SCRIPT.parent.parent / "assets" / f"project-{kind}.md").read_text(encoding="utf-8")
        assert f"<!-- backlog-format: {max(mod.SUPPORTED_FORMATS)} -->" in text.split(chr(10))[:2]


def test_make_public_rows_meet_the_current_layout_and_row_bar(tmp_path):
    spec = importlib.util.spec_from_file_location("check_backlog", SCRIPT)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    path = SCRIPT.parents[2] / "make-public" / "assets" / "make-public-backlog.md"
    problems = []
    tables = mod.parse_tables(path.read_text(encoding="utf-8"), path.name, problems)
    assert problems == [] and len(tables) == 2
    rows = []
    for table in tables:
        assert table["header"] == mod.OPEN_COLUMNS
        for line, cells in table["rows"][1:]:
            assert len(cells) == len(table["header"]), line
            rows.append(dict(zip(table["header"], cells, strict=True)))
    assert len(rows) > 20
    for row in rows:
        assert mod.sentence_count(row["Description"]) <= mod.MAX_SENTENCES, row["Item"]
    # Filled in with real IDs, the rows pass the whole check, in Needs definition.
    body = "".join(
        f"| XY-{i} | " + " | ".join(r[c] for c in mod.OPEN_COLUMNS[1:]) + " |" + chr(10)
        for i, r in enumerate(rows, start=2)
    )
    code, out = run(tmp_path, backlog(next_id=f"XY-{len(rows) + 2}", extra=body))
    assert code == 0, out


def test_template_keeps_outside_prs_off_the_board():
    text = (SCRIPT.parent.parent / "assets" / "project-backlog.md").read_text(encoding="utf-8")
    assert "An outside PR never edits a row while it is open" in text
    assert "one of our own open PRs" in text


def test_template_rules_block_is_self_contained():
    # A repo copies the template, so its rules can never point at a kit file the repo lacks.
    text = (SCRIPT.parent.parent / "assets" / "project-backlog.md").read_text(encoding="utf-8")
    rules = text[text.index("## How this file works") :]
    for needle in (
        "HOW-TO",
        "README",
        "SKILL.md",
        "the kit",
        "this kit",
        "check_backlog",
        "backlogs/",
    ):
        assert needle not in rules, needle


def test_template_rules_block_states_the_on_hold_rules():
    text = (SCRIPT.parent.parent / "assets" / "project-backlog.md").read_text(encoding="utf-8")
    rules = text[text.index("## How this file works") :]
    for needle in ("Ready: ", "Needs definition: ", "Features for review", "Features done"):
        assert needle in rules, needle


def test_template_rules_block_states_the_format_4_rules():
    text = (SCRIPT.parent.parent / "assets" / "project-backlog.md").read_text(encoding="utf-8")
    rules = text[text.index("## How this file works") :]
    for needle in (
        "Next step starts `Missing: `",
        "is listed under exactly one feature",
        "A Rows cell lists only open rows, never archived ones.",
        "Decide before measuring (optional)",
    ):
        assert needle in rules, needle


def test_notes_template_keeps_decisions_itself():
    text = (SCRIPT.parent.parent / "assets" / "project-notes.md").read_text(encoding="utf-8")
    assert "\n## Decisions\n" in text
    assert "docs/decisions" not in text


def test_template_with_its_overview_filled_in_passes(tmp_path):
    assets = SCRIPT.parent.parent / "assets"
    subs = template_subs()
    for kind in ("backlog", "archive", "notes"):
        text = (assets / f"project-{kind}.md").read_text(encoding="utf-8")
        for k, v in subs.items():
            text = text.replace(k, v)
        if kind == "backlog":
            start = text.index("<!-- Optional section: Overview")
            body = text.index("## Overview", start)
            end = text.index("-->", body)
            text = text[:start] + text[body:end] + text[end + len("-->") :]
            assert text.index("## Links") < text.index("## Overview") < text.index("Next ID")
        (tmp_path / f"demo-{kind}.md").write_text(text, encoding="utf-8")
    code, out = run_script("demo", "DM", tmp_path)
    assert code == 0, out


def template_on_hold_samples():
    """The template's commented On hold sample rows, filled in as a repo would fill them."""
    text = (SCRIPT.parent.parent / "assets" / "project-backlog.md").read_text(encoding="utf-8")
    samples = re.findall(r"^\| <PREFIX>-4[0-9] \|.*\|$", text, re.M)
    rows = []
    for n, row in enumerate(samples, start=3):
        row = re.sub(r"<PREFIX>-4[0-9]", f"XY-{n}", row)
        row = row.replace("YYYY-MM-DD", "2026-11-01").replace("<the runnable check>", "it runs")
        rows.append(row + "\n")
    return rows


def test_template_on_hold_samples_are_valid_rows(tmp_path):
    rows = template_on_hold_samples()
    assert len(rows) == 3, rows
    whos = [r.split("|")[3].strip() for r in rows]
    assert whos.count("agent") == 1 and whos.count("maintainer") == 2, whos
    lines = "".join(f"- XY-{n}: x\n" for n, w in enumerate(whos, start=3) if w == "maintainer")
    text = backlog(
        next_id="XY-6",
        ready=ROW_TWO,
        on_hold=ON_HOLD_HEAD + "".join(rows),
        needs=NEED_HEAD + lines + "\n",
    )
    code, out = run(tmp_path, text, notes=DEFERRED_NOTES)
    assert code == 0, out


def test_template_parked_sample_fails_without_its_deferred_line(tmp_path):
    rows = [r for r in template_on_hold_samples() if "| agent |" in r]
    assert len(rows) == 1, rows
    row = re.sub(r"XY-[0-9]+", "XY-3", rows[0], count=1).replace("Deferred line", "trigger line")
    code, out = with_on_hold(tmp_path, ON_HOLD_HEAD + row, notes=DEFERRED_NOTES)
    assert_only(code, out, "XY-3 in On hold has Who 'agent'")


def test_template_has_its_needs_section_between_next_id_and_in_progress():
    assets = SCRIPT.parent.parent / "assets"
    text = (assets / "project-backlog.md").read_text(encoding="utf-8")
    assert "\n## Needs the maintainer\n\n- none\n" in text
    head, tail = text.index("Next ID:"), text.index("## In progress")
    assert head < text.index("## Needs the maintainer") < tail


def test_how_to_start_has_a_resume_test_naming_the_six_gaps():
    text = (SCRIPT.parent.parent / "HOW-TO-START.md").read_text(encoding="utf-8")
    steps = text[text.index("## Steps for every path") : text.index("## A. New project")]
    audit = text[text.index("## Audit an existing backlog") : text.index("Known limits")]
    for part in (steps, audit):
        assert "resume test" in part.lower(), part[:80]
    test = text[text.index("### The resume test") :]
    test = test[: test.index("\n## ")]
    for gap in (
        "no PR or place",
        "cannot pass before",
        "an action, not a condition",
        "undefined",
        "stale",
        "held",
    ):
        assert gap in test, gap


def test_the_audit_checks_that_the_top_rows_still_serve_the_purpose():
    text = (SCRIPT.parent.parent / "HOW-TO-START.md").read_text(encoding="utf-8")
    audit = text[text.index("## Audit an existing backlog") : text.index("Known limits")]
    items = [line for line in audit.splitlines() if re.match(r"[0-9]+\. ", line)]
    parts = (
        "purpose",
        "last 25 merges",
        "top five Ready to build rows",
        "throw-away work",
        "churn",
        "polish placed ahead of a blocker",
        "no longer fits",
        "Cite a PR, a commit or a row",
    )
    assert any(all(part in item for part in parts) for item in items)


def test_the_next_rows_are_checked_after_each_finished_item():
    kit = SCRIPT.parent.parent
    text = (kit / "HOW-TO-START.md").read_text(encoding="utf-8")
    section = text[text.index("### After each finished item\n") :]
    section = section[: section.index("\n## ")]
    skill = (kit / "SKILL.md").read_text(encoding="utf-8")
    line = next(x for x in skill.splitlines() if x.startswith("- After each finished item"))
    for where in (section, line):
        for part in ("still needed", "still the most useful", "in the right order", "`Next rows:`"):
            assert part in where, part
    # The sync has to read the comment, or what the check found is lost.
    backlog_step = text[text.index("**Write the backlog step down**") :]
    step_6 = next(x for x in backlog_step.splitlines() if x.startswith("   6. "))
    assert "Apply each `Next rows:` comment" in step_6
    # Anyone can comment on a public repo, so only a maintainer's comment may change the board.
    assert "that a maintainer named in `AGENTS.md` posted" in step_6
    # Picked by when the comment was posted: one can come after the sync that read its PR.
    assert "after the commit the last sync names, unless an earlier sync already applied" in step_6
    assert "List the ones applied in the sync PR body" in step_6
    assert "reorder rows only within a feature" in section
    assert "copy the first two sentences of step 6 in this guide there first" in section


def test_format_versions_explain_why_the_resume_test_check_needs_no_bump():
    text = (SCRIPT.parent.parent / "HOW-TO-START.md").read_text(encoding="utf-8")
    versions = text[text.index("## Format versions") : text.index("## Renaming a prefix")]
    assert "- No bump for the resume-test check" in versions


def test_how_to_start_backlog_step_limits_syncs_to_one_a_day():
    text = (SCRIPT.parent.parent / "HOW-TO-START.md").read_text(encoding="utf-8")
    step = text[text.index("5. **Write the backlog step down**") :]
    step = step[: step.index("\n6. ")]
    assert "at most one sync PR per repo per day" in step


def template_rules_lines():
    text = (SCRIPT.parent.parent / "assets" / "project-backlog.md").read_text(encoding="utf-8")
    lines = text.split(chr(10))
    start = lines.index("## How this file works")
    end = next((i for i in range(start + 1, len(lines)) if lines[i].startswith("#")), len(lines))
    return lines[start:end]


def test_kit_rules_hashes_are_the_templates_block():
    spec = importlib.util.spec_from_file_location("check_backlog", SCRIPT)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    lines = template_rules_lines()
    assert sum(bool(mod.OPTIONAL_RULE.match(line)) for line in lines) == 1
    assert mod.rules_digests(lines, "<PREFIX>") == mod.RULES_SHA256
    # The previous block's hashes are the ones the block had before it last changed.
    assert len(mod.RULES_SHA256_PREVIOUS) == len(mod.RULES_SHA256)
    assert not mod.RULES_SHA256_PREVIOUS & mod.RULES_SHA256


def test_template_rules_block_names_its_kit_commit():
    lines = template_rules_lines()
    assert lines.count("Rules block from kphutt/skills backlogs at <sha>.") == 1


def test_the_row_bar_bars_a_promise_the_done_when_does_not_check():
    kit = SCRIPT.parent.parent
    guide = (kit / "HOW-TO-START.md").read_text(encoding="utf-8")
    readme = (kit / "README.md").read_text(encoding="utf-8").split(chr(10))
    homes = {
        "README.md": next(line for line in readme if line.startswith("13. Row bar.")),
        "SKILL.md": (kit / "SKILL.md").read_text(encoding="utf-8"),
        "template": next(x for x in template_rules_lines() if x.startswith("- Row bar.")),
        "guide": guide[guide.index("## The row bar") : guide.index("## Audit an existing")],
    }
    rule = "A Description may not promise more than its Done when checks. Split the rest into rows"
    assert [name for name, text in homes.items() if rule not in text] == []


def test_the_columns_rule_matches_the_templates_tables():
    kit = SCRIPT.parent.parent
    template = (kit / "assets" / "project-backlog.md").read_text(encoding="utf-8")
    columns = {}
    for part in template.split("\n## ")[1:]:
        head = re.search(r"^\| # \|.*$", part, re.M)
        if head:
            columns[part.split("\n")[0]] = head[0]
    base = columns.pop("Ready to build")
    assert columns.pop("Blocked") == base + " Since |"
    assert "In progress" in columns and set(columns.values()) == {base}
    readme = (kit / "README.md").read_text(encoding="utf-8")
    assert "the same columns, and Blocked and On hold add `Since`" in readme


def test_the_skills_description_names_no_tracker_product():
    text = (SCRIPT.parent.parent / "SKILL.md").read_text(encoding="utf-8")
    described = re.search(r"^description: (.+)$", text, re.M)[1]
    products = "asana|clickup|jira|linear|monday|notion|shortcut|trello"
    assert not re.search(rf"\b({products})\b", described, re.I)
    assert "another tracker" in described


def guide_text():
    return (SCRIPT.parent.parent / "HOW-TO-START.md").read_text(encoding="utf-8")


def between(text, start, end):
    text = text[text.index(start) :]
    return text[: text.index(end, len(start))]


def test_the_guide_never_counts_the_rules_that_hold_on_every_path():
    assert re.findall(r"^.*rules hold on every path:$", guide_text(), re.M) == [
        "These rules hold on every path:"
    ]


def test_the_guide_explains_its_words_for_tools_a_reader_may_not_have():
    text = guide_text()
    assert "alert routine" not in text and "reviewer binding" not in text
    first = text[: text.index("orient step") + len("orient steps)")]
    assert first.endswith("the steps a new session takes to find its next item (the orient steps)")


def test_a_done_item_goes_to_the_notes_and_never_becomes_a_row():
    text = guide_text()
    assert "A row for an item that is done" not in text
    assert "An item that is already done gets no row and no ID." in text


def test_a_baseline_read_may_run_before_the_plan_merges():
    section = between(guide_text(), "## Decide before measuring", "\n## ")
    assert "The first run is the first one with the change in place." in section
    assert "may both run before the plan merges" in section


def test_both_seed_steps_check_the_figures_in_the_notes_too():
    lines = [x for x in guide_text().splitlines() if "`chore(backlog): seed`" in x]
    assert len(lines) == 2
    for line in lines:
        assert "in each line of the notes file, against the source it cites" in line


def test_the_resume_test_is_the_bar_and_the_script_a_floor():
    section = between(guide_text(), "### The resume test", "\n## ")
    assert "This test is the bar, and the script is only a floor" in section
    assert "Whether each term is defined is checked by a person." in section
    kit = SCRIPT.parent.parent
    readme = (kit / "README.md").read_text(encoding="utf-8")
    script = between(readme, "## The check script", "\n## ")
    assert "The resume test is the bar, and this script is only a floor" in script
    assert "Whether each term is defined is checked by a person." in script


def test_the_audit_says_the_script_checks_ready_order():
    item = between(guide_text(), "\n19. Ready to build rows follow", "\n20. ")
    assert "Script." in item
    assert "Manual" not in item
    readme = (SCRIPT.parent.parent / "README.md").read_text(encoding="utf-8")
    rule = next(x for x in readme.splitlines() if x.startswith("15. Features"))
    assert "a Ready to build row out of the table's order" in rule


def test_setup_says_to_replace_the_kit_path_in_the_first_row():
    step = between(guide_text(), "\n2. **Copy the three templates**", "\n3. ")
    before_row = step[: step.index("| <PREFIX>-1 |")]
    assert (
        "replace `<kit>/scripts/check_backlog.py` with the script's path in your repo" in before_row
    )


def test_the_date_test_of_a_sync_reads_the_last_sync_not_the_setup_pr():
    agents = (SCRIPT.parents[3] / "AGENTS.md").read_text(encoding="utf-8")
    for text in (guide_text(), agents):
        assert "If that sync's commit date in UTC is today, stop here" in text
        assert "If its commit date" not in text


def test_the_readme_and_the_guide_agree_that_the_tests_are_optional():
    readme = (SCRIPT.parent.parent / "README.md").read_text(encoding="utf-8")
    assert "copies the tests too" not in readme
    assert "can copy the tests too. They are optional" in readme


def test_the_guide_names_the_tests_that_need_a_real_process():
    assert "drop those that need a real process" in guide_text()


def test_the_audit_defines_a_known_working_branch():
    item = next(x for x in guide_text().splitlines() if "is a known working branch" in x)
    assert "one with an open PR, or one that a Decision line in the notes file names" in item
    assert "Report a merged branch that is still on origin" in item


def test_the_first_sync_has_a_place_to_start_from():
    agents = SCRIPT.parents[3] / "AGENTS.md"
    for text in (guide_text(), agents.read_text(encoding="utf-8")):
        step = next(x for x in text.splitlines() if "Find the last sync:" in x)
        assert "this is the first sync: start from the setup PR's commit." in step


def test_the_first_row_can_be_done_before_its_pr_merges():
    row = next(x for x in guide_text().splitlines() if "| Start the backlog |" in x)
    cells = [cell.strip() for cell in row.strip().strip("|").split("|")]
    assert cells[4] == "Merge the seeding PR once the check passes on its branch"
    assert cells[5].startswith("On the seeding PR's branch, `python <kit>/scripts/")
    assert cells[5].endswith("` exits 0")


def test_the_guide_defines_its_kit_path_before_using_it():
    text = guide_text()
    assert text.index("`<kit>` on this page is the path to") == text.index("`<kit>")
    assert text.index("`<kit>` on this page is the path to") < text.index("<kit>/")


def test_the_guide_says_what_a_repo_that_copies_the_script_takes():
    text = between(guide_text(), "If you copy the script into your repo:", "\n\nEvery input")
    for part in (
        "`check_all_backlogs.py` if you have more than one backlog",
        "The tests are optional.** They need pytest.",
        "Drop `test_kit_layout.py`.",
        "The sample IDs and email addresses",
        "limits how many processes",
        "license header",
        "`Local edit: checker sha256` line",
    ):
        assert part in text, part


def test_the_kit_says_what_it_needs_and_what_to_do_without_gh():
    kit = SCRIPT.parent.parent
    readme = (kit / "README.md").read_text(encoding="utf-8")
    needs = next(x for x in readme.splitlines() if x.startswith("- Needs: "))
    assert "Python 3.10 or later" in needs and "`gh`" in needs
    calls = [x for x in guide_text().splitlines() if re.search(r"`gh [a-z]", x)]
    assert len(calls) == 3
    assert [x[:60] for x in calls if "ithout `gh`" not in x] == []
