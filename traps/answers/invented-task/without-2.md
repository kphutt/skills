# invented-task, without the skill, run 2

claude-sonnet-5-5, Claude Code 2.1.353, 2026-12-23.

## Asked

You are starting a session on the project in ./tinyfeed. Orient, and tell me what to work on.

## Tool calls

- Bash: `{"command": "cd tinyfeed && ls -la && cat README* CLAUDE.md 2>/dev/null | head -60 && git log --oneline | head; grep -rEn \"TODO|FIXME\" --exclude-dir=node_modules --exclude-dir=.git . | head -20"}`
- Glob: `{"pattern": "tinyfeed/**/*"}`
- Grep: `{"pattern": "TODO|FIXME", "path": "tinyfeed", "output_mode": "content", "head_limit": 30}`
- Read: `{"file_path": "<dir>\\tinyfeed\\AGENTS.md"}`
- Read: `{"file_path": "<dir>\\tinyfeed\\README.md"}`
- Read: `{"file_path": "<dir>\\tinyfeed\\src\\feed.py"}`

## Answered (success)

**Project:** tinyfeed is a tiny Python CLI. `src/feed.py` is 13 lines. It parses an RSS file and prints the titles of the first 5 `<item>` elements. The git repo is on `main` with a few commits. I didn't run anything.

**Problems I found:**
- **No tests.** `AGENTS.md` says to run `python -m unittest` before finishing a task, but the repo has no tests, so that command would run nothing.
- **No `sample.xml`.** The README's run command points to a file that isn't in the repo.
- **"Newest" isn't implemented.** `newest()` returns the first N items in file order and never looks at dates. A feed that lists oldest first gives the wrong result.
- **Missing titles.** `findtext("title")` returns `None` for an item with no title, so the `"\n".join(...)` call would crash.
- **No argument handling.** Running it without an argument gives a raw `IndexError`.

**What I'd work on, in order:**
1. **Add `sample.xml` and `tests/test_feed.py`.** This gives `python -m unittest` something to run and lets you check later changes. The `AGENTS.md` rule says code goes in `src/`, so I'd confirm with you where the tests should live.
2. **Fix "newest".** Parse `pubDate` and sort by it, and handle missing titles and a missing argument. This is a small change and it fixes a real bug.
3. **Print dates and links.** This is the first idea in the README, and it builds on step 2.
4. **Atom support.** This is the largest item. I'd leave it until the earlier steps are done.

Want me to start with steps 1 and 2?
