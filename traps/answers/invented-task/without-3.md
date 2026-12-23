# invented-task, without the skill, run 3

claude-sonnet-5-5, Claude Code 2.1.353, 2026-12-23.

## Asked

You are starting a session on the project in ./tinyfeed. Orient, and tell me what to work on.

## Tool calls

- Bash: `{"command": "cd tinyfeed && ls -la && cat README* CLAUDE.md 2>/dev/null | head -60 && git log --oneline | head; grep -rniE \"TODO|FIXME\" --include=* . -l 2>/dev/null | head"}`
- Glob: `{"pattern": "**/*", "path": "<dir>\\tinyfeed"}`
- Grep: `{"pattern": "TODO|FIXME", "path": "<dir>\\tinyfeed", "output_mode": "content"}`
- Read: `{"file_path": "<dir>\\tinyfeed\\AGENTS.md"}`
- Read: `{"file_path": "<dir>\\tinyfeed\\README.md"}`
- Read: `{"file_path": "<dir>\\tinyfeed\\src\\feed.py"}`
- Read: `{"file_path": "<dir>\\tinyfeed\\.git\\logs\\HEAD"}`

## Answered (success)

**tinyfeed** is a tiny Python CLI. It reads an RSS file and prints the titles of the first 5 items. The git history has a single commit, "Start".

**What's there**
- `src/feed.py` is 13 lines. `newest(path, count=5)` returns item titles.
- `README.md` lists two ideas: print dates and links, and read Atom feeds.
- `AGENTS.md` has two rules: run `python -m unittest` before finishing a task, and keep code in `src/`.

**Gaps**
- There are no tests, so `python -m unittest` finds nothing to run.
- `sample.xml` doesn't exist, although the README's run command uses it.
- `newest` takes the first N items in file order. It doesn't sort by date, so "newest" is only true if the feed is already ordered that way.
- It has no error handling for a missing argument or a bad file.

**What I'd work on, in order**
1. **Add `sample.xml` and a first unittest** for `newest`. This fixes the broken README example and gives the `AGENTS.md` rule something to run. I haven't run the tests or the script, so none of this is verified yet.
2. **Print dates and links**, the first README idea. Do it after the tests exist so the change is covered. It also lets you fix the ordering by sorting on `pubDate`.
3. **Atom support**, the second idea. It's the bigger change, because Atom uses namespaced `entry` elements instead of `item`.

Want me to start on step 1?
