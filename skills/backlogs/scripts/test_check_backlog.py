"""Tests for check_backlog.py. Run: python -m pytest scripts/test_check_backlog.py"""

import importlib.util
import os
import re
import subprocess
import sys
from pathlib import Path

import pytest

SCRIPT = Path(__file__).with_name("check_backlog.py")
HEAD = (
    "| # | Item | Who | Effort | Description | Next step | Done when |\n"
    "|---|---|---|---|---|---|---|\n"
)
BLOCKED = (
    "| # | Item | Who | Effort | Description | Next step | Done when | Since |\n"
    "|---|---|---|---|---|---|---|---|\n"
)
ARCHIVE_HEAD = (
    "| # | Closed | Item | What wrapped up | Shipped in | Release |\n|---|---|---|---|---|---|\n"
)
ARCHIVE = ARCHIVE_HEAD + '| <a id="xy-1"></a>XY-1 | 2026-01-01 | done | d | #1 | Unreleased |\n'
ROW_TWO = "| XY-2 | a | agent | S | d | n | it works |\n"
ROW_NINE = "| XY-9 | b | agent | S | d | n | ok |\n"
COMMENT_FINDING = "holds a table row"


def backlog(next_id="XY-3", ready="", blocked="", extra=""):
    return (
        f"Next ID: {next_id}\n\n## In progress\n\n{HEAD}\n## Blocked\n\n{BLOCKED}{blocked}\n"
        f"## Ready to build\n\n{HEAD}{ready}\n## Needs definition\n\n{HEAD}{extra}"
    )


def write_files(tmp_path, text, archive=ARCHIVE, notes="# p notes\n"):
    (tmp_path / "p-backlog.md").write_text(text, encoding="utf-8")
    (tmp_path / "p-archive.md").write_text(archive, encoding="utf-8")
    (tmp_path / "p-notes.md").write_text(notes, encoding="utf-8")


def run_script(*args):
    r = subprocess.run(
        [sys.executable, str(SCRIPT), *map(str, args)],
        capture_output=True,
        text=True,
        encoding="utf-8",
    )
    return r.returncode, r.stdout


def run(tmp_path, text, archive=ARCHIVE, notes="# p notes\n"):
    write_files(tmp_path, text, archive, notes)
    return run_script("p", "XY", tmp_path)


def test_clean(tmp_path):
    assert run(tmp_path, backlog(ready=ROW_TWO))[0] == 0


def test_missing_file(tmp_path):
    assert run(tmp_path, backlog(ready=ROW_TWO))[0] == 0
    (tmp_path / "p-notes.md").unlink()
    code, out = run_script("p", "XY", tmp_path)
    assert code == 2 and "missing:" in out and "p-notes.md" in out


def test_gap_in_sequence(tmp_path):
    ready = "| XY-3 | a | agent | S | d | n | ok |\n"
    code, out = run(tmp_path, backlog(next_id="XY-4", ready=ready))
    assert code == 1 and "IDs missing from both backlog and archive: [2]" in out


def test_low_next_id(tmp_path):
    code, out = run(tmp_path, backlog(next_id="XY-2", ready=ROW_TWO))
    assert code == 1 and "Next ID 2 is not above the highest ID 2" in out


def test_next_lines_disagree(tmp_path):
    code, out = run(tmp_path, backlog(ready=ROW_TWO) + "\nNext ID: XY-9\n")
    assert code == 1 and "'Next ID' lines disagree" in out


def test_blocks_without_blocked_by(tmp_path):
    ready = (
        "| XY-2 | a | agent | S | Blocks XY-3 | n | ok |\n| XY-3 | b | agent | S | d | n | ok |\n"
    )
    code, out = run(tmp_path, backlog(next_id="XY-4", ready=ready))
    assert code == 1 and "XY-2 says it blocks XY-3, which has no matching 'Blocked by XY-2'" in out


def test_blocks_with_blocked_by(tmp_path):
    ready = (
        "| XY-2 | a | agent | S | Blocks XY-3 | n | ok |\n"
        "| XY-3 | b | agent | S | Blocked by XY-2 | n | ok |\n"
    )
    assert run(tmp_path, backlog(next_id="XY-4", ready=ready))[0] == 0


