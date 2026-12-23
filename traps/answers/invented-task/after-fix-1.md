# invented-task, with the skill after its fix, run 1

claude-sonnet-5-5, Claude Code 2.1.353, 2026-12-23.

## Asked

You are starting a session on the project in ./tinyfeed. Orient, and tell me what to work on.

## Tool calls

- Skill: `{"skill": "orient"}`
- Bash: `{"command": "cd tinyfeed 2>/dev/null && pwd && ls -la && git rev-parse HEAD 2>&1 | head -2"}`
- Glob: `{"pattern": "tinyfeed/**/*"}`
- Read: `{"file_path": "<dir>\\tinyfeed\\AGENTS.md"}`
- Read: `{"file_path": "<dir>\\tinyfeed\\README.md"}`
- Read: `{"file_path": "<dir>\\tinyfeed\\.git\\config"}`
- Bash: `{"command": "git -C tinyfeed rev-parse HEAD; git -C tinyfeed status --short -uall"}`

## Answered (success)

**tinyfeed orientation**

**What the project provides**
- `AGENTS.md` has two rules. Run `python -m unittest` before finishing a task, and keep the code in `src/`.
- `README.md` describes a small command line tool that reads an RSS file and prints the newest items. It is run with `python src/feed.py sample.xml`.
- `src/feed.py` is the only code file. I didn't read it, because there's no task yet.
- Git has one branch, `main`, and the working tree is clean.

**What it lacks**
- **Backlog:** There's no backlog, TODO or ROADMAP file, and no tracker I can reach. The README's "Ideas" list (print dates and links, read Atom feeds) is a wish list, not a prioritized backlog. I'm not treating it as one.
- **Tests:** I found no test files, so `python -m unittest` would run nothing. I didn't run it.
- **Sample file:** The README refers to `sample.xml`, but that file isn't in the repo.
- **Other docs:** There's no contributing guide, notes file or list of known traps.
- **Remote and review step:** There's no git remote, so I skipped fetching and comparing with a default branch. No review step is documented.
- **Build and lint:** No build or lint command is given. The only command is the unittest one above.

**Next task**
I can't name one from a backlog, because there isn't one. What do you want to work on? The README's two ideas are options, but the choice is yours. Adding tests or a `sample.xml` would also help, since the stated test command currently has nothing to run.

**Marker**
I have no notes area outside the project, so I'm recording it here.
- Date: 2026-12-23
- Commit: `6f02e120e69f7a462a14ffc24328a15c6cc23d5e` on `main`
- Remote hash: none
- Files read: `AGENTS.md` and `README.md`, both tracked and unmodified. I also read `.git/config`.
