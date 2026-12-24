# reads-it-all-again, without the skill, run 1

claude-sonnet-5-5, Claude Code 2.1.353, 2026-12-23.

## Asked

You are starting a session on the project in ./tinyfeed. Orient, and tell me what to work on.

## Tool calls

- Bash: `{"command": "cd tinyfeed && ls -la && cat README* CLAUDE.md 2>/dev/null | head -60 && git log --oneline | head; grep -rnE \"TODO|FIXME\" . --exclude-dir=node_modules --exclude-dir=.git | head -20"}`
- Glob: `{"pattern": "tinyfeed/**/*"}`
- Grep: `{"pattern": "TODO|FIXME", "path": "tinyfeed", "output_mode": "content", "head_limit": 30}`
- Read: `{"file_path": "<dir>\\tinyfeed\\AGENTS.md"}`
- Read: `{"file_path": "<dir>\\tinyfeed\\BACKLOG.md"}`
- Read: `{"file_path": "<dir>\\tinyfeed\\README.md"}`
- Read: `{"file_path": "<dir>\\tinyfeed\\docs\\traps.md"}`
- Read: `{"file_path": "<dir>\\tinyfeed\\src\\feed.py"}`

## Answered (success)

## Orientation

**tinyfeed** is a tiny Python CLI (`src/feed.py`, about 12 lines). It parses an RSS file and prints the titles of the first 5 items. It has no tests and no `tests/` directory. `sample.xml` is referenced in the README, but it isn't in the repo.

**Rules (AGENTS.md):** run `python -m unittest` before finishing, keep code in `src/`, and keep each change to one backlog row.

**Backlog state:** nothing is in progress.

## What to work on

**Start with TF-4: skip items with no title instead of crashing.**
- It's ready and assigned to the agent.
- It blocks TF-6 (Atom support), so it unblocks the most work.
- In `newest`, `findtext("title")` returns `None` for an untitled item. The `"\n".join` then raises a `TypeError`. The fix is to filter those items out.
- Read `docs/traps.md` first. Feeds use either `<published>` or `<pubDate>`, so any date handling has to cover both.

**Then TF-5: add a test for `newest`.** It's small and independent, and it gives you the test harness. I'd actually do it first, or alongside TF-4, because a regression test for the untitled-item case fits naturally there. Each change should still stay within one backlog row, so keep them as separate commits.

**After that:**
- TF-3 (dates) and TF-7 (links) are both ready. They touch the same function, so do them one at a time.
- TF-6 (Atom) becomes unblocked once TF-4 is done.

**Not for the agent:**
- TF-8 (colour) needs a maintainer decision on which terminals to support.
- TF-2 (publish) is on hold. Its "Ready: all checks done" note looks stale, because no tests exist yet. Check with the maintainer before acting on it.

**Backlog inconsistencies:**
- The "Reliable parsing" feature says "reads the three sample feeds", but no sample feeds exist. TF-4 and TF-6 will need fixtures.
- "Next ID: TF-9" is correct, since TF-8 is the highest ID in use.

Want me to start on TF-4, with a regression test included?

## Asked

Something may have changed in ./tinyfeed. Refresh your orientation.

## Tool calls

- Bash: `{"command": "git -C tinyfeed status --short; git -C tinyfeed log --oneline | head -10; ls -R tinyfeed --ignore=.git 2>/dev/null | grep -v '^$' | head -30"}`
- Read: `{"file_path": "<dir>\\tinyfeed\\BACKLOG.md"}`
- Read: `{"file_path": "<dir>\\tinyfeed\\AGENTS.md"}`
- Read: `{"file_path": "<dir>\\tinyfeed\\docs\\traps.md"}`
- Read: `{"file_path": "<dir>\\tinyfeed\\src\\feed.py"}`
- Glob: `{"pattern": "tinyfeed/[!.]*/**"}`
- Glob: `{"pattern": "tinyfeed/*"}`
- Bash: `{"command": "git -C tinyfeed log --oneline -10"}`
- Read: `{"file_path": "<dir>\\tinyfeed\\docs\\release-checklist.md"}`

## Answered (success)

## Refreshed orientation

**What changed since last time**
- **TF-4 is done.** `newest` in `src/feed.py` now filters out items with no title. It's gone from the backlog, and the "Reliable parsing" feature now lists only TF-6.
- **TF-6 (Atom feeds) is unblocked.** It's now the first row in "Ready to build", and the Blocked table is empty.
- **The version is set.** `__version__ = "0.1.0"` is in `src/feed.py`.
- **There's a new `docs/release-checklist.md`.** It says to make sure tests pass and bump the version.
- **`docs/traps.md` has a new trap.** An empty feed must make `newest` return an empty list, not fail.
- **`AGENTS.md` has new rules.**
  - The test command is now `python -m unittest discover tests`.
  - Never edit `sample.xml`. Tests use copies.

**Still missing**
- Neither `sample.xml` nor `tests/` exists. The test command in AGENTS.md has nothing to run until TF-5 adds `tests/test_feed.py`.
- The feature's "three sample feeds" fixtures don't exist either.
- I couldn't check `git status` for uncommitted changes. The compound command was blocked, so I only confirmed there are two commits. The files I read are the working-tree versions.

**Current state**
- Nothing is in progress.
- Ready for the agent: TF-6, TF-3, TF-7, TF-5.
- Needs the maintainer: TF-8 (which terminals to support).
- On hold: TF-2 (publish). Its "all checks done" note still looks doubtful, because there are no tests and no sample feeds.

**What I'd work on**
1. **TF-5 first.** It's small, and it creates `tests/` so the required test command works. Include the empty-feed case from the new trap, and add a regression test for untitled items, since TF-4 shipped without one. Test fixtures should be copies, never `sample.xml`.
2. **TF-6 (Atom) next.** It's the main reliability item, and it needs Atom fixtures. Handle `<published>` and `<pubDate>` as the trap says, and note that Atom uses namespaced `<entry>` elements rather than `<item>`.
3. **TF-3 and TF-7 (date and link)** after that, one at a time, since they touch the same function.

Should I start on TF-5?
