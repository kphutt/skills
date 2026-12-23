# The ShipText Vale style

These rules check the countable part of [the playbook](../references/playbook.md). Each rule file under `styles/ShipText/` names the playbook rule it checks and holds its own test cases.

`scripts/lint.py` runs them, and it's the way to use them. It blanks fenced code first, so your quoted output is never flagged. It exits 2 when a `<pre>` tag, a comment that turns rules off or the like would make Vale skip prose. Vale run directly on these files does read fenced code in some rules, and shows an extra alert for each paragraph with a banned mark.

## Change a rule

1. Edit the rule file, and the matching entry in the playbook.
2. Add a case to its `tests:` list: one text the rule must flag, or one it must leave alone.
3. From this folder, run `vale test --coverage styles/ShipText`. It must exit 0.

To turn a rule off, add a line such as `ShipText.Attribution = NO` at the end of `.vale.ini`. This kit's own tests expect every rule to be on.

## Credit

Two rules, `Exclamation` and `Slang`, are adapted from [Vale's Google style](https://github.com/vale-cli/Google), copyright Joseph Kato, under the MIT License. Its notice is in [LICENSE-Google](LICENSE-Google).

## Known limits

- The rules are for English.
- They match words and marks, never meaning. `BareAdjectives` and `Claims` know a short list of phrases each.
- `Leaks` finds common private home paths, and `scripts/lint.py` never shows it fenced code. It doesn't look for names, email addresses, secrets or tracker IDs. Its file says how to add your tracker's key.
- Vale can drop a finding when the whole target of a link also appears in the flagged phrase, such as `[cleaner](clean)`. `Punctuation` and `Exclamation` don't have this limit.
- Two rare layouts are read as code, and nothing warns you. One is text indented four spaces after an empty nested list item. The other is text after a `</div>` that directly follows indented code.
- Tested with Vale 3.26.0. The wrapper refuses an older one.
