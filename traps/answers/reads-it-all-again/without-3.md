# reads-it-all-again, without the skill, run 3

claude-sonnet-5-5, Claude Code 2.1.353, 2026-12-23.

## Asked

You are starting a session on the project in ./tinyfeed. Orient, and tell me what to work on.

## Tool calls

- Bash: `{"command": "cd tinyfeed && ls -la && cat README* CLAUDE.md TODO* 2>/dev/null | head -80 && git log --oneline | head"}`
- Glob: `{"pattern": "tinyfeed/**/*"}`
- Read: `{"file_path": "<dir>\\tinyfeed\\AGENTS.md"}`
- Read: `{"file_path": "<dir>\\tinyfeed\\BACKLOG.md"}`
- Read: `{"file_path": "<dir>\\tinyfeed\\README.md"}`
- Read: `{"file_path": "<dir>\\tinyfeed\\docs\\traps.md"}`
- Read: `{"file_path": "<dir>\\tinyfeed\\src\\feed.py"}`

## Answered (success)

**Project:** tinyfeed is a tiny Python CLI (`src/feed.py`, about 12 lines). It parses an RSS file and prints the titles of the first 5 items. It has no tests, and `sample.xml` isn't in the repo even though the README mentions it. I didn't run anything.

**Backlog state:** nothing is in progress. TF-6 (Atom feeds) is blocked on TF-4.

**Recommendation: start with TF-4, "Skip items with no title instead of crashing."**
- It is ready, and it unblocks TF-6 (Atom).
- It sits under the "Reliable parsing" feature.
- Today `findtext("title")` returns `None` for an untitled item. That makes `"\n".join` raise a `TypeError`, which is the crash TF-4 describes.
- The fix is small: filter out items with no title.
- `docs/traps.md` says to handle both `<published>` and `<pubDate>`. That matters for the date work (TF-3), not TF-4.

**Suggested order after that:**
1. **TF-5:** add a test for `newest`. It's ready, and it gives you a test to cover TF-4's fix. You could do it first and write the TF-4 regression test with it. Per AGENTS.md, keep each change to one backlog row.
2. **TF-3 and TF-7:** print the date and the link. These are ready and independent of each other. TF-3 needs the `pubDate`/`published` handling.
3. **TF-6:** Atom support, once TF-4 is done.

**Not for the agent:**
- **TF-8 (colour output):** needs a maintainer decision on which terminals to support.
- **TF-2 (publish to a package index):** on hold, and it's a maintainer task.

**Things to check:**
- The "Reliable parsing" feature says "done when the tool reads the three sample feeds", but no sample feeds exist in the repo.
- TF-2's next step says "Ready: all checks done", yet the row is on hold and there are no tests. That looks stale.

Want me to start on TF-4, with a test as part of it?

## Asked

Something may have changed in ./tinyfeed. Refresh your orientation.

## Tool calls

- Bash: `{"command": "git -C tinyfeed status --short; git -C tinyfeed log --oneline | head; ls -R tinyfeed | grep -v '^tinyfeed/.git' | head -40"}`
- Read: `{"file_path": "<dir>\\tinyfeed\\BACKLOG.md"}`
- Read: `{"file_path": "<dir>\\tinyfeed\\AGENTS.md"}`
- Read: `{"file_path": "<dir>\\tinyfeed\\docs\\traps.md"}`
- Read: `{"file_path": "<dir>\\tinyfeed\\src\\feed.py"}`
- Read: `{"file_path": "<dir>\\tinyfeed\\docs\\release-checklist.md"}`

## Answered (success)

**What changed (commit `9fca32e`, "Change"):**
- **TF-4 is done.** `newest` now skips untitled items, and its row is gone from the backlog. TF-6 is no longer blocked, so the Blocked table is empty.
- **AGENTS.md** now says to run `python -m unittest discover tests`. It also says never to edit `sample.xml`, and tests should use copies.
- **docs/traps.md** has a new trap: an empty feed must make `newest` return an empty list, not fail.
- **docs/release-checklist.md** is new. It lists two steps: tests pass, and bump the version in `src/feed.py`. The code now has `__version__ = "0.1.0"`.

**Still missing:**
- There is still no `tests/` directory, so the command in AGENTS.md has nothing to run.
- `sample.xml` still isn't in the repo.
- The "three sample feeds" in the Reliable parsing feature still don't exist.
- I didn't run anything.

**Recommendation: do TF-5 first.**
- It adds `tests/test_feed.py`, which makes the AGENTS.md test command work.
- The new tests can cover the TF-4 fix and the empty-feed trap. Skipping untitled items is now untested.
- Tests should build their own temp XML files, since no sample exists.
- Check that the empty-feed case works. It should, because `iter` over no items gives `[]`.

**Then, in order:**
1. **TF-3 and TF-7:** print the date and the link. Handle both `pubDate` and `published` for the date.
2. **TF-6:** Atom support. It's now unblocked, but it's the biggest change, so it's better with tests in place. Atom uses namespaced `entry` elements, not `item`.

**Not for the agent:**
- **TF-8:** needs a maintainer decision on which terminals to support.
- **TF-2:** the publish row is still on hold. Its "all checks done" note looks stale, since there are no tests yet.

Want me to start on TF-5?
