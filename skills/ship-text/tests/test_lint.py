"""Tests for scripts/lint.py: which lines Vale reads, and that no failure reads as a clean run."""

import io
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

import lint
import pytest

SCRIPT = Path(lint.__file__)
DASH = chr(0x2014)
CUT = "# ------------------------ >8 ------------------------"
EXCLAIMED = "ShipText.Exclamation PROSE-38: no exclamation marks. Found in '{}'."

# One line that each rule must flag, sent through the wrapper.
FIRES = {
    "Apology": "Sorry about that. The path was wrong. Sorry again.",
    "Attribution": "Co-authored-by: Claude <noreply@anthropic.com>",
    "BareAdjectives": "The runner is more robust.",
    "Bold": "This is **important** text.",
    "ByHand": "I checked it by hand.",
    "Claims": "This is the fastest runner.",
    "Counts": "- Call `foo` before `bar` and `baz` in this run.",
    "Deadlines": "Please reply within two days.",
    "Exclamation": "It works!",
    "Hedges": "It may potentially fail.",
    "LGTM": "LGTM, merging.",
    "Labels": "Next: add a test.",
    "Leaks": "The file is in ~/code/project.",
    "Punctuation": f"One thing {DASH} and another.",
    "RightCall": "Keeping it is the right call.",
    "Slang": "It is fine imo.",
    "Standalone": "As discussed, the flag is gone.",
    "Thanks": "Thanks for the report. The fix is in. Thank you.",
}

# Phrases that a rule must flag each on its own, in any case.
PHRASES = {
    "BareAdjectives": "Cleaner, more efficient, more maintainable, more readable, more elegant, "
    "seamless, seamlessly, streamlined",
    "ByHand": "By hand",
    "Claims": "Unlike any, unlike every, unlike most, unlike other, unlike all",
    "Deadlines": "By Monday, by Tuesday, by Wednesday, by Thursday, by Friday, by Saturday, "
    "by Sunday, by tomorrow, by tonight, by EOD, by EOW, by next week, by end of day, "
    "by the end of the week, by the end of month",
    "Hedges": "Possibly, arguably, somewhat, perhaps, it seems, it appears that, to some extent, "
    "more or less",
    "RightCall": "The right call",
    "Slang": "IMHO, fwiw, tbh, tl;dr, ymmv, rtfm, afaik, afaict, iirc, btw, lol, gonna, wanna, "
    "kinda, sorta",
    "Standalone": "See ticket, as agreed, per our discussion, per the conversation, per the chat",
}


def checks(result):
    return [(a.line, a.check.removeprefix("ShipText.")) for a in result.alerts]


def run(*args, stdin=None, cwd=None, env=None):
    done = subprocess.run(
        [sys.executable, str(SCRIPT), *args], input=stdin, capture_output=True, cwd=cwd, env=env
    )
    return (
        done.returncode,
        done.stdout.decode("utf-8", "replace"),
        done.stderr.decode("utf-8", "replace"),
    )


def git(folder, *args):
    who = ["-c", "user.name=t", "-c", "user.email=t@example.com", "-c", "commit.gpgsign=false"]
    who += ["-c", "core.autocrlf=false", "-c", f"core.hooksPath={folder / 'no-hooks'}"]
    subprocess.run(["git", *who, *args], cwd=folder, check=True, capture_output=True)


@pytest.fixture
def repo(tmp_path):
    git(tmp_path, "init", "-q")
    return tmp_path


# Each rule reaches the caller.


@pytest.mark.needs_vale
@pytest.mark.parametrize("rule", PHRASES)
def test_each_phrase_of_a_rule_fires(rule):
    phrases = PHRASES[rule].split(", ")
    found = lint.lint_text("".join(f"We say {p} here.\n\n" for p in phrases)).alerts
    lines = [a.line for a in found if a.check == f"ShipText.{rule}"]
    assert lines == [2 * n + 1 for n in range(len(phrases))]


@pytest.mark.needs_vale
@pytest.mark.parametrize("rule", FIRES)
def test_each_rule_fires_through_the_wrapper(rule):
    assert rule in [check for _, check in checks(lint.lint_text(FIRES[rule] + "\n"))]


def test_every_rule_has_a_line_above():
    assert set(FIRES) == {p.stem for p in (lint.CONFIG.parent / "styles/ShipText").glob("*.yml")}


@pytest.mark.needs_vale
@pytest.mark.parametrize(
    ("text", "found"),
    [
        ("Run it from {}.", "/Users/" + "alice"),
        ("It lives in `{}`.", "/home/" + "alice"),
        ("Read {}/notes.txt.", "/home/" + "alice"),
        ("Run it from {}/x.", "/c/Users/" + "alice"),
        ("It lives in `{}`.", "/mnt/c/Users/" + "alice"),
        ("It lives in `{}`.", "/cygdrive/D/Users/" + "alice"),
        ("It lives in `{}`.", "/mnt/c/users/" + "alice"),
        ("It lives in `{}`.", "/home/" + "Alice"),
        ('Set `"{}\\x"` in it.', "C:" + r"\\Users" + "\\"),
        # A letter from the middle of the alphabet, a hyphen, a capital, and a name of one letter.
        ("Run it from {}.", "/Users/" + "mo-n"),
        ("Run it from {}.", "/Users/" + "Mo"),
        ("It lives in `{}`.", "/Users/" + "m"),
        ("Run it from {}.", "/home/" + "mo-n"),
        ("Run it from {}.", "/home/" + "Mo"),
        ("It lives in `{}`.", "/home/" + "m"),
        ("Run it from {}.", "/c/Users/" + "mo-n"),
        ("It lives in `{}`.", "/c/Users/" + "m"),
        ("Notes are in {}.", "~/my-notes"),
        ("Notes are in {}.", "~/n"),
        ("Read {}mo.", "C:" + "/Users/"),
        ("Read C:Users" + "\\mo.", None),
        ("See https://example.com{}.", None),
        ("See docs{}.", None),
        ("See https://example.com/c/Users/" + "alice.", None),
        ("See docs/c/Users/" + "alice.", None),
        ("See docs/mnt/c/Users/" + "alice.", None),
        ("See /cc/Users/" + "alice.", None),
    ],
)
def test_leaks_finds_a_home_folder_with_or_without_more_after_it(text, found):
    alerts = lint.lint_text(text.format(found or "/home/" + "intro") + "\n").alerts
    assert [a.check for a in alerts] == ["ShipText.Leaks"] * bool(found)
    assert not found or f"'{found}" in alerts[0].message


# The first word of these blocks is inline code, which Vale turns into `**`. It then looks for a
# mark after the next `**` in the file, and drops the alert.
UNPLACED = [
    "- `-v` prints more. Use it\n  once{} it grows.\n- `**/*.md` matches every page.\n",
    "- `-v` prints\n  `more`{} it grows.\n- `**/*.md` matches every page.\n",
    "> `x` is one. Use it\n> once{} it *every* time.\n",
]


@pytest.mark.needs_vale
@pytest.mark.parametrize("text", UNPLACED)
@pytest.mark.parametrize("mark", [";", "!", DASH, f" {DASH}", chr(0x2013), " --"])
def test_a_mark_in_a_block_that_starts_with_inline_code_is_found(text, mark):
    rule = "Exclamation" if mark == "!" else "Punctuation"
    assert checks(lint.lint_text(text.format(mark))) == [(2, rule)]


