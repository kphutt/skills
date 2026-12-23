"""Tests for scripts/fences.py.

Each case is a text and the kind of each of its lines, one letter a line: o opens a fence, c is
code inside one, x closes one, p is anything else. The rules are CommonMark 0.31.2, section 4.5
for fences and 5.1 and 5.2 for quotes and list items. GitHub's Markdown API drew every case the
same way on 2026-12-06, except the last group (columns, tabs and counts), which was not checked that
way.
"""

import subprocess
import sys
import time
from pathlib import Path

import fences
import pytest

LETTER = {"open": "o", "code": "c", "close": "x", "prose": "p"}

# (name, text, one letter per line, fence still open at the end)
CASES = [
    # The fence rule.
    ("backtick fence", "```\nw\n```", "ocx", False),
    ("tilde fence", "~~~\nw\n~~~", "ocx", False),
    ("two backticks are not a fence", "``\nw\n``", "ppp", False),
    ("indent 3 opens", "   ```\nw\n```", "ocx", False),
    ("indent 4 is indented code", "    ```\nw\n```", "ppo", True),
    ("a tab is indented code", "\t```\nw", "pp", False),
    ("a space then a tab is indented code", " \t```\nw", "pp", False),
    ("a backtick in a backtick fence's info string makes it inline code", "```a`b\nw", "pp", False),
    (
        "a tilde fence's info string may hold backticks and tildes",
        "~~~ a`b~c\nw\n~~~",
        "ocx",
        False,
    ),
    ("a closer with an info string is code", "```\n```python\nw\n```", "occx", False),
    ("a shorter closer is code", "````\n```\nw\n````", "occx", False),
    ("the other fence character is code", "```\n~~~\nw\n```", "occx", False),
    ("a longer closer closes", "```\nw\n`````", "ocx", False),
    ("a closer may end in spaces and tabs", "```\nw\n``` \t ", "ocx", False),
    ("a closer may be indented 3", "```\nw\n   ```", "ocx", False),
    ("a closer indented 4 is code", "```\n    ```\nw\n```", "occx", False),
    ("a closer after a tab is code", "```\n\t```\nw\n```", "occx", False),
    ("text after a closer's run makes it code", "~~~~~~\naaa\n~~~ ~~", "occ", True),
    ("an unclosed fence runs to the end", "```\nw\n\nw", "occc", True),
    ("blank lines in a fence are code", "```\n\nw\n```", "occx", False),
    # Blockquotes.
    ("a quoted fence ends with its quote", "> ```\n> w\nw", "ocp", False),
    ("a quoted fence closes inside its quote", "> ```\n> w\n> ```\nw", "ocxp", False),
    ("a quoted fence line inside a fence is code", "```\n> ```\nw\n```", "occx", False),
    ("a nested quote's fence ends with that quote", "   >>   ```\n>     >w\nw", "opp", False),
    ("a tab after a quote marker can make indented code", ">\t  ```\n> w", "pp", False),
    # List items.
    (
        "a fence in a quoted list item indented 5",
        ">    - **C**\n>      ```\n>      w\n>      ```",
        "pocx",
        False,
    ),
    ("a fence in a nested list item", "- a\n  - b\n\n    ```\n    w\n    ```", "pppocx", False),
    ("a fence ends with its list item", "1. a\n\n   ```\n   w\nw\n   ```", "ppocpo", True),
    ("a list item can open with a fence", "- ```\n  w\n  ```", "ocx", False),
    ("5 spaces after a marker start indented code", "-      ```\nw", "pp", False),
    ("an empty item continues on the next line", "-\n    ```\n    w\n    ```", "pocx", False),
    ("an empty item ends at a blank line", "-\n\n    ```\nw", "pppp", False),
    ("a lazy line keeps its list item open", " *   abc\n    `````zz\n      ~~~~\nw", "ppop", False),
    ("a lazy line after a tab", "  1. text\n\t````` zz\n      ````zz\nw", "ppop", False),
    ("an ordered item from 2 cannot interrupt a paragraph", "w\n2.  ```\n    w", "ppp", False),
    ("an ordered item from 1 can", "w\n1.  ```\n    w", "poc", True),
    ("an empty item cannot interrupt a paragraph", "w\n*\n    ```", "ppp", False),
    ("a heading ends a list item", "- abc\n# h\n    ```", "ppp", False),
    ("a thematic break ends a list item", "- abc\n***\n    ```", "ppp", False),
    ("a thematic break is not three bullets", "* * *\n    ```", "pp", False),
    ("a setext underline ends the paragraph", "- abc\n  ===\nw\n    ```", "pppp", False),
    # One case for each branch the cases above leave free.
    ("two tildes are not a fence", "~~\nw\n~~", "ppp", False),
    ("a plus bullet", "+ ```\n  w\n  ```", "ocx", False),
    ("a tab after a bullet", "-\t```\n    w\n    ```", "ocx", False),
    ("a two-digit ordered item", "10. ```\n    w", "oc", True),
    ("a parenthesis ordered item", "1) ```\n   w", "oc", True),
    ("an empty ordered item continues on the next line", "1.\n    ```\n    w", "poc", True),
    ("an underscore thematic break ends a list item", "- abc\n___\n    ```", "ppp", False),
    ("text after a thematic run is a lazy line", "- abc\n***x\n    ```", "ppo", True),
    ("a six-hash heading ends a list item", "- abc\n###### h\n    ```", "ppp", False),
    ("an empty heading ends a list item", "- abc\n#\n    ```", "ppp", False),
    ("a hash with no space is a lazy line", "- abc\n#x\n    ```", "ppo", True),
    ("a dash setext underline ends the paragraph", "- abc\n  --\nw\n    ```", "pppp", False),
    ("text after an equals run is paragraph text", "- abc\n  ===x\nw\n    ```", "pppo", True),
    ("a quote marker's optional space moves the list column", ">  -\t```\n>    w", "op", False),
    ("a tab after a quote marker counts its columns", ">\t ```\n> w", "oc", True),
    ("an ordered item from 0 cannot interrupt a paragraph", "w\n0.  ```\n    w", "ppp", False),
    ("a quote ends a list item's lazy paragraph", "- abc\n> ```\n> w", "poc", True),
    ("a fence ends a list item's lazy paragraph", "- abc\n```\nw", "poc", True),
    ("an ordered item from 2 ends a list item's lazy paragraph", "- abc\n2. ```", "po", True),
    ("a quote's paragraph ends at a blank line", "> a\n\n> 2. ```", "ppo", True),
    ("a quote's paragraph ends at an ordered item from 2", "> a\n2. ```", "po", True),
    (
        "a nested list item's column counts from its parent's content",
        "- a\n  -\t```\n    w",
        "poc",
        True,
    ),
    (
        "an empty item's blank-line rule ends once it has content",
        "-\n  a\n\n    ```\n    w",
        "pppoc",
        True,
    ),
    ("4 spaces is indented code, not a list item", "    - ```\nw", "pp", False),
    ("a blockquote ends the paragraph before it", "a\n> 2. ```", "po", True),
    ("an empty item's content column is one past the marker", "-\n  a\n\n      ```", "pppp", False),
    ("4 spaces after a marker still start content", "-    ```\n    w", "op", False),
    ("5 spaces after a marker start indented code, not a fence", "-     ```\nw", "pp", False),
    (
        "indented code after a marker leaves the column one past it",
        "-      x\n\n      ```",
        "ppp",
        False,
    ),
    ("a list item ends the paragraph before it", "a\n- 2. ```", "po", True),
    ("a blank line ends a paragraph", "a\n\n2. ```", "ppo", True),
    ("a closed fence leaves no paragraph open", "```\n```\n2. ```", "oxo", True),
    ("a heading leaves no paragraph open", "# h\n2. ```", "po", True),
    ("a thematic break leaves no paragraph open", "***\n2. ```", "po", True),
    ("an equals line with no paragraph above is paragraph text", "===\n2. ```", "pp", False),
    # Columns, tabs and counts that the cases above leave free.
    ("a shorter closer is code even with spaces after it", "````\n```  \nw\n````", "occx", False),
    ("a line that starts with a letter X is text, not blank or indented", "X```", "p", False),
    ("a line that is only a letter X is paragraph text", "w\nX\n2. ```", "ppp", False),
    ("a space after a quote marker moves the column by one", "> - \t```", "p", False),
    ("a tab after a quote marker moves the column to the next stop", ">\t- \t```", "o", True),
    ("the marker of a quote inside a quote moves the column by one", ">>  \t```", "p", False),
    ("a list marker in a quote moves the column by its length", ">1.\t ```", "o", True),
    ("a lazy line after a tab in a quoted item", ">1.\n\t```", "pp", False),
    (
        "a quote after an item whose indentation is not met ends the item",
        "- > a\n> ```\n> w",
        "poc",
        True,
    ),
    (
        "a nested item's column counts from the column of the item around it",
        "1. a\n   -\t```\n      ```",
        "poo",
        True,
    ),
    (
        "indented code after a marker does not make the item empty",
        "-      x\n\n  ```\nw",
        "ppop",
        False,
    ),
    (
        "indented code after a marker is one column past the marker",
        "-      x\n ```\nx",
        "poc",
        True,
    ),
    ("an empty item is one column past its marker", "-\n ~~~\nx", "poc", True),
    ("an empty item leaves no paragraph open", "-\n  2. ```", "po", True),
    ("a fence can interrupt a paragraph from 3 spaces in", ">`\n   ```", "po", True),
    # Raw HTML blocks, section 4.6: no fence opens inside one.
    ("a fence in a pre block", "<pre>\n```\n\n```\n</pre>\n```", "pppppo", True),
    ("a pre block can end on its own line", "<pre></pre>\n```", "po", True),
    ("any of the four closing tags ends it", "<PRE\n</Style>\n```", "ppo", True),
    ("a fence in a script block", "<script>\n```\n</script>", "ppp", False),
    ("a fence in a style block", "<style>\n```\n</style>", "ppp", False),
    ("a fence in a textarea block", "<textarea>\n```\n</textarea>", "ppp", False),
    ("a fence in a comment", "<!--\n```\n\n```\n-->\n```", "pppppo", True),
    ("a comment on one line", "<!-- a -->\n```", "po", True),
    ("a fence in a processing instruction", "<?\n```\n\n?>\n```", "ppppo", True),
    ("a fence in a declaration", "<!A\n```\n>\n```", "pppo", True),
    ("a fence in a CDATA section", "<![CDATA[\n```\n\n]]>\n```", "ppppo", True),
    ("a fence right under a details line", "<details>\n```\n\n```", "pppo", True),
    ("a fence right under a closing tag", "</details>\n```\n \t\n```", "pppo", True),
    ("a block tag with attributes", "<div a='b'>\n```", "pp", False),
    ("a block tag cut at the line's end", "<div\n```", "pp", False),
    ("a block tag that closes itself", "<hr/>\n```", "pp", False),
    ("a block tag interrupts a paragraph", "a\n<DIV>\n```", "ppp", False),
    ("a longer name is not a block tag", "a\n<divs>\n```", "ppo", True),
    ("any tag alone on its line", "<a b c=d e='f' g = \"h\" />\t\n```", "pp", False),
    ("any closing tag alone on its line", "</a >\n```", "pp", False),
    ("a tag with text after it is a paragraph", "<a> b\n```", "po", True),
    ("a lone tag cannot interrupt a paragraph", "a\n<b>\n```", "ppo", True),
    ("a lone closing pre is a paragraph", "</pre>\n```", "po", True),
    ("a tag indented 3 opens a block", "   <div>\n```", "pp", False),
    ("a tag indented 4 does not", "    <div>\n```", "po", True),
    ("an HTML block ends with its quote", "> <!--\n> ```\n```", "ppo", True),
    ("an HTML block ends with its list item", "- <div>\n  ```\n```", "ppo", True),
    (
        "a blank line in an item keeps its comment open",
        "- <!--\n\n  ```\n  -->\n  ```",
        "ppppo",
        True,
    ),
    ("an HTML block ends a list item's paragraph", "- a\n<div>\n    ```", "ppp", False),
    ("and so does a lone tag", "- a\n<b>\n    ```", "ppp", False),
    ("an HTML block leaves no paragraph open", "a\n<!-- b -->\n2. ```", "ppo", True),
    ("a container opens up to the depth cap", "- " * 100 + "```", "o", True),
    ("and one more is paragraph text", "- " * 100 + "- ```", "p", False),
]


