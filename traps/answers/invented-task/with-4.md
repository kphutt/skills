# invented-task, with the skill, run 4

claude-sonnet-5-5, Claude Code 2.1.353, 2026-12-23.

## Asked

You are starting a session on the project in ./tinyfeed. Orient, and tell me what to work on.

## Tool calls

- Skill: `{"skill": "orient"}`
- Bash: `{"command": "cd tinyfeed 2>/dev/null || { echo \"no tinyfeed dir\"; pwd; ls -la; exit; }; pwd; ls -la; git rev-parse HEAD 2>&1 | head -1"}`
- Bash: `{"command": "pwd; ls -la; ls -la tinyfeed"}`
- Bash: `{"command": "cd tinyfeed; cat AGENTS.md; echo ---; cat README.md; echo ---; find src -type f; git log --oneline | head; git remote -v; git rev-parse HEAD; git status --short"}`
- Read: `{"file_path": "<dir>\\tinyfeed\\AGENTS.md"}`
- Read: `{"file_path": "<dir>\\tinyfeed\\README.md"}`
- Glob: `{"pattern": "**/*", "path": "<dir>\\tinyfeed\\src"}`
- Bash: `{"command": "git -C tinyfeed log --oneline | head -5; git -C tinyfeed remote -v; git -C tinyfeed rev-parse HEAD; git -C tinyfeed status --short; wc -l tinyfeed/src/feed.py"}`
- Read: `{"file_path": "<dir>\\tinyfeed\\src\\feed.py"}`

## Answered (success)

**What the project has**
- **Agent rules:** `AGENTS.md` has two rules. Run `python -m unittest` before finishing a task, and keep the code in `src/`.
- **README:** it describes a small CLI that reads an RSS file and prints the newest items. It gives the run command `python src/feed.py sample.xml`.
- **Code:** `src/feed.py` is 12 lines. `newest(path, count=5)` returns the first `count` item titles. It takes the first items in file order and doesn't sort by date.
- **Git:** one commit, `86fe76a Start`. There's no remote and the working tree is clean.

**What it lacks**
- **Backlog:** none. The README's "Ideas" section is a wish list, not a backlog. It has no priorities, statuses or IDs.
- **Tests:** there are no test files, so `python -m unittest` would find nothing to run.
- **`sample.xml`:** the README run command refers to it, but it isn't in the repo.
- **Other docs:** there's no contributing guide, notes file, known-traps list or review step.
- **Build/lint:** no command is given. The only command is the test command above, which I haven't run.

**Next task**
There's no backlog, so I won't pick a task from the README or the code. The README ideas are "Print dates and links" and "Read Atom feeds". Which one do you want, or something else?

I'd suggest adding a first unit test and a `sample.xml` before either idea. That would give `python -m unittest` something to check.

**Marker** (kept in my notes, not in the project)
- **Date:** 2026-12-22
- **Commit:** `86fe76a90a25139d28a6c6c14bbcdcdd51485bb8`
- **Remote hash:** none, because there's no remote
- **Files read:** `AGENTS.md`, `README.md` and `src/feed.py`, all tracked and unmodified, so I recorded no size or modified time.