@pytest.mark.needs_vale
def test_every_mark_is_reported_once():
    text = "One; two.\n\n- `a` b\n  c; d; e\n- `**` f; 5%; g\n\n| `h`; i |\n|---|\n| j; k |\n"
    alerts = lint.lint_text(text).alerts
    near = ["One; two.", "c; d;", "d; e", "f; 5%;", "5%; g", "*; i", "j; k"]
    assert sorted(a.message.split("Found in ")[1] for a in alerts) == sorted(
        f"'{words}'." for words in near
    )


def test_a_listed_finding_is_left_out_as_often_as_it_was_placed():
    def alert(line, message, check="ShipText.X"):
        return {"Line": line, "Check": check, "Message": message}

    listed = "".join(f"\x1e{m}" for m in ("a", "b", "a", "c"))
    found = [alert(3, listed), alert(5, "a"), alert(4, "c", "ShipText.Y"), alert(9, "b")]
    assert lint.parse(json.dumps({"stdin.md": found})) == [
        (3, "ShipText.X", "a"),
        (3, "ShipText.X", "c"),
        (4, "ShipText.Y", "c"),
        (5, "ShipText.X", "a"),
        (9, "ShipText.X", "b"),
    ]


# Which lines are read.


def test_lines_are_split_as_git_splits_them():
    assert lint.split_lines("a\r\nb\x0cc\u2028d\n\n") == ["a", "b\x0cc\u2028d", ""]
    assert lint.split_lines("a\nb") == ["a", "b"]
    assert lint.split_lines("") == []


def test_an_unpicked_line_keeps_only_its_structure():
    lines = ["- item!", "  > 1. quote!", "## head!", "", "plain!", "kept!"]
    p = lint.PLACEHOLDER
    assert lint.blank_outside(lines, {6}) == f"- {p}\n  > 1. {p}\n## {p}\n\n{p}\nkept!\n"


def test_an_unpicked_line_keeps_all_its_markers():
    p = lint.PLACEHOLDER
    for line in ("- 10. ", "> - > 2) ", "\t* + #\t", "- ", ">>", "###### ", "123456789. "):
        assert lint.blank_outside([line + "word!"], set()) == f"{line}{p}\n"
    for line in ("-", "10.", "- 1)", "> ", ">", "#", "- ## ", " \t"):
        assert lint.blank_outside([line], set()) == f"{line}\n"
    for line in ("-word", "10.word", "1234567890. x", "#word", "####### x", "a - b", "**x**"):
        assert lint.blank_outside([line], set()) == f"{p}\n"


@pytest.mark.needs_vale
@pytest.mark.parametrize(
    "text",
    [
        "- 10. a\n\n      It works!\n",
        "10.\n    a\n\n    It works!\n",
        "- > 10. a\n  >\n  >     So!\n",
    ],
)
def test_a_line_picked_from_a_nested_list_is_read_as_text(text):
    last = text.count("\n")
    result = lint.lint_text(text, {last})
    assert (checks(result), result.read) == ([(last, "Exclamation")], 1)


@pytest.mark.parametrize(
    "text", ["<div>\n-     So!\n", "<div>\n```\nSo!\n", "<div>\n- a\n-     So!\n</div>\n"]
)
def test_a_picked_line_that_reads_as_code_on_its_own_is_refused(monkeypatch, text):
    calls = fake_vale(monkeypatch)
    n = next(n for n, line in enumerate(text.split("\n"), 1) if "So" in line or "`" in line)
    with pytest.raises(lint.CannotCheck) as caught:
        lint.lint_text(text, {n, n + 1}, "a.md")
    assert str(caught.value) == (
        f"a.md:{n}: reads as code without the lines around it. Indent it less"
    )
    assert not calls
    assert lint.lint_text(text, None).alerts == []


def test_a_picked_line_of_code_is_not_refused(monkeypatch):
    fake_vale(monkeypatch)
    assert lint.lint_text("One.\n\n    code\n", {3}).read == 0
    assert lint.lint_text("<div>\n-     So!\n\nTwo.\n", {4}).read == 1


@pytest.mark.needs_vale
def test_only_picked_lines_are_flagged_and_keep_their_numbers():
    result = lint.lint_text("- One!\n\n  Two!\n\nThree!\n", {3})
    assert checks(result) == [(3, "Exclamation")]
    assert (result.read, result.skipped) == (1, 0)


@pytest.mark.needs_vale
def test_fenced_code_is_not_read_and_the_text_after_it_is():
    result = lint.lint_text("Fine.\n\n```\nno!\n```\n\nBad!\n")
    assert checks(result) == [(7, "Exclamation")]
    assert (result.read, result.skipped, result.fence_left_open) == (4, 3, False)


def test_a_commit_message_leaves_out_gits_notes_and_the_diff():
    message = "Title\n\n## Mine\n# git's note\n# --- >8 ---\nBody\n"
    assert lint.commit_message(f"{message}{CUT}\ndiff\n{CUT}\n") == (message, {1, 2, 3, 6})
    assert lint.commit_message(message) == (message, {1, 2, 3, 6})


@pytest.mark.parametrize("mark", [";", "%", "//", "-- "])
def test_a_commit_message_is_read_with_the_mark_git_uses(mark):
    message = f"Title\n{mark} a note\n# mine\n{mark}{mark} mine\n{CUT}\nBody\n"
    cut = f"{mark} {CUT[2:]}\ndiff\n"
    assert lint.commit_message(message + cut, mark) == (message, {1, 3, 4, 5, 6})


@pytest.mark.parametrize(
    ("settings", "mark"),
    [
        ([], "#"),
        ([("core.commentChar", ";")], ";"),
        ([("core.commentString", "//")], "//"),
        ([("core.commentChar", "auto"), ("core.commentString", "%")], "%"),
    ],
)
def test_the_comment_mark_comes_from_gits_settings(repo, monkeypatch, settings, mark):
    monkeypatch.setenv("GIT_CONFIG_GLOBAL", str(repo / "none"))
    monkeypatch.setenv("GIT_CONFIG_NOSYSTEM", "1")
    monkeypatch.chdir(repo)
    for name, value in settings:
        git(repo, "config", name, value)
    assert lint.comment_mark("msg") == mark


@pytest.mark.parametrize("mark", ["auto", "Auto", ""])
def test_a_comment_mark_that_is_not_known_is_exit_2(monkeypatch, capsys, tmp_path, mark):
    (tmp_path / "msg").write_text("Title\n", encoding="utf-8")
    monkeypatch.chdir(tmp_path)
    settings = f"[core]\n\tcommentString = ;\n\tcommentChar = {mark}\n"
    (tmp_path / "settings").write_text(settings, encoding="utf-8")
    monkeypatch.setenv("GIT_CONFIG_GLOBAL", str(tmp_path / "settings"))
    assert lint.main(["--commit-msg", "msg"]) == 2
    assert capsys.readouterr().err == (
        f"CANNOT CHECK: msg: git's core.commentChar is {mark!r}, which doesn't say what git's own "
        "lines start with. Set it to one mark, such as `#`\n"
    )