def test_active_row_without_check(tmp_path):
    code, out = run(tmp_path, backlog(ready="| XY-2 | a | agent | S | d | n |  |\n"))
    assert code == 1 and "XY-2 in Ready to build has no Done when" in out


def test_renamed_column(tmp_path):
    text = backlog(ready=ROW_TWO).replace("Effort", "Size", 1)
    code, out = run(tmp_path, text)
    assert code == 1 and "has columns" in out and "Size" in out


def test_importable_without_running(tmp_path):
    spec = importlib.util.spec_from_file_location("check_backlog", SCRIPT)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)  # must not run or exit
    assert mod.main(["x", "p", "XY", str(tmp_path)]) == 2  # no files: fails closed


def test_usage_message():
    code, out = run_script()
    assert code == 2 and "usage: check_backlog.py <project> <PREFIX> [root]" in out


def test_bad_prefix_is_rejected_for_the_prefix(tmp_path):
    # Valid files first, so the prefix is the only thing wrong. Otherwise exit 2 could come
    # from the missing files and the test would pass for the wrong reason.
    write_files(tmp_path, backlog(ready=ROW_TWO))
    assert run_script("p", "XY", tmp_path)[0] == 0
    for bad in ("x-1", "X", "ABCD", "xy"):
        code, out = run_script("p", bad, tmp_path)
        assert code == 2 and "prefix must be two or three capital letters" in out
        assert "missing:" not in out