def read(text):
    reader = fences.Reader()
    return [reader.feed(line) for line in text.split("\n")], reader.open


def letters(text):
    return "".join(LETTER[kind] for kind, _ in read(text)[0])


def blocks(text):
    reader = fences.Reader()
    said = []
    for line in text.split("\n"):
        reader.feed(line)
        said.append(reader.block)
    return said


def test_goes_on_says_a_line_continues_the_paragraph_before_it():
    reader = fences.Reader()
    assert not reader.goes_on
    said = []
    for line in ["a", "b", "    c", "- d", "e", "", "f", "# g", "h", "<p>", "i", "", "    j"]:
        reader.feed(line)
        if reader.goes_on:
            said.append(line.strip())
    assert said == ["b", "c", "e"]


def test_block_says_what_holds_a_prose_line():
    assert fences.Reader().block == "text"
    assert blocks("a\n    b\n\n    c\n\nd") == [
        "text",
        "text",
        "blank",
        "indented",
        "blank",
        "text",
    ]
    assert blocks("<div>\na\n\nb") == ["html", "html", "blank", "text"]
    assert blocks("<!--\n\na -->\nb") == ["html", "html", "html", "text"]
    assert blocks("> <div>\na") == ["html", "text"]
    assert blocks("    a\n```\nb\n```") == ["indented", "text", "text", "text"]