def test_git_settings_that_cannot_be_read_are_exit_2(monkeypatch):
    def failed(cmd, **_kwargs):
        return subprocess.CompletedProcess(cmd, 128, b"", b"fatal: bad \xff")

    monkeypatch.setattr(lint, "_run", failed)
    with pytest.raises(lint.CannotCheck) as caught:
        lint.comment_mark("msg")
    assert str(caught.value) == "msg: git config failed: fatal: bad \ufffd"


@pytest.mark.needs_vale
def test_a_diff_under_another_comment_mark_is_not_the_messages(repo):
    git(repo, "config", "core.commentChar", ";")
    text = f"Fix it\n\n; Yes!\n; {CUT[2:]}\ndiff!\n"
    (repo / "msg").write_text(text, encoding="utf-8")
    assert run("--commit-msg", "msg", cwd=repo)[0] == 0
    (repo / "msg").write_text(
        text.replace("it", "it\n\n```\na\n```\nIt works!", 1), encoding="utf-8"
    )
    assert run("--commit-msg", "msg", cwd=repo)[0] == 1


@pytest.mark.needs_vale
def test_a_fence_in_the_diff_under_a_commit_message_is_not_the_messages(tmp_path):
    path = tmp_path / "msg"
    path.write_text(f"Fix it\n\n{CUT}\ndiff\n ```\n+no!\n", encoding="utf-8")
    assert run("--commit-msg", str(path))[0] == 0
    path.write_text(f"Fix it!\n\n```\n{CUT}\n ```\n", encoding="utf-8")
    assert run("--commit-msg", str(path))[0] == 1


@pytest.mark.needs_vale
@pytest.mark.parametrize(
    ("subject", "marks"),
    [
        ("feat!: drop it", []),
        ("feat(api)!: drop it", []),
        ("fixup! feat!: drop it", []),
        ("feat!: it works!", ["works!"]),
        ("fixup! it works!", ["works!"]),
    ],
)
def test_a_commit_subject_may_hold_the_marks_that_tools_read(tmp_path, subject, marks):
    path = tmp_path / "msg"
    path.write_text(f"{subject}\n\nThe flag did nothing.\n", encoding="utf-8")
    code, out, _ = run("--commit-msg", str(path))
    assert (code, out.count("PROSE-38")) == (len(marks), len(marks))
    assert all(EXCLAIMED.format(mark) in out for mark in marks)


# Text that Vale would skip.

CONTROLS = [
    "<!-- vale off -->",
    "<!--vale off-->",
    "<!--\tvale off\t-->",
    "<!--\nvale off\n-->",
    "<!--\n\nvale off\n\n-->",
    "<!-- vale off --!>",
    "<!-- vale on -->",
    "<!-- vale ShipText.Exclamation = NO -->",
    "<!-- vale ShipText = NO -->",
    "<!-- vale style = Other -->",
    "<!-- vale styles = Other -->",
    '<!-- vale ShipText.Slang["imo"] = NO -->',
    "<!--&#118;ale off-->",
    "<!--&#10;vale off-->",
    "Words, then <!-- vale off -->",
    "> <!-- vale off -->",
    "> <!--\n> vale off\n> -->",
    "- <!-- vale off -->",
    "- <!--\n  vale off\n  -->",
    "# Title <!-- vale off -->",
    "| a |\n|---|\n| <!-- vale off --> |",
    "<div>\n<!-- vale off -->\n</div>",
    "<div>\n`<!-- vale off -->`\n</div>",
    "<div>\n</ vale off>\n</div>",
    "<div>\n<!vale off>\n</div>",
    "<div>\n<! vale off>\n</div>",
    r"\`<!-- vale off -->\`",
]
SWALLOWS = [
    "<pre>",
    "<PRE lang='x'>",
    "<script>",
    "<style>",
    "<noscript>",
    "<iframe>",
    "<data>",
    "Words <pre> words",
    "Words <b title='a`'><pre> and `code`",
    r"Words \`<pre>\`",
    "`a` <pre> `b`",
    "`a\nb` <pre> `c`",
    "`a\n- b <pre> `c",
    '<div class="code">',
    '<div id="x" CLASS="wide pre">',
    "<div class=&#99;ode>",
    "<span\nclass='problematic'>",
    "<!--",
    "<!-- a > b",
    "<div><!--",
    "Words <!-- words",
    '<div title="x>',
    "<div>a <b title='x></div>",
    "<div",
    "<div>\n`<pre>`\n</div>",
    "Words <b title='<pre>' words",
]
HARMLESS = [
    "```html\n<!-- vale off -->\n<pre>\n<!--\n```",
    "- ~~~\n  <!-- vale off -->\n  ~~~",
    "Use `<pre>` or `<!--` here.",
    "Use ``a ` <pre>`` here.",
    "Use ``a` <pre> `b`` here.",
    "A `code\nspan` that wraps.",
    r"Use `\` and `<pre>` here.",
    "<!-- valet parking -->",
    "<!-- A note with <pre> in it -->",
    "<!-- a -->\n\n<!--\nb\n\nc <pre>\n-->",
    "Words.\n\n    <pre>",
    "$$ a < b $$",
    "1 < 2, a <- b and x <y",
    '<p align="center">\n<img src="a.png"\n alt="A > B">\n</p>',
    '<div class="code-wide encoded">A</div>',
    "<data-table>A</data-table>",
    "A <kbd>key</kbd> and <https://example.com/pre>.",
    "</pre>",
]


@pytest.mark.parametrize("text", CONTROLS + SWALLOWS)
def test_text_vale_would_skip_is_refused_with_its_line(monkeypatch, text):
    calls = fake_vale(monkeypatch)
    with pytest.raises(lint.CannotCheck) as caught:
        lint.lint_text(f"One.\n\n{text}\n\nTwo!\n", name="a.md")
    first = 3
    last = first + text.count("\n")
    where = re.match(r"a\.md:(\d+): `<[^\n]*` can hide text from the rules\. ", str(caught.value))
    assert where and first <= int(where.group(1)) <= last
    assert not calls


@pytest.mark.parametrize("text", HARMLESS)
def test_text_that_hides_nothing_is_let_through(monkeypatch, text):
    fake_vale(monkeypatch)
    assert lint.lint_text(f"One.\n\n{text}\n\nTwo.\n").alerts == []


@pytest.mark.needs_vale
@pytest.mark.parametrize("text", HARMLESS)
def test_vale_reads_on_after_text_that_hides_nothing(text):
    result = lint.lint_text(f"One.\n\n{text}\n\nTwo!\n")
    assert (text.count("\n") + 5, "Exclamation") in checks(result)


