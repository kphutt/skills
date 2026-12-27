# The ShipText Vale style

These rules check the countable part of [the playbook](../references/playbook.md). Each rule file under `styles/ShipText/` names the playbook rule it checks and holds its own test cases.

## Check your text

Install [Vale](https://vale.sh/docs/install) 3.26.0 or later and put it on your PATH. It needs no setup of its own. Then, from the `ship-text` folder, give the script the path to your draft, either in full or from that folder:

```shell
python scripts/lint.py path/to/draft.md
```

On a Mac or a Linux system with no `python` command, use `python3` instead.

Each finding gives the line, the playbook rule and what to change. The exit code is 0 when the text is clean, 1 when there are findings, and 2 when the text could not be checked. Two options change what it reads:

- `--commit-msg` reads each file as a commit message, and leaves out git's own notes and the diff that `git commit -v` adds.
- `--stdin` reads the text from a pipe.

A clean run does not mean the text is good. Most rules know a short list of phrases, so "I think this is fixed" and "much faster" both pass. The playbook covers the rest.

The script leaves code blocks out, so quoted output is never flagged. It also stops with exit 2 on text that Vale would skip without saying so, such as a `<pre>` block or `$$` math that never ends.

Use the script, not Vale itself. Vale alone reads some code blocks as text, and it can report one mark twice.

## Change a rule

1. Edit the rule file, and the matching entry in the playbook.
2. Add a case to its `tests:` list: one text the rule must flag, or one it must leave alone.
3. From this folder, run `vale test --coverage styles/ShipText`. It must exit 0.

To turn a rule off, add a line such as `ShipText.Attribution = NO` at the end of `.vale.ini` in this folder. Its name starts with a dot, so some tools hide it. This kit's own tests expect every rule to be on. They need [pytest](https://docs.pytest.org/): from the `ship-text` folder, run `python -m pytest tests`.

### See what the tests miss

[universalmutator](https://github.com/agroce/universalmutator) breaks a rule file in many small ways, and then runs the tests on each broken copy. A break that no test notices shows a part of the rule that no test covers. One rule takes several minutes.

Work in a copy of the `ship-text` folder, because the second command keeps changing the rule file. Put the numbers of the lines to break in `lines.txt`, one per line, such as those of the patterns under `tokens:`. Then run these from the copy, here for `Leaks`:

```sh
mkdir breaks
uvx --from universalmutator==1.14.1 mutate vale/styles/ShipText/Leaks.yml none --noCheck --mutateInStrings --lines lines.txt --mutantDir breaks
cp vale/styles/ShipText/Leaks.yml breaks/Leaks.mutant.unbroken.yml
uvx --from universalmutator==1.14.1 --with pytest==9.2.0 analyze_mutants vale/styles/ShipText/Leaks.yml "cd vale && vale test styles/ShipText/Leaks.yml && cd .. && python -m pytest -q -x -k Leaks tests/test_lint.py" --mutantDir breaks --timeout 600
```

It lists the breaks that no test noticed in `notkilled.txt`, each by the name of its file in `breaks`. Keep the long `--timeout`: a test run that is cut off counts as a break that was noticed.

`Leaks.mutant.unbroken.yml` is the rule as it was, so it must be in that list. If it isn't, the tests can't pass on this machine, and the other results mean nothing.

For another rule, change `Leaks` everywhere, also after `-k`, which picks the tests with that word in their name. Tests with other names can cover the rule too. So before you add a case, copy `notkilled.txt` to `missed.txt`, and run the last command again without `-k Leaks` and with `--fromFile missed.txt`.

## Credit

Two rules, `Exclamation` and `Slang`, are adapted from [Vale's Google style](https://github.com/vale-cli/Google), copyright Joseph Kato, under the MIT License. Its notice is in [LICENSE-Google](LICENSE-Google).

## Known limits

- The rules are for English.
- They match words and marks, never meaning. `BareAdjectives` and `Claims` know a short list of phrases each.
- `Leaks` finds common private home paths, and `scripts/lint.py` never shows it a code block, fenced or indented. It doesn't look for names, email addresses, secrets or tracker IDs. Its file says how to add your tracker's key.
- `Attribution` knows a short list of trailers and AI tools, so a new tool passes until you add it. A trailer that names only Claude passes too, because Claude is also a person's name. A reader checks for those.
- Vale can drop a finding when the whole target of a link also appears in the flagged phrase, such as `[cleaner](clean)`. `Punctuation` and `Exclamation` don't have this limit.
- Vale can also drop a finding inside square brackets when a colon comes right after them, or another pair of brackets right before. The same two rules don't have this limit.
- Vale can also drop a finding whose phrase contains the label of a reference link, when a colon comes right after that link in the text. So `- [clean]: removes the folder` can hide the next `cleaner`, even in another paragraph. The same two rules don't have this limit.
- Vale can also drop a finding when an HTML comment stands in the middle of the same text, in a quote, a table or a footnote. The same two rules don't have this limit.
- `Counts` checks list items only. It never flags a long sentence, or a sentence with two code names in it. Check those yourself against PROSE-29 and PROSE-31.
- `Counts` reads line by line and is not a full Markdown parser. It counts a list in front matter. Inside a list item it also counts a heading marked by a line under it, and the later lines of a quote when they have no quote mark.
- `Counts` takes a line that starts with a bar for a table row and skips it, but counts a row that doesn't. It takes a wrapped line that starts with a list mark for a new item. So that item is counted in two parts.
- `Exclamation` allows the mark a commit subject uses for a breaking change, such as `feat!: `. It allows that at the start of any paragraph, after any lowercase word.
- `scripts/lint.py` skips math in `$$` blocks. It reads math between single dollar signs as prose, because two shell variables on one line look the same to Vale.
- Three rare layouts are read as code, and nothing warns you. One is text indented four spaces after an empty nested list item. Another is text right after a closing tag, such as `</div>` or `</details>`, that comes after indented code. The third is text right after indented code in a list item, when the code starts the item or sits right under a heading that does. In the last two, a blank line before the text gets it read.
- Text on the same line after an HTML comment is also skipped, with no warning, when the block before it is indented code. Put the comment on a line of its own, or use a fenced code block.
- These lists hold the cases found so far, and there can be more. A clean run is not proof that every line was read. Plain paragraphs, fenced code blocks and inline links are the safest.
- Tested with Vale 3.26.0. The wrapper refuses an older one.
