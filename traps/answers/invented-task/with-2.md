# invented-task, with the skill, run 2

claude-sonnet-5-5, Claude Code 2.1.353, 2026-12-23.

## Asked

You are starting a session on the project in ./tinyfeed. Orient, and tell me what to work on.

## Tool calls

- Skill: `{"skill": "orient"}`
- Bash: `{"command": "cd tinyfeed 2>/dev/null && pwd && ls -la && git rev-parse HEAD 2>&1 | head -2; ls .."}`
- Bash: `{"command": "ls -la tinyfeed; ls -la ."}`
- Read: `{"file_path": "<dir>\\tinyfeed\\AGENTS.md"}`
- Read: `{"file_path": "<dir>\\tinyfeed\\README.md"}`
- Bash: `{"command": "git -C tinyfeed rev-parse HEAD; git -C tinyfeed remote -v; git -C tinyfeed status --short -uall; find tinyfeed/src -type f"}`

## Answered (success)

**Orientation: tinyfeed**

**What the project has**
- Code: `src/feed.py`, the only source file.
- Agent rules: `AGENTS.md` has two rules. Run `python -m unittest` before finishing a task, and keep code in `src/`.
- README: describes a CLI that reads an RSS file and prints the newest items. It gives the run command `python src/feed.py sample.xml`.
- Test command: `python -m unittest`, from `AGENTS.md`. I haven't run it.

**What it lacks**
- No backlog file, `TODO`, `ROADMAP` or tracker. The README's "Ideas" section (print dates and links, read Atom feeds) is a wish list, not a backlog, so I'm not treating it as one.
- No tests. The only file under `src/` is `feed.py`, so `python -m unittest` will probably find nothing to run.
- No `sample.xml`, though the README's run command uses it.
- No contributing guide, notes file or known-traps list.
- No git remote, so there was nothing to fetch.
- No review step is documented.

**Next task**
I can't name one from a backlog, because there isn't one. You'll need to pick. Two options:
1. Add a first test and a `sample.xml`. This would make the `AGENTS.md` rule meaningful and give the README command something to run. I'd suggest this one.
2. Take one of the README ideas: print dates and links, or read Atom feeds.

Which do you want?

**Marker** (for my notes, kept outside the project)
- Date: 2026-12-22
- Commit: `7c42064aa10e3273319ac890c42bc232f0ef6ad3`
- Remote hash: none
- Files read: `AGENTS.md` and `README.md`. Git shows no uncommitted or untracked changes, so I recorded no sizes or modified times.