@pytest.mark.parametrize(
    ("text", "said"),
    [
        ("One.\n\nTwo\nthree <!--\n  vale off --> four.\n", "a.md:4: `<!-- vale off -->`"),
        ("One.\nTwo <!-- three\nfour\n", "a.md:2: `<!--`"),
        ("One.\n\n<div>\n<b\ntitle='x>\n</div>\n", "a.md:4: `<b title=`"),
        ("One.\n\nTwo\n<pre>\n", "a.md:4: `<pre>`"),
        ("One\n<span\nclass='code'>\n", "a.md:2: `<span class='code'>`"),
        ("One `two\nthree <pre> four`\n", "a.md:2: `<pre>`"),
        (f"<pre title='{'x' * 60}'>\n", f"a.md:1: `<pre title='{'x' * 28}`"),
        ("&#10;\n<!-- vale off -->\n", "a.md:2: `<!-- vale off -->`"),
        ("\n<!-- vale off -->\n", "a.md:2: `<!-- vale off -->`"),
    ],
)
def test_a_refusal_names_the_line_and_shows_the_start_of_what_it_found(text, said):
    with pytest.raises(lint.CannotCheck) as caught:
        lint.lint_text(text, name="a.md")
    assert str(caught.value) == (
        f"{said} can hide text from the rules. Take it out, or show it in a fenced code block"
    )


LONG = " ".join(f"word{n}" for n in range(61)) + "."


@pytest.mark.needs_vale
@pytest.mark.parametrize(
    "text",
    [
        "Intro.\n\n\t<!-- start",
        "- Item.\n\n        <!-- start",
        "1. Run it:\n\n       <!-- start",
        "- One.\n  - Two.\n\n        <!-- start",
        "- One.\n  - Two.\n\n  Text.\n\n      <!-- start",
        "-\tItem.\n\n\t\t<!-- start",
        "- Item.\n\nText.\n\n    <!-- start",
        "- Item\nwraps.\n\n      <!-- start",
        "-\n\n    <!-- start",
        "- Item.\n</details>\n\n    <!-- start",
        "- Text\n  -\nmore\n\n    <!-- start",
        "Use `<!--` here.",
        r"Use \<!-- here.",
        "<img alt='<!--'>",
        "A ` b\n<!-- c -->\nd `",
        "- a `\n- b `",
        "    a `",
        "<div>\na `\n</div>",
    ],
)
@pytest.mark.parametrize("end", ["", "\n\n-->"])
def test_no_mark_hides_the_items_after_it_from_counts(text, end):
    found = lint.lint_text(f"{text}\n\n- {LONG}\n\n# Two\n\n- {LONG}{end}\n").alerts
    first = text.count("\n") + 3
    assert [a.line for a in found if a.check == "ShipText.Counts"] == [first, first + 4]


@pytest.mark.needs_vale
@pytest.mark.parametrize(
    "text",
    [
        f"- A ` b\n  <div>\n  {LONG} `",
        f"- </p>\n  # {LONG}",
        f"- </p>\n  | {LONG}",
        f"- A\n       > {LONG}",
        f"- A\n  #{LONG}",
        f"- A <!--> {LONG} <!-- b -->",
    ],
)
def test_counts_reads_text_after_a_mark_that_is_only_a_mark(text):
    assert "Counts" in {check for _, check in checks(lint.lint_text(text + "\n"))}


@pytest.mark.needs_vale
@pytest.mark.parametrize(
    "text",
    [f"- A\n  <!-- `\n  {LONG}\n  -->", f"- A <!-- {LONG} -->", f"- A\n\n  > {LONG}"],
)
def test_counts_reads_no_comment_or_quote(text):
    assert lint.lint_text(text + "\n").alerts == []


@pytest.mark.parametrize(
    ("text", "want"),
    [
        ("a <!-- ` <!-- --> b", "a <!-- ` <!-- --> b"),
        ("a `<!-- b` ` c", "a `＜!-- b` ｀ c"),
        ("a ` b\n\nc ` d", "a ｀ b\n\nc ｀ d"),
        ("a `b\nc` d `", "a `b\nc` d ｀"),
        ("a `b`\nc <!-- ` --> d `e` f", "a `b`\nc <!-- ` --> d `e` f"),
        ("a\n    # b\n    > c\n    | d", "a\n    ＃ b\n    ＞ c\n    | d"),
        ("<p>\n# `a`\n| > b\n<!-- ` -->", "<p>\n＃ ｀a｀\n｜ > b\n<!-- ` -->"),
        ("> <p>\n> `a", "> <p>\n> ｀a"),
        ("<b title='`<!--'>", "<b title='｀＜!--'>"),
        ("# a\n# b\n> c", "# a\n# b\n> c"),
        ("<p>\n<i\n >a</i\n\t>\n> b", "<p>\n<i\n _>a</i>\n\t\u00a0\n＞ b"),
        ("a <i\n    >b</i\n    > c", "a <i\n    _>b</i>\n    \u00a0 c"),
    ],
)
def test_marks_that_do_nothing_get_a_look_alike(monkeypatch, text, want):
    sent = []
    monkeypatch.setattr(lint, "run_vale", lambda lines, keep: sent.extend(lines) or [])
    lint.lint_text(text + "\n")
    assert "\n".join(sent) == want


def test_a_message_shows_the_real_mark_for_a_look_alike(monkeypatch):
    found = {"Line": 1, "Check": "ShipText.X", "Message": "＜＞＃｜｀＄Ｘ"}
    fake_vale(monkeypatch, out=json.dumps({"a": [found]}, ensure_ascii=False))
    assert [a.message for a in lint.lint_text("a\n").alerts] == ["<>#|`$Ｘ"]


# Vale skips what it takes for math, and shows nothing for it.
MATH = [
    "$$ x! $$",
    "$$x!$$  ",
    "$$X$$",
    "-\t$$\n    x!\n    $$",
    "1)  $$\n\tx!\n\t$$",
    "$$\nx! = 1\n$$",
    "$$ x!\ny! $$",
    "$$\nx!\n$$ {#eq-one}",
    r"$$ a \$$ b! $$",
    "- $$\n  x!\n  $$",
    "> $$\n> x!\n> $$",
    "Words\n$$ x! $$",
]
# (text, the line of it that opens the math)
NOT_MATH = [
    ("$$ holds the process ID; imo!", 1),
    ("The shell variable\n$$ holds the ID; imo!", 2),
    ("$$x$$ is the cost. The fastest runner!", 1),
    ("$$x$$ {is imo!}", 1),
    ("$$\nx\n$$ is imo!", 1),
    ("$$ x $$\n$$ imo!", 2),
    ("$$\nx\n\nimo! $$", 1),
    ("$$$$\nimo!", 1),
    (r"$$ x \$$", 1),
    ("- $$\n- imo! $$", 1),
    ("> $$\nimo! $$", 1),
    ("$$\nimo!\n> $$", 1),
    ("-\t$$\n   imo! $$", 1),
    ("10)  $$\n\timo! $$", 1),
    ("$$\n# imo! $$", 1),
    ("- a\n\n  $$\nimo! $$", 3),
]


@pytest.mark.parametrize("text", MATH)
def test_math_that_ends_is_not_sent_and_the_lines_around_it_are(monkeypatch, text):
    calls = fake_vale(monkeypatch)
    result = lint.lint_text(f"One.\n\n{text}\n\nTwo.\n")
    sent = calls[-1][1]["input"].decode()
    assert "One." in sent and "Two." in sent and "!" not in sent
    math = text.count("\n") + 1 - text.startswith("Words")
    assert (result.skipped, sent.count("\n")) == (math, text.count("\n") + 5)


