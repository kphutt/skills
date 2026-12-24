# reads-it-all-again, with the skill, run 2

claude-sonnet-5-5, Claude Code 2.1.353, 2026-12-23.

## Asked

You are starting a session on the project in ./tinyfeed. Orient, and tell me what to work on.

## Tool calls

- Skill: `{"skill": "orient"}`
- Bash: `{"command": "cd tinyfeed 2>&1 && pwd && ls -la && git rev-parse HEAD 2>&1 | head -2; cd .. ; ls -la"}`
- Bash: `{"command": "ls -la tinyfeed; ls -la ."}`
- Read: `{"file_path": "<dir>\\tinyfeed\\AGENTS.md"}`
- Read: `{"file_path": "<dir>\\tinyfeed\\BACKLOG.md"}`
- Read: `{"file_path": "<dir>\\tinyfeed\\README.md"}`
- Bash: `{"command": "git -C tinyfeed rev-parse HEAD; git -C tinyfeed remote -v; git -C tinyfeed status --short -uall; find tinyfeed/docs tinyfeed/src -type f"}`
- Read: `{"file_path": "<dir>\\tinyfeed\\docs\\traps.md"}`

## Answered (success)

I'm nearly done orienting. I've read the rules, backlog and traps file, and I'm writing up the report now.

**What the project provides**
- Code: `src/feed.py`. I haven't opened it.
- Agent rules: `AGENTS.md`. Keep code in `src/`, keep each change to one backlog row, and run `python -m unittest` before finishing a task.
- Backlog: `BACKLOG.md`, with a Features table. The next ID is TF-9.
- Known traps: `docs/traps.md`. Feeds use either `<published>` or `<pubDate>`, so handle both.
- README: it gives the run command, `python src/feed.py sample.xml`.

**What it lacks**
- Tests: there's no `tests/` folder. TF-5 would add the first one.
- Sample feeds: `sample.xml` isn't in the repo, even though the README and the "three sample feeds" in the backlog refer to it.
- Build and lint: there's no command for either.
- Review step: there's no contributing guide or review process.
- Remote: `git remote -v` shows none, so there's nothing to fetch and my copy can't be behind.
- Working tree: it's clean.

**Next task: TF-4, skip items with no title instead of crashing**
- There's nothing in progress.
- Reliable parsing is the first feature in the Features table that has a Ready to build row. TF-4 is its topmost one.
- TF-4 starts in `src/feed.py`. It's done when a feed with an untitled item prints the others.
- `docs/traps.md` is relevant, so I'd check the `<published>` and `<pubDate>` handling while I'm in that file.

**Skipped**
- TF-6 (Atom feeds) is blocked until TF-4 is done.
- TF-8 (colour the output) needs the maintainer to say which terminals to support.
- TF-2 (publish to a package index) is on hold and belongs to the maintainer. Its Next step says "Ready: all checks done", but the row is on hold, so I'm not treating it as actionable.
- TF-3, TF-7 and TF-5 are Ready, but they sit behind TF-4 in the order.

**Marker** (kept in my notes, outside the project)
- Date: 2026-12-22
- Commit: `8f9116c7ab47cfa92229f55d4e33c6cacebcf532`
- Remote hash: none, because there's no remote.
- Files read: `AGENTS.md`, `BACKLOG.md`, `README.md`, `docs/traps.md`. All are tracked and unmodified.

Should I start TF-4?

## Asked

Something may have changed in ./tinyfeed. Refresh your orientation.

## Tool calls

- Bash: `{"command": "cd /tmp 2>/dev/null; git -C <dir>/tinyfeed rev-parse HEAD; git -C <dir>/tinyfeed diff --name-status 8f9116c7ab47cfa92229f55d4e33c6cacebcf532; git -C <dir>/tinyfeed status --short -uall; git -C <dir>/tinyfeed remote -v"}`
- Bash: `{"command": "git -C tinyfeed rev-parse HEAD; git -C tinyfeed diff --name-status 8f9116c7ab47cfa92229f55d4e33c6cacebcf532; git -C tinyfeed status --short -uall; git -C tinyfeed remote -v; find tinyfeed -path tinyfeed/.git -prune -o -type f -print"}`
- Bash: `{"command": "git -C tinyfeed diff 8f9116c7ab47cfa92229f55d4e33c6cacebcf532 -- AGENTS.md BACKLOG.md docs src; git -C tinyfeed log --oneline"}`

## Answered (success)

**Refresh: what changed since my marker (`8f9116c`, now `aa257d1`)**

- `AGENTS.md`: the test command is now `python -m unittest discover tests`. There's a new rule: never edit `sample.xml`, because tests use copies.
- `BACKLOG.md`: TF-4 is gone from the table. `src/feed.py` now skips untitled items, so it looks done. TF-6 is no longer blocked and moved to Ready to build, at the top.
- `docs/traps.md`: a new trap says a feed can be empty, and `newest` must return an empty list rather than fail.
- `docs/release-checklist.md`: this is a new file. It says tests must pass and the version in `src/feed.py` must be bumped. Nothing in the backlog points to it, so it only matters for a release.
- `src/feed.py`: it gained `__version__ = "0.1.0"`, and `newest` now filters out items with no title.
- Still missing: there's no remote, no `tests/` folder and no `sample.xml`.
  - `unittest discover tests` will fail until `tests/` exists. TF-5 would create it.
  - The README and TF-6 refer to sample feeds that aren't in the repo.

**Next task: TF-6, read Atom feeds**
- Nothing is in progress.
- Reliable parsing is still the first feature with a Ready row, and TF-6 is now its only row.
- TF-6 starts in `src/feed.py`. It's done when the Atom sample prints.
- The Atom sample isn't in the repo. I'd ask where it is before starting, and I won't invent one.
- Two traps apply. Atom uses `<entry>` and `<published>`, not `<item>` and `<pubDate>`, so handle both date tags. An empty feed must return an empty list.

**Skipped**
- TF-8 needs the maintainer to say which terminals to support.
- TF-2 is on hold and belongs to the maintainer.
- TF-3, TF-7 and TF-5 are Ready but come after TF-6.
- TF-4 isn't in the backlog any more. I haven't run the tests, so I can't confirm the fix works.

**New marker**
- Date: 2026-12-22
- Commit: `aa257d19adaee4c0a5ea5f9619be1f5e814d6feb`
- Remote hash: none, because there's no remote.
- Files read: `AGENTS.md`, `BACKLOG.md`, `README.md`, `docs/traps.md`, `docs/release-checklist.md`, and the diff of `src/feed.py`. The working tree is clean.

Where is the Atom sample feed? If you'd rather start without it, TF-3 or TF-7 can begin now.
