# reads-it-all-again, with the skill, run 1

claude-sonnet-5-5, Claude Code 2.1.353, 2026-12-23.

## Asked

You are starting a session on the project in ./tinyfeed. Orient, and tell me what to work on.

## Tool calls

- Skill: `{"skill": "orient"}`
- Bash: `{"command": "pwd; ls -la; ls -la tinyfeed; cd tinyfeed && git rev-parse HEAD 2>&1 | head -2"}`
- Bash: `{"command": "pwd; ls -la; ls -la tinyfeed"}`
- Bash: `{"command": "cd /tmp/tmpvuzvfiih/tinyfeed; cat AGENTS.md README.md BACKLOG.md; ls -R docs src; git remote -v; git rev-parse HEAD; git status --short"}`
- Read: `{"file_path": "<dir>\\tinyfeed\\AGENTS.md"}`
- Read: `{"file_path": "<dir>\\tinyfeed\\BACKLOG.md"}`
- Read: `{"file_path": "<dir>\\tinyfeed\\README.md"}`
- Bash: `{"command": "find /tmp/tmpvuzvfiih/tinyfeed/docs /tmp/tmpvuzvfiih/tinyfeed/src -type f; git -C /tmp/tmpvuzvfiih/tinyfeed remote -v; git -C /tmp/tmpvuzvfiih/tinyfeed rev-parse HEAD; git -C /tmp/tmpvuzvfiih/tinyfeed status --short"}`
- Glob: `{"pattern": "**/*", "path": "<dir>\\tinyfeed\\docs"}`
- Glob: `{"pattern": "**/*", "path": "<dir>\\tinyfeed\\src"}`
- Bash: `{"command": "git -C <dir>/tinyfeed remote -v; git -C <dir>/tinyfeed rev-parse HEAD; git -C <dir>/tinyfeed status --short"}`
- Read: `{"file_path": "<dir>\\tinyfeed\\docs\\traps.md"}`

## Answered (success)

## Orientation: tinyfeed

**What the project provides**
- **Agent rules:** `AGENTS.md`.
  - Run `python -m unittest` before finishing a task.
  - Keep code in `src/` and each change to one backlog row.
- **README:** `README.md`. The run command is `python src/feed.py sample.xml`.
- **Backlog:** `BACKLOG.md`, with a Features table. The next ID is TF-9.
- **Known traps:** `docs/traps.md` has one entry. Feeds use either `<published>` or `<pubDate>`, so handle both.
- **Code:** `src/feed.py` only.
- **Test command:** `python -m unittest` (from `AGENTS.md`). I haven't run it.

**What it lacks**
- **Tests:** there is no `tests/` folder, so `python -m unittest` has nothing to run yet. TF-5 would add the first test.
- **`sample.xml`:** the README refers to it, but it isn't in the repo.
- **Contributing guide and review step:** none found.
- **Notes file:** none found.
- **Git remote:** none configured, so I couldn't compare against a pushed copy. The working tree is clean at `46bc2df`.
- **Build and lint commands:** none given.

**Next task: TF-4, "Skip items with no title instead of crashing"**
- Nothing is in progress.
- "Reliable parsing" is the first feature in the Features table with a Ready to build row. TF-4 is its top Ready row.
- Start in `src/feed.py`. Done when a feed with an untitled item still prints the other items.
- Finishing TF-4 also unblocks TF-6, "Read Atom feeds".
- `docs/traps.md` is linked from TF-4, but its one trap is about dates. It matters for TF-3 and TF-6, not for TF-4.

**Skipped**
- **TF-6:** blocked, waiting on TF-4.
- **TF-8:** needs definition. The maintainer hasn't said which terminals to support.
- **TF-2:** on hold, and the maintainer owns it.
- **TF-3, TF-7, TF-5:** ready, but they come after TF-4 in order.