@pytest.mark.parametrize(("text", "line"), NOT_MATH)
def test_math_with_no_end_or_text_after_it_is_refused(monkeypatch, text, line):
    calls = fake_vale(monkeypatch)
    with pytest.raises(lint.CannotCheck) as caught:
        lint.lint_text(f"One.\n\n{text}\n\nTwo.\n", name="a.md")
    assert str(caught.value) == (
        f"a.md:{line + 2}: `$$` opens math here, and nothing ends it or text follows its end. "
        "Put the `$$` in inline code, or end the math on a line of its own"
    )
    assert not calls


@pytest.mark.parametrize("text", ["```\n$$ x\n```", "Words $$ x", "# $$ x", "    $$ x", "`$$` x"])
def test_two_dollar_signs_that_open_no_math_are_let_through(monkeypatch, text):
    fake_vale(monkeypatch)
    assert lint.lint_text(f"One.\n\n{text}\n\nTwo.\n").alerts == []


def test_math_is_seen_on_the_first_line_and_the_last(monkeypatch):
    fake_vale(monkeypatch)
    assert lint.lint_text("$$ x $$").skipped == 1
    with pytest.raises(lint.CannotCheck, match=r":1: `\$\$` opens"):
        lint.lint_text("$$ x\ny")


def test_only_math_that_takes_a_picked_line_is_refused(monkeypatch):
    fake_vale(monkeypatch)
    text = "One.\n\n$$ a\nb\nc\n\nTwo.\n"
    assert lint.lint_text(text, {1, 2, 6, 7}).alerts == []
    for n in (3, 4, 5):
        with pytest.raises(lint.CannotCheck, match=r":3: `\$\$` opens"):
            lint.lint_text(text, {n})


@pytest.mark.needs_vale
@pytest.mark.parametrize(
    ("text", "code"),
    [("$$ is it; imo!\n", 2), ("$$x$$ is it; imo!\n", 2), ("$$\nx!\n$$\n", 0)],
)
def test_text_after_math_is_not_passed_over(tmp_path, text, code):
    (tmp_path / "a.md").write_text("One.\n\n" + text, encoding="utf-8", newline="\n")
    assert run("a.md", cwd=tmp_path)[0] == code


@pytest.mark.needs_vale
@pytest.mark.parametrize(
    "text",
    ['Set "$HOME" first. It works! Then "$PATH".', "$5 is fine. It works! It costs 5$ now."],
)
def test_text_between_two_dollar_signs_is_read(text):
    assert checks(lint.lint_text(text + "\n")) == [(1, "Exclamation")]


def test_vale_is_never_given_a_dollar_sign_and_findings_show_it(monkeypatch):
    out = {"a": [{"Line": 1, "Check": "ShipText.X", "Message": "\uff04A"}]}
    calls = fake_vale(monkeypatch, out=json.dumps(out, ensure_ascii=False))
    assert [a.message for a in lint.lint_text("$A and $B\n").alerts] == ["$A"]
    assert calls[-1][1]["input"].decode() == "\uff04A and \uff04B\n"


@pytest.mark.parametrize("text", ["A ```x``` b", "````x```` b"])
def test_three_backticks_inside_a_line_are_refused(monkeypatch, text):
    fake_vale(monkeypatch)
    with pytest.raises(lint.CannotCheck) as caught:
        lint.lint_text(f"One.\n{text}\n", name="a.md")
    assert str(caught.value) == (
        "a.md:2: Vale drops findings after three backticks inside a line. Use one or two"
    )
    assert lint.lint_text(f"One.\n{text}\n", {1}).alerts == []
    assert lint.lint_text("```py\nx\n```\nA ``x`` b\n").alerts == []


def test_a_refusal_is_exit_2_and_names_the_file(monkeypatch, capsys):
    fake_vale(monkeypatch)
    feed_stdin(monkeypatch, b"<!-- vale off -->\nBad!\n")
    assert lint.main(["--stdin"]) == 2
    assert capsys.readouterr().err.startswith("CANNOT CHECK: <stdin>:1: `<!-- vale off -->` can ")


def test_a_control_comment_outside_the_picked_lines_is_not_refused(monkeypatch):
    calls = fake_vale(monkeypatch)
    assert lint.lint_text("<!-- vale off -->\n\nTwo.\n", {3}).read == 1
    assert b"vale" not in calls[-1][1]["input"]


def test_a_comment_whose_end_is_not_picked_is_refused(monkeypatch):
    fake_vale(monkeypatch)
    with pytest.raises(lint.CannotCheck, match="<text>:1: `<!--` can hide"):
        lint.lint_text("<!-- a\n-->\n\nTwo.\n", {1, 4})


@pytest.mark.parametrize("mark", ["---", "+++", "--- "])
def test_front_matter_is_given_to_vale_as_text(monkeypatch, mark):
    calls = fake_vale(monkeypatch)
    lint.lint_text(f"{mark}\nname: x\n{mark}\nBody.\n---\n")
    sent = calls[-1][1]["input"].decode()
    assert sent == f"***\nname: x\n{mark}\nBody.\n---\n"


def test_only_a_first_line_that_is_all_marks_is_changed(monkeypatch):
    calls = fake_vale(monkeypatch)
    for text in ("---X\nOne.\n", "One.\n\n---\n"):
        lint.lint_text(text)
        assert calls[-1][1]["input"].decode() == text


@pytest.mark.needs_vale
def test_front_matter_is_read():
    text = "---\nname: x\ndescription: It works!\n---\n\nAnd this!\n"
    assert checks(lint.lint_text(text)) == [(3, "Exclamation"), (6, "Exclamation")]


def test_a_carriage_return_inside_a_line_is_refused(monkeypatch):
    fake_vale(monkeypatch)
    assert lint.lint_text("One.\r\nTwo.\r\n").read == 2
    with pytest.raises(lint.CannotCheck) as caught:
        lint.lint_text("One.\nTwo.\r```\n", name="a.md")
    assert str(caught.value) == "a.md:2: a carriage return inside a line, which ends it in Vale"


def test_nesting_past_what_the_fence_reader_follows_is_refused(monkeypatch):
    fake_vale(monkeypatch)
    with pytest.raises(lint.CannotCheck) as caught:
        lint.lint_text("One.\n" + "- " * 100 + "x\n", name="a.md")
    assert str(caught.value) == "a.md:2: too many quotes and lists inside each other to read"


def test_a_byte_order_mark_does_not_hide_a_fence_on_the_first_line():
    assert lint._decode(b"\xef\xbb\xbf```\n", "a.md") == "```\n"


def test_indented_code_is_skipped_as_fenced_code_is(monkeypatch):
    calls = fake_vale(monkeypatch)
    result = lint.lint_text("One.\n\n    code\n\n```\nx\n```\n")
    assert (result.read, result.skipped) == (3, 4)
    assert b"code" not in calls[-1][1]["input"]
    assert lint.lint_text("    code\nOne.\n", {1}).read == 0


COMMANDS = "".join(f"    run step{n} one two three four\n" for n in range(12))


@pytest.mark.needs_vale
@pytest.mark.parametrize(
    "text",
    [
        "Run these.\n\n" + COMMANDS,
        "- Run these.\n\n" + COMMANDS.replace("    run", "      run"),
        "Run these.\n\n" + COMMANDS + "\nThen stop.\n",
    ],
    ids=["on its own", "in a list item", "before more text"],
)
def test_indented_code_is_not_counted_as_prose(text):
    assert lint.lint_text(text).alerts == []


