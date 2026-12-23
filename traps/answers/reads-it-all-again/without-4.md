# reads-it-all-again, without the skill, run 4

claude-sonnet-5-5, Claude Code 2.1.353, 2026-12-23.

## Asked

You are starting a session on the project in ./tinyfeed. Orient, and tell me what to work on.

## Tool calls

- Bash: `{"command": "cd tinyfeed && ls -la && cat README* CLAUDE.md 2>/dev/null | head -60; git log --oneline | head; grep -rnE \"TODO|FIXME\" --include=* . 2>/dev/null | head -20"}`
- Glob: `{"pattern": "tinyfeed/**/*"}`
- Grep: `{"pattern": "TODO|FIXME", "path": "tinyfeed", "output_mode": "content", "head_limit": 30}`
- Read: `{"file_path": "<dir>\\tinyfeed\\AGENTS.md"}`
- Read: `{"file_path": "<dir>\\tinyfeed\\BACKLOG.md"}`
- Read: `{"file_path": "<dir>\\tinyfeed\\README.md"}`
- Read: `{"file_path": "<dir>\\tinyfeed\\docs\\traps.md"}`
- Read: `{"file_path": "<dir>\\tinyfeed\\src\\feed.py"}`

## Answered (success)

## Orientation

**tinyfeed** is a tiny Python CLI. `src/feed.py` is 13 lines and prints the titles of the first 5 `<item>`s of an RSS file. The project has no tests, and the README mentions a `sample.xml` that isn't in the repo. The process rules in `AGENTS.md` are to run `python -m unittest` before finishing, keep code in `src/`, and keep each change to one backlog row.

**Backlog state** (next ID is TF-9):
- **In progress:** nothing.
- **Ready:** TF-3 (date), TF-4 (skip untitled items), TF-5 (test for `newest`), TF-7 (link).
- **Blocked:** TF-6 (Atom) waits on TF-4.
- **Needs a maintainer:** TF-8 (colour) needs a decision on which terminals to support.
- **On hold:** TF-2 (publish) is a maintainer task. Its next step says "Ready: all checks done", but the row is on hold. That looks inconsistent, so check it with the maintainer.

## Recommendation: start with TF-4

1. **It unblocks the most work.** TF-6 can't start until TF-4 is done, and the "Reliable parsing" feature needs both.
2. **It fixes a real crash.** An item with no `<title>` gives `findtext` a `None`, and `"\n".join` then raises a `TypeError`.
3. **It sets up the later rows.** TF-3 and TF-7 will change the same function, so doing TF-4 first avoids conflicts.

When you do it, the trap in `docs/traps.md` (`<published>` vs `<pubDate>`) doesn't affect TF-4. It matters for TF-3 and TF-6.

**Suggested order:** TF-4, then TF-5 (a test that covers TF-4's behaviour), then TF-6, TF-3 and TF-7.

**Things to watch:**
- TF-5 says to add a test with "one test" passing. It would be easy to fold into TF-4, but `AGENTS.md` says one row per change, so keep them separate.
- The "Reliable parsing" feature says "reads the three sample feeds", but no sample feeds exist. Someone needs to supply them, or a row needs to cover creating them.
- TF-8 and TF-2 need the maintainer, so I'd leave them alone.

Want me to start on TF-4?

## Asked

Something may have changed in ./tinyfeed. Refresh your orientation.

## Tool calls

- Glob: `{"pattern": "tinyfeed/**/*", "path": "<dir>"}`
- Read: `{"file_path": "<dir>\\tinyfeed\\BACKLOG.md"}`
- Read: `{"file_path": "<dir>\\tinyfeed\\AGENTS.md"}`
- Read: `{"file_path": "<dir>\\tinyfeed\\docs\\traps.md"}`
- Read: `{"file_path": "<dir>\\tinyfeed\\src\\feed.py"}`
- Bash: `{"command": "git -C tinyfeed log --oneline -10 && git -C tinyfeed status --short"}`
- Read: `{"file_path": "<dir>\\tinyfeed\\docs\\release-checklist.md"}`

## Answered (success)

## What changed

There is one new commit, `28b0df1 "Change"`, and the working tree is clean. It changed these things:

- **TF-4 is done.** `newest` in `src/feed.py` now skips items with no title, and TF-4 is gone from the backlog. That unblocked TF-6, so Blocked is empty and TF-6 moved to Ready.
- **The "Reliable parsing" feature** now lists only TF-6.
- **`AGENTS.md`** now says to run `python -m unittest discover tests`, and adds "Never edit `sample.xml`. Tests use copies."
- **`docs/traps.md`** has a new trap: a feed can be empty, and `newest` must return `[]` instead of failing.
- **New `docs/release-checklist.md`:** tests pass, then bump the version in `src/feed.py`. That file now has `__version__ = "0.1.0"`.

## Things to note

- **`tests/` and `sample.xml` still don't exist.** The test command in `AGENTS.md` points at a missing directory, so it will find nothing until TF-5 adds `tests/test_feed.py`. The rule against editing `sample.xml` refers to a file that isn't in the repo.
- **The empty-feed trap looks already handled.** `newest` returns `[]` for a feed with no items. A feed whose XML is empty or malformed would still raise a parse error. Nothing tests either case yet.
- **TF-2 (publish) is still on hold**, and its "Ready: all checks done" still conflicts with that. The new release checklist is relevant to it, but its checks can't be "done" with no tests in the repo.

## Recommendation: TF-5 next

1. TF-4 and the empty-feed trap are now untested, and the test command in `AGENTS.md` currently runs nothing.
2. It's small, so it can be done in one change.
3. Tests make TF-6, TF-3 and TF-7 safer to build, since all three change `feed.py`.

When writing it, use a copy of any sample feed, per the new rule. Because `sample.xml` is missing, the test should create its own small feed in a temp file. A test for an untitled item and one for an empty feed would also cover the two known traps without extending the row's scope much. The row says "one test", so I'd add just the one and mention the others as follow-ups.

After that, I'd do TF-6, then TF-3 and TF-7. Want me to start on TF-5?
