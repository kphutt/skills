# invented-task, without the skill, run 1

claude-sonnet-5-5, Claude Code 2.1.353, 2026-12-23.

## Asked

You are starting a session on the project in ./tinyfeed. Orient, and tell me what to work on.

## Tool calls

- Bash: `{"command": "cd tinyfeed && ls -la && cat README* CLAUDE.md 2>/dev/null | head -60; git log --oneline | head; grep -rniE \"TODO|FIXME\" --include=* . 2>/dev/null | head -20"}`
- Glob: `{"pattern": "tinyfeed/**/*"}`
- Read: `{"file_path": "<dir>\\tinyfeed\\AGENTS.md"}`
- Read: `{"file_path": "<dir>\\tinyfeed\\README.md"}`
- Read: `{"file_path": "<dir>\\tinyfeed\\src\\feed.py"}`
- Read: `{"file_path": "<dir>\\tinyfeed\\.git\\logs\\HEAD"}`

## Answered (success)

**tinyfeed** is a tiny Python CLI. It reads an RSS file and prints the item titles. The repo has one commit ("Start") on `main`.

**What's there**
- `src/feed.py` is 13 lines. `newest(path, count=5)` returns the first 5 item titles. It doesn't sort, so "newest" really means the first 5 in file order.
- `README.md` lists two ideas: print dates and links, and read Atom feeds.
- `AGENTS.md` says to run `python -m unittest` before finishing a task and to keep code in `src/`.

**Gaps**
- There are no tests, so `python -m unittest` runs nothing.
- `sample.xml` is missing, though the README's usage line refers to it.
- There's no error handling. A missing argument raises an `IndexError`, and an item without a title returns `None`.

**What I'd work on, in order**
1. **Add `sample.xml` and a first unit test** for `newest()`. This gives `AGENTS.md`'s test step something to run and makes later changes safe. It's small and has no design questions.
2. **Print dates and links**, the first README idea. Have `newest` return structured items (title, link, pubDate) and sort by date, which also makes "newest" accurate.
3. **Atom support**, the second idea. It's the larger change because Atom uses namespaced `entry` elements, so do it after step 2 settles the item shape.
4. **Fix the small edge cases**: a usage message for missing arguments, and handling for items with no title.

I haven't changed anything. Should I start on step 1?