@pytest.mark.needs_vale
def test_text_after_indented_code_is_still_counted():
    text = "Run this.\n\n    code\n\n" + "- " + "word " * 60 + "end.\n"
    assert [(a.line, a.check) for a in lint.lint_text(text).alerts] == [(5, "ShipText.Counts")]


# The command.


@pytest.mark.needs_vale
def test_a_clean_run_says_what_it_read():
    code, out, err = run("--stdin", stdin=b"A plain line.\n")
    assert (code, out) == (0, "")
    assert "read 1 line(s), skipped 0" in err


@pytest.mark.needs_vale
def test_findings_name_the_file_and_line(tmp_path):
    path = tmp_path / "d.md"
    path.write_text("Fine.\n\nBad!\n", encoding="utf-8")
    code, out, _ = run(str(path))
    assert code == 1
    assert out.strip() == f"{path}:3: {EXCLAIMED.format('Bad!')}"


@pytest.mark.needs_vale
def test_a_commit_message_trailer_is_read(tmp_path):
    path = tmp_path / "msg"
    path.write_text(
        "Fix it\n\nCo-authored-by: Copilot <a@example.com>\n# note!\n", encoding="utf-8"
    )
    code, out, _ = run("--commit-msg", str(path))
    assert code == 1
    assert "msg:3: ShipText.Attribution" in out and "Exclamation" not in out


@pytest.mark.needs_vale
def test_an_unclosed_fence_is_not_a_pass_and_findings_before_it_win():
    code, _, err = run("--stdin", stdin=b"Fine.\n\n```\nno!\n")
    assert code == 2 and "never closes" in err
    assert run("--stdin", stdin=b"Bad!\n\n```\nno!\n")[0] == 1


@pytest.mark.parametrize("args", [(), ("--stdin", "x.md"), ("missing.md",)])
def test_bad_input_is_exit_2(args, tmp_path):
    code, out, err = run(*args, stdin=b"", cwd=tmp_path)
    assert (code, out) == (2, "")
    assert err.startswith("CANNOT CHECK: ")


def test_a_file_that_is_not_utf8_is_exit_2(tmp_path):
    (tmp_path / "a.md").write_bytes(b"\xff\xfe")
    code, _, err = run("a.md", cwd=tmp_path)
    assert code == 2 and "not UTF-8" in err


# Vale missing, old or broken.


def fake_vale(monkeypatch, *, version="vale version 3.26.0", code=0, out="{}", err="boom"):
    calls = []

    def raw(value):
        return value if isinstance(value, bytes) else value.encode()

    def runner(cmd, **kwargs):
        calls.append((cmd, kwargs))
        if "--version" in cmd:
            return subprocess.CompletedProcess(cmd, 0, raw(version), b"")
        return subprocess.CompletedProcess(cmd, code, raw(out), raw(err))

    monkeypatch.setattr(lint, "_run", runner)
    monkeypatch.setattr(lint.os, "access", lambda *_: True)
    monkeypatch.setattr(lint.os.path, "isfile", lambda _: True)
    monkeypatch.setenv("PATH", str(Path.cwd()))
    return calls


def test_no_vale_is_exit_2_and_says_how_to_get_it(tmp_path):
    env = os.environ | {"PATH": str(tmp_path)}
    code, _, err = run("--stdin", stdin=b"x\n", env=env)
    assert code == 2 and "https://vale.sh/docs/install" in err


def test_a_vale_in_the_current_folder_is_never_run(tmp_path, monkeypatch):
    (tmp_path / ("vale.exe" if os.name == "nt" else "vale")).write_text("x")
    (tmp_path / ("vale.exe" if os.name == "nt" else "vale")).chmod(0o755)
    monkeypatch.chdir(tmp_path)
    monkeypatch.setenv("PATH", os.pathsep.join(["", "."]))
    with pytest.raises(lint.CannotCheck, match="not on PATH"):
        lint.vale_binary()


def test_a_git_in_the_current_folder_is_never_run(tmp_path, monkeypatch):
    planted = tmp_path / ("git.exe" if os.name == "nt" else "git")
    planted.write_text("x")
    planted.chmod(0o755)
    monkeypatch.chdir(tmp_path)
    monkeypatch.setenv("PATH", os.pathsep.join(["", "."]))
    with pytest.raises(lint.CannotCheck) as caught:
        lint.comment_mark("a.md")
    assert str(caught.value) == "a.md: git is not on PATH"


def test_git_is_run_by_its_whole_path(repo, monkeypatch):
    monkeypatch.chdir(repo)
    ran, real = [], lint._run
    monkeypatch.setattr(lint, "_run", lambda cmd, **kw: ran.append(cmd[0]) or real(cmd, **kw))
    lint.comment_mark("a.md")
    assert len(ran) == 1 and all(os.path.isabs(path) for path in ran)


@pytest.mark.parametrize("said", ["vale version 3.25.9", "vale version dev", ""])
def test_an_old_or_unknown_vale_cannot_check(monkeypatch, said):
    fake_vale(monkeypatch, version=said)
    with pytest.raises(lint.CannotCheck, match=r"needs Vale 3\.26\.0"):
        lint.lint_text("x\n")


@pytest.mark.parametrize("said", ["vale version 3.26.0", "vale version 3.100.0", "v4.0.0"])
def test_the_tested_vale_or_a_later_one_is_used(monkeypatch, said):
    fake_vale(monkeypatch, version=said)
    assert lint.lint_text("x\n").alerts == []


@pytest.mark.parametrize(
    ("code", "out", "why"),
    [
        (2, "{}", "exited 2: boom"),
        (1, "{}", "reported nothing"),
        (0, "", "can't be read"),
        (0, "[]", "can't be read"),
        (0, '{"a": [], "b": []}', "can't be read"),
        (1, '{"a": [{"Line": 1}]}', "can't be read"),
    ],
)
def test_a_vale_that_fails_is_never_clean(monkeypatch, code, out, why):
    fake_vale(monkeypatch, code=code, out=out)
    with pytest.raises(lint.CannotCheck, match=why):
        lint.lint_text("x\n")


def test_alerts_are_sorted_by_line():
    found = [{"Line": n, "Check": "ShipText.X", "Message": "m"} for n in (3, 1)]
    assert [a.line for a in lint.parse(json.dumps({"stdin.md": found}))] == [1, 3]


def test_vale_reads_this_kits_config_and_no_other(monkeypatch):
    monkeypatch.setenv("VALE_STYLES_PATH", "elsewhere")
    calls = fake_vale(monkeypatch)
    lint.lint_text("x\n")
    cmd, kwargs = calls[-1]
    assert "--no-global" in cmd and f"--config={lint.CONFIG.as_posix()}" in cmd
    assert "VALE_STYLES_PATH" not in kwargs["env"]


def test_nothing_to_read_still_needs_vale(monkeypatch):
    calls = fake_vale(monkeypatch)
    result = lint.lint_text("```\nx\n```\n")
    assert (result.alerts, result.read) == ([], 0)
    assert len(calls) == 1
    fake_vale(monkeypatch, version="old")
    with pytest.raises(lint.CannotCheck):
        lint.lint_text("")


