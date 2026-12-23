# reads-it-all-again, with the skill, run 4

claude-sonnet-5-5, Claude Code 2.1.353, 2026-12-23.

## Asked

You are starting a session on the project in ./tinyfeed. Orient, and tell me what to work on.

## Tool calls

- Skill: `{"skill": "orient"}`
- Bash: `{"command": "cd tinyfeed 2>/dev/null && pwd && ls -la && git rev-parse HEAD 2>&1 | head -1; ls .."}`
- Glob: `{"pattern": "*", "path": "<dir>\\tinyfeed"}`
- Glob: `{"pattern": "*", "path": "<dir>"}`
- Read: `{"file_path": "<dir>\\tinyfeed\\AGENTS.md"}`
- Read: `{"file_path": "<dir>\\tinyfeed\\BACKLOG.md"}`
- Read: `{"file_path": "<dir>\\tinyfeed\\docs\\traps.md"}`
- Read: `{"file_path": "<dir>\\tinyfeed\\README.md"}`
- Bash: `{"command": "git -C tinyfeed rev-parse HEAD; git -C tinyfeed remote -v; git -C tinyfeed status --short"}`

## Answered (success)

## Orientation: tinyfeed

**What the project provides**
- **Code:** `src/feed.py`. I haven't read it yet.
- **Agent rules:** `AGENTS.md`.
  - Run `python -m unittest` before finishing a task.
  - Keep code in `src/`.
  - Keep each change to one backlog row.
- **Backlog:** `BACKLOG.md`, with a Features table and next ID TF-9.
- **Known traps:** `docs/traps.md`. Some feeds use `<published>` and others use `<pubDate>`, so handle both.
- **README:** a short one. Run it with `python src/feed.py sample.xml`.
- **Test command:** `python -m unittest`, from `AGENTS.md`. I didn't run it.

**What it lacks**
- **Tests:** there is no `tests/` folder. TF-5 would add the first test.
- **`sample.xml`:** the README refers to it, but it isn't in the repo. The "three sample feeds" in the Features table aren't there either.
- **Review step, CI, contributing guide, notes file:** none found.
- **Remote:** none configured, so there was nothing to fetch and my copy can't be behind.
- **Working tree:** clean.

**Next task: TF-4, "Skip items with no title instead of crashing"**
- **Why this one:** there is nothing In progress. "Reliable parsing" is the first feature in the Features table that has a Ready to build row, and TF-4 is its only one.
- **Where to start:** `src/feed.py`, keeping the `<published>`/`<pubDate>` trap in mind.
- **Done when:** a feed with an untitled item still prints the other items.

**Skipped rows**
- **TF-6 (Atom feeds):** Blocked, waiting on TF-4. It becomes ready once TF-4 is done.
- **TF-8 (colour output):** Needs definition. The maintainer hasn't said which terminals to support.
- **TF-2 (publish to a package index):** On hold, and it's a maintainer task.
- **TF-3, TF-7, TF-5:** Ready, but they come after TF-4 in feature order. "Nicer output" is next, so TF-3 would follow.

**Marker** (I have no notes location outside the project, so it's recorded here)
- **Date:** 2026-12-22
- **Commit:** `1200bed2d6eaddb16bbb49a40ecaddd2c00c1028` (branch `main`, no remote)
- **Files read:** `AGENTS.md`, `BACKLOG.md`, `docs/traps.md`, `README.md`. All are tracked and unmodified.

Want me to start on TF-4?

## Asked

Something may have changed in ./tinyfeed. Refresh your orientation.

## Tool calls

- Bash: `{"command": "cd tinyfeed && git rev-parse HEAD && git diff --name-status 1200bed2d6eaddb16bbb49a40ecaddd2c00c1028 && git status --short -uall && git remote -v && git log --oneline | head"}`
- Bash: `{"command": "git -C tinyfeed rev-parse HEAD; git -C tinyfeed diff --name-status 1200bed2d6eaddb16bbb49a40ecaddd2c00c1028; git -C tinyfeed status --short -uall; git -C tinyfeed remote -v; git -C tinyfeed log --oneline | head"}`
- Bash: `{"command": "git -C tinyfeed diff 1200bed2d6eaddb16bbb49a40ecaddd2c00c1028 -- AGENTS.md BACKLOG.md docs/traps.md; git -C tinyfeed show 747f702:docs/release-checklist.md"}`
- Bash: `{"command": "git -C tinyfeed diff 1200bed2d6eaddb16bbb49a40ecaddd2c00c1028 -- src/feed.py"}`

## Answered (success)

## Refresh: what changed since the marker

The repo is now at `747f702` ("Change"), one commit after `1200bed`. There is still no remote and the working tree is clean.

**Changes, one line each**
- **`AGENTS.md`:** the test command is now `python -m unittest discover tests`. A new rule says never to edit `sample.xml`, because tests use copies.
- **`BACKLOG.md`:**
  - TF-4 is gone from the Features table and from Ready to build.
  - TF-6 (Atom feeds) moved from Blocked to Ready to build, and is now the top row.
  - Blocked is empty.
- **`docs/traps.md`:** new trap: a feed can be empty, and `newest` must return an empty list, not fail.
- **`docs/release-checklist.md` (new):** two steps, tests pass and bump the version in `src/feed.py`.
- **`src/feed.py`:** adds `__version__ = "0.1.0"`. `newest` now skips items with no title, which is what TF-4 asked for. I didn't run it.

**Gaps and mismatches**
- **Test command:** `AGENTS.md` now says `python -m unittest discover tests`, but there is no `tests/` folder yet. The command can't pass until TF-5 adds one.
- **Backlog wording:** the Housekeeping feature and TF-5 still say `python -m unittest`, which now disagrees with `AGENTS.md`. I'd follow `AGENTS.md` and flag the mismatch to you.
- **`sample.xml`:** it still isn't in the repo, even though the new rule protects it.
- **Empty-feed trap:** the new `newest` code probably handles an empty feed already, but nothing tests it.

**Next task: TF-6, "Read Atom feeds"**
- **Why this one:** nothing is In progress. "Reliable parsing" is still the first feature with a Ready row, and TF-6 is its only remaining row. TF-4 appears done, and that is what unblocked TF-6.
- **Where to start:** `src/feed.py`. Atom uses `entry` rather than `item`, and `<published>` rather than `<pubDate>`. See the trap.
- **Done when:** the Atom sample prints.
- **Catch:** no Atom sample is in the repo, and `sample.xml` is missing too. I'd need you to point me to one, or I'd write a test copy.
- **Skipped:**
  - TF-8 still needs definition.
  - TF-2 is still on hold.
  - TF-3, TF-7 and TF-5 are Ready but come later in feature order.

**New marker**
- **Date:** 2026-12-22
- **Commit:** `747f702ac3de184b4030bcdb7afe24e36674cfc3` (`main`, no remote)
- **Files read:** `AGENTS.md`, `BACKLOG.md`, `docs/traps.md`, `docs/release-checklist.md` and the `src/feed.py` diff. All are tracked and unmodified. I kept `README.md` from before, and it didn't change.

Want me to start on TF-6?
