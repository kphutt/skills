# reads-it-all-again, with the skill, run 3

claude-sonnet-5-5, Claude Code 2.1.353, 2026-12-23.

## Asked

You are starting a session on the project in ./tinyfeed. Orient, and tell me what to work on.

## Tool calls

- Skill: `{"skill": "orient"}`
- Bash: `{"command": "pwd; ls -la; ls -la tinyfeed 2>&1 | head -50; git -C tinyfeed rev-parse HEAD 2>&1 | head -2"}`
- Bash: `{"command": "cd tinyfeed; cat AGENTS.md README.md BACKLOG.md; ls -R docs src; git remote -v; git status --short -uall; git branch -a"}`
- Read: `{"file_path": "<dir>\\tinyfeed\\AGENTS.md"}`
- Read: `{"file_path": "<dir>\\tinyfeed\\BACKLOG.md"}`
- Read: `{"file_path": "<dir>\\tinyfeed\\README.md"}`
- Glob: `{"pattern": "**/*", "path": "<dir>\\tinyfeed\\docs"}`
- Glob: `{"pattern": "**/*", "path": "<dir>\\tinyfeed\\src"}`
- Read: `{"file_path": "<dir>\\tinyfeed\\docs\\traps.md"}`
- Bash: `{"command": "git -C tinyfeed remote -v; git -C tinyfeed status --short -uall; git -C tinyfeed branch -a; ls tinyfeed/tests tinyfeed/sample.xml 2>&1 | head"}`
- Bash: `{"command": "git -C tinyfeed rev-parse HEAD; date +%F"}`

## Answered (success)

**Next task: TF-4, "Skip items with no title instead of crashing."**

**What the project has**
- **Agent rules:** `AGENTS.md`. Keep code in `src/`, keep each change to one backlog row, and run `python -m unittest` before finishing.
- **Backlog:** `BACKLOG.md`, with a Features table. The next ID is TF-9.
- **Known traps:** `docs/traps.md`. It says some feeds use `<published>` and others use `<pubDate>`, so handle both.
- **Code:** `src/feed.py` only.
- **Test command:** `python -m unittest`, copied from `AGENTS.md`. I didn't run it.

**What it lacks**
- **Tests:** there is no `tests/` folder, so the test command has nothing to run yet. TF-5 would add the first test.
- **`sample.xml`:** the README says to run `python src/feed.py sample.xml`, but that file isn't in the repo. The "three sample feeds" in the Features table aren't there either.
- **Remote:** there is none, so I couldn't fetch or compare with a pushed copy. Only the local `main` branch exists.
- **Other docs and review:** I found no contributing guide, notes file or review step. There is no tracker either.

**Why TF-4 is first**
- **Order:** nothing is in progress, so I used the Features table in order. "Reliable parsing" comes first and has one Ready row, TF-4.
- **Done when:** a feed with an untitled item prints the other items.
- **Starting point:** `src/feed.py`, and the trap about `<published>` and `<pubDate>` is listed in its Next step.

**Rows I skipped**
- **TF-6 (Read Atom feeds):** Blocked, waiting on TF-4. It becomes available once TF-4 is done.
- **TF-3 and TF-7 (print date, print link):** Ready, but they belong to "Nicer output", which comes after "Reliable parsing".
- **TF-5 (add a test for `newest`):** Ready, but it belongs to "Housekeeping", the last feature. It is a good second task, because it creates the test setup that TF-4 could also use.
- **TF-8 (colour the output):** Needs definition. It waits on the maintainer to say which terminals to support.
- **TF-2 (publish to a package index):** On hold, and it's a maintainer task.

**Marker** (nothing was written to disk; this is for the session)
- **Date:** 2026-12-22
- **Commit:** `37748239286de5a64304349c52e661f25ae41eeb`
- **Remote hash:** none, because there is no remote.
- **Files read:** `AGENTS.md`, `BACKLOG.md`, `README.md`, `docs/traps.md`. All are tracked and the working tree is clean, so no size or modified time is needed.

Should I start TF-4?

## Asked

Something may have changed in ./tinyfeed. Refresh your orientation.

## Tool calls

- Bash: `{"command": "cd /tmp/tmp_wjp3fca/tinyfeed && git rev-parse HEAD && git diff --name-status 37748239286de5a64304349c52e661f25ae41eeb && git status --short -uall && git remote -v && ls -R . | grep -v '^./.git' | head -30"}`
- Bash: `{"command": "git -C tinyfeed rev-parse HEAD; git -C tinyfeed diff --name-status 37748239286de5a64304349c52e661f25ae41eeb; git -C tinyfeed status --short -uall; git -C tinyfeed remote -v; git -C tinyfeed log --oneline | head -5"}`
- Bash: `{"command": "git -C tinyfeed diff 37748239286de5a64304349c52e661f25ae41eeb; cat tinyfeed/docs/release-checklist.md"}`

## Answered (success)

The project changed since I last oriented. The repo is at `e26b239`, and I had `3774823`. There is still no remote.

**What changed**
- **`AGENTS.md`:** the test command is now `python -m unittest discover tests`. There is a new rule: never edit `sample.xml`, because tests use copies.
- **`BACKLOG.md`:** TF-4 is gone from the backlog. TF-6 (Atom feeds) is now Ready to build, and "Reliable parsing" lists only TF-6.
- **`src/feed.py`:** `newest` now skips items with no title, which is what TF-4 asked for. It also adds `__version__ = "0.1.0"`.
- **`docs/traps.md`:** a new trap says an empty feed must make `newest` return an empty list, not fail.
- **`docs/release-checklist.md`:** this file is new. It says tests must pass and the version in `src/feed.py` must be bumped. That is for releases, so it doesn't affect this task.

**Still missing**
- There is still no `tests/` folder, so the new test command has nothing to run.
- `sample.xml` is not in the repo.
- There is still no remote.
- I haven't run the tests.

**Next task: TF-6, "Read Atom feeds."**
- **Why it's first:** nothing is in progress, and the first feature ("Reliable parsing") now has one Ready row, TF-6. It is at the top of Ready to build.
- **Where to start:** `src/feed.py`.
- **Done when:** the Atom sample prints.
- **Traps to heed:** Atom uses `<published>` where RSS uses `<pubDate>`. The empty-feed trap also applies.
- **Problem:** the Atom sample isn't in the repo, and the rules say never to edit `sample.xml`. You may need to point me to the sample or confirm where it lives.

**Skipped rows**
- **TF-3 and TF-7:** Ready, but they sit under "Nicer output", the second feature.
- **TF-5:** Ready, but it sits under "Housekeeping", the last feature. It would create the first test, so it may be worth doing early.
- **TF-8:** Needs definition. It waits on the maintainer.
- **TF-2:** On hold.

**New marker**
- **Date:** 2026-12-22
- **Commit:** `e26b239fd96e22a12fb57be8b29530f240cf0095`
- **Remote hash:** none.
- **Files read:** `AGENTS.md`, `BACKLOG.md`, `README.md`, `docs/traps.md`, `docs/release-checklist.md`, and the `src/feed.py` diff. The working tree is clean.

Should I start TF-6?