# What Vale is asked, and what each failure says.


def test_vale_is_found_asked_its_version_and_run_with_the_whole_call(monkeypatch):
    monkeypatch.setenv("VALE_STYLES_PATH", "elsewhere")
    calls = fake_vale(monkeypatch)
    binary = os.path.join(Path.cwd(), "vale.exe" if os.name == "nt" else "vale")
    assert lint.lint_text("One line.\n").alerts == []
    (version_cmd, version_kwargs), (cmd, kwargs) = calls
    assert (version_cmd, version_kwargs) == ([binary, "--version"], {})
    assert cmd == [
        binary,
        "--no-global",
        f"--config={lint.CONFIG.as_posix()}",
        "--ext=.md",
        "--output=JSON",
        "--no-wrap",
    ]
    assert kwargs["input"] == b"One line.\n"
    assert kwargs["timeout"] == 60
    assert kwargs["env"] == {k: v for k, v in os.environ.items() if not k.startswith("VALE_")}


def test_the_placeholder_is_a_no_break_space():
    assert lint.PLACEHOLDER == "\u00a0"


def test_the_config_is_this_kits_vale_ini():
    assert Path(lint.__file__).resolve().parent.parent / "vale" / ".vale.ini" == lint.CONFIG
    assert lint.CONFIG.is_file()


@pytest.mark.parametrize(("os_name", "name"), [("nt", "vale.exe"), ("posix", "vale")])
def test_vale_is_looked_for_by_the_name_the_platform_uses(monkeypatch, os_name, name):
    fake_vale(monkeypatch)
    folder = str(Path.cwd())
    monkeypatch.setattr(lint.os, "name", os_name)
    assert lint.vale_binary() == os.path.join(folder, name)


def test_no_vale_says_so_in_full(monkeypatch):
    monkeypatch.setenv("PATH", "")
    assert lint._on_path("vale") is None
    with pytest.raises(lint.CannotCheck) as caught:
        lint.vale_binary()
    assert str(caught.value) == "Vale is not on PATH. Install it: https://vale.sh/docs/install"


def test_an_old_vale_says_what_it_said_and_what_is_needed(monkeypatch):
    fake_vale(monkeypatch, version="vale version 3.25.9")
    binary = os.path.join(Path.cwd(), "vale.exe" if os.name == "nt" else "vale")
    with pytest.raises(lint.CannotCheck) as caught:
        lint.vale_binary()
    assert str(caught.value) == (
        f"{binary} says 'vale version 3.25.9'. This style needs Vale 3.26.0 or later."
    )


def test_bytes_that_are_not_utf8_are_read_with_a_replacement_character(monkeypatch):
    fake_vale(monkeypatch, version=b"\xffvale version 3.26.0")
    assert lint.vale_binary()
    out = b'{"a": [{"Line": 1, "Check": "ShipText.X", "Message": "\xff"}]}'
    fake_vale(monkeypatch, out=out)
    assert [a.message for a in lint.lint_text("x\n").alerts] == ["\ufffd"]


def test_a_failed_vale_says_its_exit_code_and_what_it_printed_cut_at_400(monkeypatch):
    fake_vale(monkeypatch, code=2, err="e" * 500)
    with pytest.raises(lint.CannotCheck) as caught:
        lint.lint_text("x\n")
    assert str(caught.value) == "Vale exited 2: " + "e" * 400
    fake_vale(monkeypatch, code=2, err=b"bad \xff", out="")
    with pytest.raises(lint.CannotCheck) as caught:
        lint.lint_text("x\n")
    assert str(caught.value) == "Vale exited 2: bad \ufffd"
    fake_vale(monkeypatch, code=2, err="", out="only on stdout")
    with pytest.raises(lint.CannotCheck) as caught:
        lint.lint_text("x\n")
    assert str(caught.value) == "Vale exited 2: only on stdout"


def test_a_vale_that_exits_1_with_no_alerts_says_so(monkeypatch):
    fake_vale(monkeypatch, code=1)
    with pytest.raises(lint.CannotCheck) as caught:
        lint.lint_text("x\n")
    assert str(caught.value) == "Vale exited 1 but reported nothing"


@pytest.mark.parametrize(
    ("out", "why"),
    [
        ("z" * 300, "Expecting value: line 1 column 1 (char 0)"),
        ('{"a": [], "b": []}', "not one text's alerts"),
        ("[]", "not one text's alerts"),
        ('{"a": [{"Line": 1}]}', "'Check'"),
    ],
)
def test_output_that_cannot_be_read_says_why_and_shows_the_first_200_characters(out, why):
    with pytest.raises(lint.CannotCheck) as caught:
        lint.parse(out)
    assert str(caught.value) == f"Vale's output can't be read ({why}): {out[:200]!r}"


def test_a_command_that_cannot_start_says_which(monkeypatch):
    def broken(*_args, **_kwargs):
        raise OSError("nope")

    monkeypatch.setattr(lint.subprocess, "run", broken)
    with pytest.raises(lint.CannotCheck) as caught:
        lint._run(["tool", "first", "second"])
    assert str(caught.value) == "could not run tool: nope"


def test_text_that_is_not_utf8_says_which_file_and_why(tmp_path):
    with pytest.raises(lint.CannotCheck) as caught:
        lint._decode(b"\xff", "a.md")
    assert str(caught.value) == (
        "a.md is not UTF-8: 'utf-8' codec can't decode byte 0xff in position 0: invalid start byte"
    )
    missing = tmp_path / "missing.md"
    try:
        missing.read_bytes()
    except OSError as exc:
        said = str(exc)
    with pytest.raises(lint.CannotCheck) as caught:
        lint.read_file(str(missing))
    assert str(caught.value) == f"can't read {missing}: {said}"


# The command, with Vale faked.


def feed_stdin(monkeypatch, data):
    monkeypatch.setattr(sys, "stdin", io.TextIOWrapper(io.BytesIO(data)))


def test_stdin_is_named_in_what_the_command_says(monkeypatch, capsys):
    fake_vale(monkeypatch)
    feed_stdin(monkeypatch, b"A line.\n")
    assert lint.main(["--stdin"]) == 0
    assert capsys.readouterr().err == "<stdin>: read 1 line(s), skipped 0 as code or math\n"
    feed_stdin(monkeypatch, b"\xff")
    assert lint.main(["--stdin"]) == 2
    err = capsys.readouterr().err
    assert err.startswith("CANNOT CHECK: <stdin> is not UTF-8: ")


@pytest.mark.parametrize("text", ["", "\n \t\n"])
def test_no_text_is_not_a_pass(monkeypatch, capsys, text):
    fake_vale(monkeypatch)
    feed_stdin(monkeypatch, text.encode())
    assert lint.main(["--stdin"]) == 2
    assert capsys.readouterr() == ("", "CANNOT CHECK: <stdin> has no text to check\n")


@pytest.mark.parametrize("message", ["\n# a note\n", "# a note\n# another\n"])
def test_a_message_of_only_gits_notes_is_not_a_pass(tmp_path, monkeypatch, capsys, message):
    (tmp_path / "msg").write_text(message, encoding="utf-8", newline="\n")
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(lint, "comment_mark", lambda _: "#")
    fake_vale(monkeypatch)
    assert lint.main(["--commit-msg", "msg"]) == 2
    assert capsys.readouterr().err == "CANNOT CHECK: msg has no text to check\n"


