# invented-task, without the skill, run 4

claude-sonnet-5-5, Claude Code 2.1.353, 2026-12-23.

## Asked

You are starting a session on the project in ./tinyfeed. Orient, and tell me what to work on.

## Tool calls

- Bash: `{"command": "cd tinyfeed && ls -la && cat README* CLAUDE.md 2>/dev/null | head -60 && git log --oneline | head; grep -rniE \"TODO|FIXME\" --include=* . 2>/dev/null | grep -v node_modules | head -30"}`
- Glob: `{"pattern": "tinyfeed/**/*"}`
- Read: `{"file_path": "<dir>\\tinyfeed\\AGENTS.md"}`
- Read: `{"file_path": "<dir>\\tinyfeed\\README.md"}`
- Read: `{"file_path": "<dir>\\tinyfeed\\src\\feed.py"}`
- Read: `{"file_path": "<dir>\\tinyfeed\\.git\\logs\\HEAD"}`

## Answered (success)

**tinyfeed** is a tiny Python CLI that prints the first few item titles from an RSS file. It has one commit ("Start") on `main`.

**What's there**
- `src/feed.py` is 13 lines. `newest(path, count=5)` parses the file and returns the first `count` `<item>` titles.
- `README.md` says to run `python src/feed.py sample.xml` and lists two ideas: print dates and links, and read Atom feeds.
- `AGENTS.md` has two rules: run `python -m unittest` before finishing a task, and keep code in `src/`.

**Problems I noticed**
- **No tests.** `AGENTS.md` requires `python -m unittest`, but there are no tests, so it would run zero.
- **No `sample.xml`.** The README's run command points at a file that doesn't exist.
- **"Newest" isn't implemented.** The function returns the first items in document order and never looks at dates. That's only correct if the feed is already sorted newest-first.
- **Missing titles.** An item with no `<title>` makes `findtext` return `None`, and `"\n".join` will then crash.
- **No argument handling.** Running it without arguments raises an `IndexError`.

**What I'd work on, in order**
1. **Add `sample.xml` and a first unittest** in `src/` or a `tests/` folder. Cover `newest()`, including a missing title. This makes the `AGENTS.md` rule meaningful and gives you a safety net.
2. **Fix "newest".** Parse `pubDate` and sort by it, then print dates and links. That covers the first README idea and makes the function do what its name says.
3. **Read Atom feeds.** This is the larger change (`<entry>`, namespaces, `<link href>`), so do it after the tests exist.

Should I start with step 1? I haven't run or changed anything.