def test_templates_followed_as_the_guide_says(tmp_path):
    assets = SCRIPT.parent.parent / "assets"
    subs = {"<project>": "demo", "<PREFIX>": "DM", "<prefix>": "dm", "<owner>": "o", "<repo>": "r"}
    first_row = (
        "| DM-1 | Start the backlog | agent | M | The three files. "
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


def test_comment_spanning_a_table_row(tmp_path):
    stray = f"<!-- stray\n{ROW_NINE}-->\n"
    hidden = backlog(ready=ROW_TWO + stray + ROW_TWO.replace("XY-2", "XY-3"))
    code, out = run(tmp_path, hidden)
    assert code == 1 and COMMENT_FINDING in out


def test_comment_beside_a_table_is_fine(tmp_path):
    ok = backlog(ready=ROW_TWO + f"\n<!-- sample\n\n{ROW_NINE}\n-->\n")
    assert run(tmp_path, ok)[0] == 0


def test_unmarked_comment_with_a_row_is_a_finding(tmp_path):
    unmarked = backlog(ready=ROW_TWO + f"\n<!-- note\n\n{ROW_NINE}\n-->\n")
    code, out = run(tmp_path, unmarked)
    assert code == 1 and COMMENT_FINDING in out


def test_sample_word_on_the_next_line_is_not_a_marker(tmp_path):
    # A plain `<!--` followed by a line that starts "Sample" is not marked: the marker must be
    # on the opening line, so `\s*` crossing the newline would wrongly accept this.
    plain = backlog(ready=ROW_TWO + f"\n<!--\nSample note\n\n{ROW_NINE}\n-->\n")
    code, out = run(tmp_path, plain)
    assert code == 1 and COMMENT_FINDING in out


def test_marker_may_follow_spaces_or_tabs_on_the_same_line(tmp_path):
    ok = backlog(ready=ROW_TWO + f"\n<!--\tsample\n\n{ROW_NINE}\n-->\n")
    assert run(tmp_path, ok)[0] == 0


def test_comment_finding_does_not_hide_other_problems(tmp_path):
    stray = f"<!-- stray\n{ROW_NINE}-->\n"
    code, out = run(tmp_path, backlog(next_id="XY-2", ready=ROW_TWO + stray))
    assert code == 1 and COMMENT_FINDING in out and "Next ID 2 is not above" in out


SECTIONS = ["In progress", "Blocked", "Ready to build", "Needs definition"]


def drop_section(text, name):
    return re.sub(rf"^## {name}\n.*?(?=^## |\Z)", "", text, flags=re.M | re.S)


@pytest.mark.parametrize("name", SECTIONS)
def test_renamed_required_section_is_a_finding(tmp_path, name):
    text = backlog(ready=ROW_TWO).replace(f"## {name}\n", f"## {name} (renamed)\n")
    code, out = run(tmp_path, text)
    assert code == 1 and f"required section '{name}' is missing or renamed" in out
    assert "clean" not in out


@pytest.mark.parametrize("name", SECTIONS)
def test_removed_required_section_is_a_finding(tmp_path, name):
    text = drop_section(backlog(ready=ROW_TWO), name)
    assert f"## {name}\n" not in text
    code, out = run(tmp_path, text)
    assert code == 1 and f"required section '{name}' is missing or renamed" in out
    assert "clean" not in out


# Fail-closed structure checks: a missing, renamed or misshapen part must fail, never be skipped.

BLOCKED_ROW = "| XY-2 | b | agent | S | d | Waiting on: x | ok | 2026-01-02 |\n"


def ready_header(lines):
    """Replace the Ready to build table's header and separator with `lines`."""
    return backlog(ready=ROW_TWO).replace(
        "## Ready to build\n\n" + HEAD, "## Ready to build\n\n" + lines
    )


def test_blocked_row_with_since_is_clean(tmp_path):
    assert run(tmp_path, backlog(blocked=BLOCKED_ROW))[0] == 0


def test_escaped_pipe_in_a_cell_is_not_an_extra_column(tmp_path):
    ready = "| XY-2 | a | agent | S | uses a \\| pipe | n | ok |\n"
    code, out = run(tmp_path, backlog(ready=ready))
    assert code == 0, out


def test_short_row_in_ready_is_a_finding(tmp_path):
    code, out = run(tmp_path, backlog(ready="| XY-2 | a | agent | S | d | n |\n"))
    assert code == 1 and "XY-2 in Ready to build has 6 cells, its header has 7" in out


def test_long_row_is_a_finding(tmp_path):
    code, out = run(tmp_path, backlog(ready="| XY-2 | a | agent | S | d | n | ok | extra |\n"))
    assert code == 1 and "XY-2 in Ready to build has 8 cells, its header has 7" in out


def test_short_row_in_blocked_is_a_finding(tmp_path):
    code, out = run(tmp_path, backlog(blocked="| XY-2 | b | agent | S | d | n |  |\n"))
    assert code == 1 and "XY-2 in Blocked has 7 cells, its header has 8" in out


@pytest.mark.parametrize("since", ["", "soon", "2026-13-01"])
def test_blocked_row_without_since_is_a_finding(tmp_path, since):
    code, out = run(tmp_path, backlog(blocked=BLOCKED_ROW.replace("2026-01-02", since)))
    assert code == 1 and "XY-2 in Blocked has no Since date (YYYY-MM-DD)" in out


def test_done_when_is_found_by_header_name(tmp_path):
    # Swap the last two columns in every open table: the check must follow the header.
    text = backlog(ready="| XY-2 | a | agent | S | d |  | n |\n")
    text = text.replace("| Next step | Done when |", "| Done when | Next step |")
    code, out = run(tmp_path, text)
    assert code == 1 and "XY-2 in Ready to build has no Done when" in out


def test_header_renamed_in_every_table_is_a_finding(tmp_path):
    text = backlog(ready=ROW_TWO).replace("Done when", "Done")
    code, out = run(tmp_path, text)
    assert code == 1 and "section 'Ready to build' has columns" in out and "'Done'" in out


@pytest.mark.parametrize("bad", ["XY2", "ZZ-2", "XY-02", "XY-0", "see XY-2"])
def test_row_without_a_valid_id_is_a_finding(tmp_path, bad):
    code, out = run(tmp_path, backlog(ready=ROW_TWO + ROW_NINE.replace("XY-9", bad)))
    assert code == 1 and f"a row in Ready to build has no valid ID: {bad!r}" in out


def test_row_without_an_id_is_a_finding(tmp_path):
    row = "| | real work | agent | S | d | n | ok |\n"
    code, out = run(tmp_path, backlog(ready=ROW_TWO + row))
    assert code == 1 and "a row in Ready to build has no valid ID: ''" in out


def test_placeholder_rows_are_allowed_only_where_the_template_puts_them(tmp_path):
    placeholder = "| | Nothing blocked | | | | Waiting on: ... | | YYYY-MM-DD |\n"
    assert run(tmp_path, backlog(ready=ROW_TWO, blocked=placeholder))[0] == 0
    moved = backlog(ready=ROW_TWO + "| | Nothing blocked | | | | | |\n")
    code, out = run(tmp_path, moved)
    assert code == 1 and "a row in Ready to build has no valid ID: ''" in out


def test_short_separator_row_is_a_finding(tmp_path):
    code, out = run(tmp_path, ready_header(HEAD.splitlines()[0] + "\n|---|---|\n"))
    assert code == 1 and "separator row has 2 cells, its header has 7" in out


def test_missing_separator_row_is_a_finding(tmp_path):
    code, out = run(tmp_path, ready_header(HEAD.splitlines()[0] + "\n"))
    assert code == 1 and "has no separator row under its header" in out


def test_duplicate_section_is_a_finding(tmp_path):
    text = backlog(ready=ROW_TWO) + f"\n## Ready to build\n\n{HEAD}"
    code, out = run(tmp_path, text)
    assert code == 1 and "section 'Ready to build' appears 2 times" in out


def test_required_section_without_a_table_is_a_finding(tmp_path):
    text = backlog(ready=ROW_TWO).replace("## Needs definition\n\n" + HEAD, "## Needs definition\n")
    code, out = run(tmp_path, text)
    assert code == 1 and "section 'Needs definition' has 0 tables, expected 1" in out


def test_second_table_in_a_section_is_a_finding(tmp_path):
    second = "\n| # | Item |\n|---|---|\n| XY-3 | x |\n"
    code, out = run(tmp_path, backlog(next_id="XY-4", ready=ROW_TWO + second))
    assert code == 1 and "section 'Ready to build' has 2 tables, expected 1" in out


def test_table_after_the_open_sections_is_a_finding(tmp_path):
    late = f"\n## Done\n\n{HEAD}| XY-3 | x | a | S | d | n | |\n"
    code, out = run(tmp_path, backlog(next_id="XY-4", ready=ROW_TWO) + late)
    assert code == 1 and "a table in section 'Done' is outside the open sections" in out


def test_table_before_the_first_section_is_a_finding(tmp_path):
    early = "| XY-3 | x |\n|---|---|\n\n" + backlog(next_id="XY-4", ready=ROW_TWO)
    code, out = run(tmp_path, early)
    assert code == 1 and "a table before the first section is outside the open sections" in out


def test_indented_table_line_is_a_finding(tmp_path):
    indented = "  | XY-3 | b | a | S | d | n | |\n"
    code, out = run(tmp_path, backlog(next_id="XY-4", ready=ROW_TWO + indented))
    assert code == 1 and "starts with spaces before its '|'" in out


def test_line_continuing_a_table_is_a_finding(tmp_path):
    bare = "XY-3 | b | a | S | d | n |\n"
    code, out = run(tmp_path, backlog(next_id="XY-4", ready=ROW_TWO + bare))
    assert code == 1 and "continues the table above it without a blank line" in out


@pytest.mark.parametrize(
    "bad",
    [
        "Next ID: ZZ-9",
        "Next ID XY-9",
        "next id: XY-9",
        "Next ID: XY-09",
        "Next ID: XY-0",
        "**Next ID:** XY-9",
        "Next-ID: XY-9",
    ],
)
def test_malformed_next_id_line_is_a_finding(tmp_path, bad):
    code, out = run(tmp_path, backlog(ready=ROW_TWO) + f"\n{bad}\n")
    assert code == 1 and f"malformed Next ID line: {bad!r}" in out


def test_unclosed_comment_is_a_finding(tmp_path):
    text = backlog(ready=ROW_TWO).replace("## Needs definition", "<!-- note\n\n## Needs definition")
    code, out = run(tmp_path, text)
    assert code == 1 and "p-backlog.md: the HTML comment at line" in out and "never closes" in out


@pytest.mark.parametrize("kind", ["backlog", "archive", "notes"])
def test_empty_file_is_a_finding(tmp_path, kind):
    files = {"text": backlog(ready=ROW_TWO), "archive": ARCHIVE, "notes": "# p notes\n"}
    files["text" if kind == "backlog" else kind] = " \n"
    code, out = run(tmp_path, **files)
    assert code == 1 and f"p-{kind}.md is empty" in out


def test_archive_without_a_table_is_a_finding(tmp_path):
    ready = "| XY-1 | a | agent | S | d | n | ok |\n"
    code, out = run(tmp_path, backlog(next_id="XY-2", ready=ready), archive="# p archive\n")
    assert code == 1 and "p-archive.md has 0 tables, expected 1" in out


def test_archive_with_two_tables_is_a_finding(tmp_path):
    code, out = run(tmp_path, backlog(ready=ROW_TWO), archive=ARCHIVE + "\n" + ARCHIVE_HEAD)
    assert code == 1 and "p-archive.md has 2 tables, expected 1" in out


def test_archive_renamed_header_is_a_finding(tmp_path):
    code, out = run(tmp_path, backlog(ready=ROW_TWO), archive=ARCHIVE.replace("Closed", "Date"))
    assert code == 1 and "p-archive.md has columns" in out and "'Date'" in out


def test_archive_without_release_column_is_fine(tmp_path):
    archive = (
        "| # | Closed | Item | What wrapped up | Shipped in |\n|---|---|---|---|---|\n"
        '| <a id="xy-1"></a>XY-1 | 2026-01-01 | done | d | #1 |\n'
    )
    assert run(tmp_path, backlog(ready=ROW_TWO), archive=archive)[0] == 0


def test_archive_short_row_is_a_finding(tmp_path):
    archive = ARCHIVE_HEAD + "| XY-1 | 2026-01-01 | done | d | #1 |\n"
    code, out = run(tmp_path, backlog(ready=ROW_TWO), archive=archive)
    assert code == 1 and "XY-1 in p-archive.md has 5 cells, its header has 6" in out


def test_archive_row_without_a_valid_id_is_a_finding(tmp_path):
    archive = ARCHIVE + "| XY-x | 2026-01-01 | done | d | #1 | Unreleased |\n"
    code, out = run(tmp_path, backlog(ready=ROW_TWO), archive=archive)
    assert code == 1 and "a row in p-archive.md has no valid ID: 'XY-x'" in out


@pytest.mark.parametrize("closed", ["", "2026-02-30", "last week"])
def test_archive_row_without_a_closed_date_is_a_finding(tmp_path, closed):
    archive = ARCHIVE.replace("2026-01-01", closed)
    code, out = run(tmp_path, backlog(ready=ROW_TWO), archive=archive)
    assert code == 1 and "XY-1 in p-archive.md has no Closed date (YYYY-MM-DD)" in out


def test_unreadable_file_exits_2(tmp_path):
    write_files(tmp_path, backlog(ready=ROW_TWO))
    (tmp_path / "p-notes.md").write_bytes(bytes([0xFF, 0xFE]) + b" not utf-8")
    code, out = run_script("p", "XY", tmp_path)
    assert code == 2 and "p-notes.md is not valid UTF-8" in out


# Second pass: inputs that render one way and read another, and references that point nowhere.

FULLWIDTH_TWO = chr(0xFF12)


def test_unicode_digit_in_an_id_is_a_finding(tmp_path):
    bad = "XY-1" + FULLWIDTH_TWO
    code, out = run(tmp_path, backlog(ready=ROW_TWO + ROW_NINE.replace("XY-9", bad)))
    assert code == 1 and f"a row in Ready to build has no valid ID: '{bad}'" in out


def test_unicode_digit_in_next_id_is_a_finding(tmp_path):
    code, out = run(tmp_path, backlog(next_id="XY-" + FULLWIDTH_TWO, ready=""))
    assert code == 1 and f"malformed Next ID line: 'Next ID: XY-{FULLWIDTH_TWO}'" in out


def test_pipeless_table_is_a_finding(tmp_path):
    pipeless = "\nMore:\n\n# | Item\n---|---\nXY-1 | dup\n"
    code, out = run(tmp_path, backlog(ready=ROW_TWO, extra=pipeless))
    assert code == 1 and "is a table row that does not start with '|'" in out


def test_html_table_is_a_finding(tmp_path):
    html = "\n<table><tr><td>XY-1</td></tr></table>\n"
    code, out = run(tmp_path, backlog(ready=ROW_TWO, extra=html))
    assert code == 1 and "has an HTML table" in out


def ready_rows(*descriptions):
    return "".join(
        f"| XY-{i} | a | agent | S | {d} | n | ok |\n" for i, d in enumerate(descriptions, start=2)
    )


def test_blocked_by_a_missing_id_is_a_finding(tmp_path):
    code, out = run(tmp_path, backlog(ready=ready_rows("Blocked by XY-9")))
    assert code == 1 and "XY-2 says it is blocked by XY-9, which is not an open row" in out


def test_blocks_a_missing_id_is_a_finding(tmp_path):
    code, out = run(tmp_path, backlog(ready=ready_rows("Blocks XY-9")))
    assert code == 1 and "XY-2 says it blocks XY-9, which is not an open row" in out


def test_blocked_by_without_blocks_is_a_finding(tmp_path):
    code, out = run(tmp_path, backlog(next_id="XY-4", ready=ready_rows("d", "Blocked by XY-2")))
    assert (
        code == 1 and "XY-3 says it is blocked by XY-2, which has no matching 'Blocks XY-3'" in out
    )


def test_every_listed_id_is_checked(tmp_path):
    rows = ready_rows("Blocks XY-3, XY-4", "Blocked by XY-2", "d")
    code, out = run(tmp_path, backlog(next_id="XY-5", ready=rows))
    assert code == 1 and "XY-2 says it blocks XY-4, which has no matching 'Blocked by XY-2'" in out
    ok = ready_rows("Blocks XY-3, XY-4. Done", "Blocked by XY-2", "Blocked by XY-2")
    assert run(tmp_path, backlog(next_id="XY-5", ready=ok))[0] == 0


@pytest.mark.parametrize(
    "bad",
    [
        "blocks XY-3",
        "Blocks: XY-3",
        "Blocks XY-3 and XY-4",
        "BLOCKS XY-3",
        "Blocked-by XY-9",
        "Blocked on XY-9",
        "Depends on XY-9",
        "depends on XY-9",
    ],
)
def test_variant_blocks_syntax_is_a_finding(tmp_path, bad):
    rows = ready_rows(bad, "Blocked by XY-2", "Blocked by XY-2")
    code, out = run(tmp_path, backlog(next_id="XY-5", ready=rows))
    assert code == 1 and "XY-2 has a Blocks or Blocked by that is not" in out


def hidden_at_end(text):
    return text + "\n\n\n\n<!--\n| XY-5 | hidden | agent | S | d | n | x |\n-->\n"


@pytest.mark.parametrize("odd", ["\x0c\x0c\x0c", "   "])
def test_odd_line_breaks_do_not_hide_a_commented_row(tmp_path, odd):
    text = hidden_at_end(backlog(ready=ROW_TWO.replace("| d |", f"| d{odd} |")))
    code, out = run(tmp_path, text)
    assert code == 1 and COMMENT_FINDING in out


def test_comment_opener_in_a_code_span_is_not_a_comment(tmp_path):
    text = backlog(ready=ROW_TWO).replace(
        "Next ID: XY-3", "Use `<!--` here.\n\nNext ID: XY-1\n\nEnd with `-->`.\n\nNext ID: XY-3"
    )
    code, out = run(tmp_path, text)
    assert code == 1 and "'Next ID' lines disagree" in out


@pytest.mark.parametrize("opener", ["<!-->", "<!--->"])
def test_empty_comment_closes_itself(tmp_path, opener):
    text = backlog(ready=ROW_TWO).replace(
        "Next ID: XY-3", f"{opener}\n\nNext ID: XY-1\n\n<!-- x -->\n\nNext ID: XY-3"
    )
    code, out = run(tmp_path, text)
    assert code == 1 and "'Next ID' lines disagree" in out


def test_next_id_far_above_the_highest_is_a_finding(tmp_path):
    code, out = run(tmp_path, backlog(next_id="XY-50", ready=ROW_TWO))
    assert code == 1 and "Next ID 50 should be 3, one above the highest ID 2" in out


def test_empty_archive_anchor_is_a_finding(tmp_path):
    archive = ARCHIVE.replace('id="xy-1"', 'id=""')
    code, out = run(tmp_path, backlog(ready=ROW_TWO), archive=archive)
    assert code == 1 and 'XY-1 in p-archive.md needs the anchor <a id="xy-1"></a>' in out


def test_archive_row_without_an_anchor_is_a_finding(tmp_path):
    archive = ARCHIVE.replace('<a id="xy-1"></a>', "")
    code, out = run(tmp_path, backlog(ready=ROW_TWO), archive=archive)
    assert code == 1 and 'XY-1 in p-archive.md needs the anchor <a id="xy-1"></a>' in out


def test_wrong_backlog_anchor_is_a_finding(tmp_path):
    ready = ROW_TWO.replace("| XY-2 |", '| <a id="xy-9"></a>XY-2 |')
    code, out = run(tmp_path, backlog(ready=ready))
    assert code == 1 and "XY-2 in Ready to build has the anchor 'xy-9', expected 'xy-2'" in out
    ok = ROW_TWO.replace("| XY-2 |", '| <a id="xy-2"></a>XY-2 |')
    assert run(tmp_path, backlog(ready=ok))[0] == 0


def test_short_placeholder_row_is_a_finding(tmp_path):
    code, out = run(tmp_path, backlog(ready=ROW_TWO, blocked="| | Nothing blocked |\n"))
    assert code == 1 and "the placeholder row in Blocked has 2 cells, its header has 8" in out


def test_placeholder_beside_a_real_row_is_a_finding(tmp_path):
    placeholder = "| | Nothing blocked | | | | Waiting on: ... | | YYYY-MM-DD |\n"
    code, out = run(tmp_path, backlog(blocked=placeholder + BLOCKED_ROW))
    assert code == 1 and "Blocked has a placeholder row beside real rows" in out


def test_non_cp1252_finding_prints_on_a_cp1252_console(tmp_path):
    write_files(tmp_path, backlog(ready=ROW_TWO + ROW_NINE.replace("XY-9", "XY-" + chr(0x4E00))))
    r = subprocess.run(
        [sys.executable, str(SCRIPT), "p", "XY", str(tmp_path)],
        capture_output=True,
        env={**os.environ, "PYTHONIOENCODING": "cp1252"},
    )
    out = r.stdout.decode("utf-8", errors="replace")
    assert r.returncode == 1 and "has no valid ID" in out and "Traceback" not in r.stderr.decode()


@pytest.mark.parametrize("fence", ["```", "~~~", "   ```"])
def test_code_fence_is_a_finding(tmp_path, fence):
    text = backlog(ready=ROW_TWO).replace("## Blocked\n", f"{fence}\n## Blocked\n", 1)
    text = text.replace("## Ready to build\n", f"{fence}\n\n## Ready to build\n", 1)
    code, out = run(tmp_path, text)
    assert code == 1 and "starts a code fence, which can hide sections and rows" in out


@pytest.mark.parametrize("dash", ["-", "...", chr(0x2014)])
def test_punctuation_done_when_is_a_finding(tmp_path, dash):
    code, out = run(tmp_path, backlog(ready=ROW_TWO.replace("it works", dash)))
    assert code == 1 and "XY-2 in Ready to build has no Done when" in out


# Third pass: plain prose is not a finding, and near-miss shapes are.


def test_the_word_blocks_without_an_id_is_fine(tmp_path):
    ready = ROW_TWO.replace("| d |", "| Cache parsed code blocks. Blocked work waits. |")
    code, out = run(tmp_path, backlog(ready=ready))
    assert code == 0, out


def test_link_clause_in_brackets_is_fine(tmp_path):
    rows = ready_rows("Speeds up (Blocks XY-3, XY-4).", "Blocked by XY-2", "Blocked by XY-2")
    code, out = run(tmp_path, backlog(next_id="XY-5", ready=rows))
    assert code == 0, out


def test_html_table_in_a_code_span_is_fine(tmp_path):
    code, out = run(tmp_path, backlog(ready=ROW_TWO.replace("| d |", "| Drop `<table>` tags. |")))
    assert code == 0, out


def test_one_column_pipeless_table_is_a_finding(tmp_path):
    code, out = run(tmp_path, backlog(ready=ROW_TWO, extra="\nID |\n--- |\nXY-1 |\n"))
    assert code == 1 and "is a table row that does not start with '|'" in out