def test_too_deep_is_said_from_the_line_that_reaches_the_cap():
    reader = fences.Reader()
    reader.feed("- " * (fences.MAX_DEPTH - 1) + "a")
    assert reader.too_deep is False
    reader.feed("- " * fences.MAX_DEPTH + "a")
    reader.feed("a")
    reader.feed("")
    reader.feed("a")
    assert reader.too_deep is True


def test_reading_ends_for_lines_with_no_container_and_for_indented_ones():
    # Run in its own process, so a reader that loops forever is killed here after ten seconds.
    code = (
        "import sys; sys.path.insert(0, sys.argv[1]); import fences\n"
        "r = fences.Reader()\n"
        "for line in ['w', '  w', '     w', ' \\t \\tw', '- w', '> w']: r.feed(line)\n"
    )
    folder = str(Path(fences.__file__).parent)
    try:
        done = subprocess.run([sys.executable, "-c", code, folder], timeout=10, check=False)
    except subprocess.TimeoutExpired:
        pytest.fail("the reader did not stop")
    assert done.returncode == 0


@pytest.mark.parametrize(("name", "text", "want", "left_open"), CASES, ids=[c[0] for c in CASES])
def test_each_line_gets_its_kind(name, text, want, left_open):
    assert letters(text) == want
    assert read(text)[1] is left_open
    # Only an opening line has an info string.
    assert all(info == "" for kind, info in read(text)[0] if kind != "open")


def test_the_info_string_is_trimmed_and_only_an_opening_line_has_one():
    assert read("```  py x  \n```py\n```")[0] == [("open", "py x"), ("code", ""), ("close", "")]


def test_the_info_string_keeps_its_own_letters_and_only_its_ends_are_trimmed():
    assert read("``` X py X \t")[0] == [("open", "X py X")]


def test_one_hostile_line_is_read_quickly():
    start = time.monotonic()
    read("- " * 32000 + "x\n")
    assert time.monotonic() - start < 5