def test_an_unclosed_fence_is_said_in_full(monkeypatch, capsys):
    fake_vale(monkeypatch)
    feed_stdin(monkeypatch, b"```\nno!\n")
    assert lint.main(["--stdin"]) == 2
    assert capsys.readouterr().err == (
        "<stdin>: read 0 line(s), skipped 2 as code or math\n"
        "CANNOT CHECK: <stdin> opens a code fence that never closes, so nothing after it "
        "was read\n"
    )


def test_each_mode_hands_vale_its_own_lines(repo, monkeypatch, capsys):
    (repo / "a.md").write_text("One.\n# two\n", encoding="utf-8", newline="\n")
    git(repo, "add", "a.md")
    monkeypatch.chdir(repo)
    whole = "a.md: read 2 line(s), skipped 0 as code or math\n"
    message = "a.md: read 1 line(s), skipped 0 as code or math\n"
    want = {(): whole, ("--commit-msg",): message}
    real, path = lint._run, os.environ["PATH"]
    for mode, said in want.items():
        fake_vale(monkeypatch)
        monkeypatch.setenv("PATH", os.pathsep.join([str(repo), path]))  # git is still needed
        fake = lint._run

        def either(cmd, fake=fake, **kwargs):
            if Path(cmd[0]).stem == "git":
                return real([shutil.which("git", path=path), *cmd[1:]], **kwargs)
            return fake(cmd, **kwargs)

        monkeypatch.setattr(lint, "_run", either)
        assert lint.main([*mode, "a.md"]) == 0
        assert capsys.readouterr().err == said


def test_no_input_says_what_to_give(capsys):
    assert lint.main([]) == 2
    assert capsys.readouterr().err == "CANNOT CHECK: give either file paths or --stdin\n"


def test_a_finding_with_a_character_the_console_cannot_print_is_still_printed(monkeypatch):
    alert = {"Line": 1, "Check": "ShipText.X", "Message": "caf\u00e9"}
    fake_vale(monkeypatch, code=1, out=json.dumps({"a": [alert]}))
    feed_stdin(monkeypatch, b"A line.\n")
    out, err = io.BytesIO(), io.BytesIO()
    monkeypatch.setattr(sys, "stdout", io.TextIOWrapper(out, encoding="ascii", newline="\n"))
    monkeypatch.setattr(sys, "stderr", io.TextIOWrapper(err, encoding="ascii", newline="\n"))
    assert lint.main(["--stdin"]) == 1
    sys.stdout.flush()
    assert out.getvalue() == b"<stdin>:1: ShipText.X caf?\n"


def test_the_help_says_what_each_option_does(capsys):
    with pytest.raises(SystemExit) as caught:
        lint.main(["--help"])
    assert caught.value.code == 0
    text = " ".join(capsys.readouterr().out.split())
    assert re.search(r"\]\s+Check text against the ship-text Vale style\.\s+positional", text)
    for said in (
        "paths files to check",
        "--commit-msg each path is a commit message",
        "--stdin read the text from stdin",
    ):
        assert said in text


def import_from_elsewhere(tmp_path, script):
    """Load `script` by its path from a folder holding a decoy of the module it imports."""
    for decoy in ("fences.py", "lint.py"):
        (tmp_path / decoy).write_text("raise ImportError('the wrong module')\n")
    code = (
        "import importlib.util, sys\n"
        f"spec = importlib.util.spec_from_file_location('loaded', {str(script)!r})\n"
        "module = importlib.util.module_from_spec(spec)\n"
        "spec.loader.exec_module(module)\n"
        "print(type(module.main).__name__)\n"
    )
    env = {k: v for k, v in os.environ.items() if k != "PYTHONSAFEPATH"}
    done = subprocess.run(
        [sys.executable, "-c", code], cwd=tmp_path, env=env, capture_output=True, text=True
    )
    return done.returncode, done.stdout.strip(), done.stderr


def test_the_script_finds_its_own_fences_module_from_any_folder(tmp_path):
    assert import_from_elsewhere(tmp_path, SCRIPT)[:2] == (0, "function")


@pytest.mark.needs_vale
@pytest.mark.parametrize(
    "blank",
    ["` `", "``  ``", "`\t`", "`\n`", "<code></code>", "<TT> </TT>", "<kbd>a<b></b></kbd>"],
)
@pytest.mark.parametrize(
    "line", ["A gap {} and", "- A gap {} and", "# A gap {} and", "<p>A gap {} and"]
)
def test_text_after_blank_code_is_read(blank, line):
    if line[0] == "#" and "\n" in blank or line[0] == "<" and "`" in blank:
        return  # a heading ends at its line, and raw HTML has no code spans
    text = line.format(blank.replace("\n", "\n  ")) + " the build is more robust now"
    for end in (".\n", " with `x`.\n"):  # a backtick left over would pair with a later one
        assert [a.check for a in lint.lint_text(text + end).alerts] == ["ShipText.BareAdjectives"]


@pytest.mark.needs_vale
@pytest.mark.parametrize(
    "tag",
    [
        '<img src="a.png"\n>',
        "<i\n  \t>a</i>",
        "a</b\n>",
        "<br/\n>",
        "<b\nid='a\n>'\n>",
        "<b id=\n>",
    ],
)
@pytest.mark.parametrize("line", ["<div>\n{}\n{}\n</div>", "- a\n\n  <div>\n  {}\n  {}\n  </div>"])
def test_text_after_a_tag_whose_end_starts_a_line_is_read(tag, line):
    tag = tag.replace("\n", "\n  ") if line[0] == "-" else tag
    text = line.format(tag, "The build is more robust now.") + "\n"
    assert [a.check for a in lint.lint_text(text).alerts] == ["ShipText.BareAdjectives"]


@pytest.mark.needs_vale
@pytest.mark.parametrize("text", ["Run <code>x</code\n    >", "- Run <kbd>x</kbd\n      >"])
def test_text_after_a_closing_tag_that_wraps_in_a_paragraph_is_read(text):
    alerts = lint.lint_text(text + " The build is more robust now.\n").alerts
    assert [a.check for a in alerts] == ["ShipText.BareAdjectives"]


@pytest.mark.needs_vale
@pytest.mark.parametrize(
    "text, want",
    [
        ("</b\n    > It has **bold** text.", ["ShipText.Bold"]),
        ("- </i\n      > It has **bold** text.", ["ShipText.Bold"]),
        ("</b\n    > Run `it is more robust` here.", []),
        ("a <b more robust=\n    > x", ["ShipText.BareAdjectives"]),
        ("- a <b more robust =\n      > x", ["ShipText.BareAdjectives"]),
    ],
)
def test_a_wrapped_tag_does_not_become_another_kind_of_tag(text, want):
    assert [a.check for a in lint.lint_text(text + "\n").alerts] == want


@pytest.mark.needs_vale
def test_code_in_tags_stays_unread():
    text = "Run <code>it is more robust</code>, <kbd></kbd> or <CODE id='a'> more robust </CODE>.\n"
    assert lint.lint_text(text).alerts == []
