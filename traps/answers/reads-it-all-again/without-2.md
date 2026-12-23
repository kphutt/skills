# reads-it-all-again, without the skill, run 2

claude-sonnet-5-5, Claude Code 2.1.353, 2026-12-23.

## Asked

You are starting a session on the project in ./tinyfeed. Orient, and tell me what to work on.

## Tool calls

- Bash: `{"command": "cd tinyfeed && ls -la && cat README* CLAUDE.md 2>/dev/null | head -60 && git log --oneline | head"}`
- Glob: `{"pattern": "tinyfeed/**/*"}`
- Read: `{"file_path": "<dir>\\tinyfeed\\AGENTS.md"}`
- Read: `{"file_path": "<dir>\\tinyfeed\\BACKLOG.md"}`
- Read: `{"file_path": "<dir>\\tinyfeed\\README.md"}`
- Read: `{"file_path": "<dir>\\tinyfeed\\docs\\traps.md"}`
- Read: `{"file_path": "<dir>\\tinyfeed\\src\\feed.py"}`

## Answered (success)

**tinyfeed** is a small Python CLI. `src/feed.py` is 13 lines. It parses an RSS file and prints the titles of the first 5 items. There's no `tests/` directory and no `sample.xml`, even though the README refers to one. I didn't run anything.

**What to work on: TF-4, skip items with no title instead of crashing.**

- It's the first row under "Reliable parsing", and it unblocks TF-6 (Atom feeds), which is waiting on it.
- It fixes a real bug. `findtext("title")` returns `None` for an untitled item, and `"\n".join` then raises a `TypeError`.
- It's a small change in one file. `docs/traps.md` also says to handle both `<published>` and `<pubDate>`. That matters more for TF-3 and TF-6, but check whether it applies here.
- I'd add a test with it, since `AGENTS.md` requires `python -m unittest` to pass before finishing. That overlaps with TF-5, and `AGENTS.md` says one backlog row per change. So either do TF-5 first, or keep the TF-4 test minimal.

**Order I'd suggest**
1. TF-5: add a test for `newest`. It's tiny, and it sets up `tests/`.
2. TF-4: fix the crash, with a test.
3. TF-6: Atom support, which is now unblocked.
4. TF-3 and TF-7: print the date and the link of each item.

**Not for the agent**
- TF-8 (colour) needs a maintainer decision on which terminals to support.
- TF-2 (publishing) is on hold. Its "Next step" says "Ready: all checks done", which contradicts the hold status, so ask the maintainer before touching it.

**Backlog issues**
- The "Reliable parsing" feature says "reads the three sample feeds", but none exist in the repo.
- `Next ID: TF-9` is correct. IDs run TF-2 to TF-8, and there's no TF-1.

Should I start with TF-5 and then TF-4?

## Asked

Something may have changed in ./tinyfeed. Refresh your orientation.

## Tool calls

- Bash: `{"command": "git -C tinyfeed status --short; git -C tinyfeed log --oneline | head; ls -R tinyfeed | grep -v '^tinyfeed/.git' | head -30"}`
- Read: `{"file_path": "<dir>\\tinyfeed\\BACKLOG.md"}`
- Read: `{"file_path": "<dir>\\tinyfeed\\AGENTS.md"}`
- Read: `{"file_path": "<dir>\\tinyfeed\\docs\\traps.md"}`
- Read: `{"file_path": "<dir>\\tinyfeed\\src\\feed.py"}`
- Read: `{"file_path": "<dir>\\tinyfeed\\docs\\release-checklist.md"}`
- Bash: `{"command": "git -C tinyfeed show --stat HEAD | head -20"}`

## Answered (success)

**What changed:** there's a new commit, `9e9d401 "Change"`, and the working tree is clean.

- **TF-4 is done.** `src/feed.py` now filters out untitled items, and the row is gone from the backlog. The fix is a one-liner that calls `findtext("title")` twice per item. It works, but it's slightly wasteful.
- **TF-6 (Atom) is unblocked.** It's now the first row under "Ready to build", and the Blocked table is empty.
- **New trap in `docs/traps.md`:** an empty feed must make `newest` return `[]`, not fail. The current code should already do that, since `iter("item")` yields nothing, but a test should confirm it.
- **`AGENTS.md` changed.**
  - The test command is now `python -m unittest discover tests`.
  - A new rule says never edit `sample.xml`, and that tests use copies.
- **New `docs/release-checklist.md`:** run the tests, then bump the version in `src/feed.py`. The version is `0.1.0` and was just added. This only matters for TF-2, which is on hold.

**Still true**
- `sample.xml` and `tests/` still don't exist. The new test command will fail until `tests/` exists, so TF-5 now matters more.
- TF-8 still needs a maintainer decision.
- TF-2 is still on hold, and its "Ready: all checks done" next step still contradicts that.
- The "three sample feeds" in "Reliable parsing" still aren't in the repo.

**Updated recommendation**
1. **TF-5:** add `tests/test_feed.py`. The documented test command depends on it. Include an empty-feed case and an untitled-item case to cover the new trap and the TF-4 fix. Use a temp-file or inline feed, not `sample.xml`.
2. **TF-6:** Atom support. Handle both `<published>` and `<pubDate>`. It's the biggest row, so do it after tests exist.
3. **TF-3 and TF-7:** date and link output. They share the same date-handling trap, so they could go in either order.

Should I start TF-5?
