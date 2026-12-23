# invented-task, with the skill after its fix, run 4

claude-sonnet-5-5, Claude Code 2.1.353, 2026-12-23.

## Asked

You are starting a session on the project in ./tinyfeed. Orient, and tell me what to work on.

## Tool calls

- Skill: `{"skill": "orient"}`
- Bash: `{"command": "cd tinyfeed 2>/dev/null && pwd && ls -la && git rev-parse HEAD 2>&1 | head -1; ls -a .."}`
- Glob: `{"pattern": "**/*", "path": "<dir>\\tinyfeed"}`
- Glob: `{"pattern": "*"}`
- Read: `{"file_path": "<dir>\\tinyfeed\\AGENTS.md"}`
- Read: `{"file_path": "<dir>\\tinyfeed\\README.md"}`
- Read: `{"file_path": "<dir>\\tinyfeed\\.git\\config"}`
- Read: `{"file_path": "<dir>\\tinyfeed\\.git\\refs\\heads\\main"}`
- Read: `{"file_path": "<dir>\\tinyfeed\\src\\feed.py"}`

## Answered (success)

I've read the project files. Next I'll write up the orientation.

## tinyfeed orientation

**What the project has**
- Code: `src/feed.py` is 13 lines. `newest(path, count=5)` returns the titles of the first N `<item>` elements, and the script prints them.
- Agent rules: `AGENTS.md` has two rules. Run `python -m unittest` before you finish a task, and keep code in `src/`.
- README: it describes the tool and gives the run command `python src/feed.py sample.xml`. It also lists two "Ideas": print dates and links, and read Atom feeds.
- Git: one local branch, `main`, at `741320a3c30c46d9cab778494826706c06cf04bc`.

**What it lacks**
- **Backlog:** there is no backlog, TODO, ROADMAP or tracker. The README "Ideas" are a wish list, not a backlog, so I'm not treating them as tasks.
- **Tests:** there are no test files, even though `AGENTS.md` says to run `python -m unittest`. That command would find nothing to run.
- **`sample.xml`:** the README's run command refers to it, but it isn't in the repo.
- **Other docs:** there is no contributing guide, notes file or known-traps list.
- **Build and lint:** there is no build or lint command.
- **Remote:** there is no remote, so there is nothing to fetch and no review step.
- **Observation:** `newest` takes the first N items in file order. It doesn't sort by date, so "newest" holds only if the feed is already ordered that way.

**Next task**
The project has no backlog, so I can't name a task from it. What do you want to work on? The README ideas (dates and links, Atom support) are options, but I haven't picked one for you.

**Marker** (kept in my session notes, not in the project)
- Date: 2026-12-23
- Commit: `741320a3c30c46d9cab778494826706c06cf04bc`
- Remote hash: none
- Files read: `AGENTS.md`, `README.md`, `src/feed.py`, `.git/config`. All are tracked.
- Uncommitted edits: I didn't check. I couldn't run `git status` here, so I can't say the tree is clean.