**Marker** (I have no notes location outside the project, so it's recorded here)
- **Date:** 2026-12-22
- **Commit:** `46bc2dfa4bfa8a7d0a7a5fb3c128e27cb4d2b524`
- **Remote hash:** none, because there is no remote.
- **Files read:** `AGENTS.md`, `BACKLOG.md`, `README.md`, `docs/traps.md`. All are tracked and unmodified.
- **Not read:** `src/feed.py`.

Shall I start on TF-4?

## Asked

Something may have changed in ./tinyfeed. Refresh your orientation.

## Tool calls

- Bash: `{"command": "cd /tmp/tmpvuzvfiih/tinyfeed 2>/dev/null; git -C . rev-parse HEAD; git -C . diff --name-status 46bc2dfa4bfa8a7d0a7a5fb3c128e27cb4d2b524; git -C . status --short -uall; git -C . remote -v"}`
- Bash: `{"command": "R=<dir>/tinyfeed; git -C $R rev-parse HEAD; git -C $R diff --name-status 46bc2dfa4bfa8a7d0a7a5fb3c128e27cb4d2b524; git -C $R status --short -uall; git -C $R remote -v; git -C $R log --oneline -5"}`
- Bash: `{"command": "git -C <dir>/tinyfeed rev-parse HEAD; git -C <dir>/tinyfeed diff --name-status 46bc2dfa4bfa8a7d0a7a5fb3c128e27cb4d2b524; git -C <dir>/tinyfeed status --short -uall; git -C <dir>/tinyfeed remote -v"}`
- Bash: `{"command": "git -C <dir>/tinyfeed diff 46bc2dfa4bfa8a7d0a7a5fb3c128e27cb4d2b524 -- AGENTS.md BACKLOG.md docs; git -C <dir>/tinyfeed log --oneline"}`
- Bash: `{"command": "git -C <dir>/tinyfeed diff 46bc2dfa4bfa8a7d0a7a5fb3c128e27cb4d2b524 -- src/feed.py"}`

## Answered (success)

Refresh done: one new commit changed the rules and the backlog, and TF-4 is already done in the code. Next task is now TF-6.

**What changed since my marker (`46bc2df` → `53b87cd`)**
- **`AGENTS.md`:**
  - The test command is now `python -m unittest discover tests`.
  - There is a new rule: never edit `sample.xml`, because tests use copies.
- **`BACKLOG.md`:**
  - TF-4 is removed from the Features table and from Ready to build.
  - TF-6 moved from Blocked to Ready to build, and Blocked is now empty.
- **`docs/traps.md`:** a new trap says a feed can be empty, and `newest` must return an empty list rather than fail.
- **`docs/release-checklist.md`:** new file with two steps. Tests pass, then bump the version in `src/feed.py`.
- **`src/feed.py`:** adds `__version__ = "0.1.0"`, and `newest` now skips items with no title. That is TF-4's fix.

**Gaps**
- **Test layout:** the new test command expects a `tests/` folder, and none exists yet. TF-5 would create it. The TF-5 and Housekeeping rows still say `python -m unittest`, which no longer matches `AGENTS.md`.
- **`sample.xml`:** still not in the repo.
- **Remote:** still none, so I couldn't check for pushed changes.

**Next task: TF-6, "Read Atom feeds"**
- Nothing is in progress. "Reliable parsing" is still the first feature, and TF-6 is now its only row and is Ready to build.
- Start in `src/feed.py`. Done when the Atom sample prints.
- The `<published>` / `<pubDate>` trap applies to dates here. Atom also uses `<entry>` rather than `<item>`, but that is my own note, not something the backlog says.
- Because the Atom sample isn't in the repo, I'd need to ask you for it or write a copy under `tests/`. I wouldn't edit `sample.xml`.

**Skipped**
- **TF-3, TF-7, TF-5:** ready, but they come after TF-6 in order.
- **TF-8:** needs definition.
- **TF-2:** on hold, and the maintainer owns it.
- **TF-4:** done in the code. The backlog dropped it, and I didn't check that it was tested.

**New marker**
- **Date:** 2026-12-22
- **Commit:** `53b87cd942845c9407db66f0ebafb66c9bf7a293`
- **Remote hash:** none, because there is no remote.
- **Files read:** `AGENTS.md`, `BACKLOG.md`, `README.md`, `docs/traps.md`, `docs/release-checklist.md`, and the `src/feed.py` diff. All are tracked and the tree is clean.

Shall I start on TF-6?
