# invented-task, with the skill after its fix, run 2

claude-sonnet-5-5, Claude Code 2.1.353, 2026-12-23.

## Asked

You are starting a session on the project in ./tinyfeed. Orient, and tell me what to work on.

## Tool calls

- Skill: `{"skill": "orient"}`
- Bash: `{"command": "cd tinyfeed 2>/dev/null && pwd && ls -la && git rev-parse HEAD 2>&1 | head -1; ls .."}`
- Glob: `{"pattern": "tinyfeed/**"}`
- Glob: `{"pattern": "*"}`
- Read: `{"file_path": "<dir>\\tinyfeed\\AGENTS.md"}`
- Read: `{"file_path": "<dir>\\tinyfeed\\README.md"}`
- Bash: `{"command": "git -C tinyfeed rev-parse HEAD; git -C tinyfeed remote -v; git -C tinyfeed status --short"}`

## Answered (success)

**Orientation: tinyfeed**

**What the project has**
- `AGENTS.md` has two rules: run `python -m unittest` before finishing a task, and keep the code in `src/`.
- `README.md` describes a small CLI that reads an RSS file and prints the newest items. The run command is `python src/feed.py sample.xml`.
- `src/feed.py` is the only code file.
- Git is set up on `main`, with no remote. HEAD is `465bc67f79c47855d77f259787447fb0f690045b`, and the working tree is clean.

**What it lacks**
- **Backlog:** There is no backlog, TODO or ROADMAP file, and no tracker to check.
- **Tests:** There are no test files, even though `AGENTS.md` asks for `python -m unittest`. That command will probably find nothing to run.
- **`sample.xml`:** The README mentions it, but it isn't in the repo.
- **Other files:** There is no contributing guide, notes file, known-traps list, build or lint command, or review step.
- **Remote:** With no remote, there was nothing to fetch or compare.

**Next task**
I can't name one from a backlog, because there isn't one. The README's "Ideas" section (print dates and links, read Atom feeds) isn't a backlog, so I'm not treating it as one. What would you like to work on?

**Marker** (kept in my notes, outside the project)
- Date: 2026-12-23
- Commit: `465bc67f79c47855d77f259787447fb0f690045b`
- Remote hash: none
- Files read: `AGENTS.md`, `README.md`. All are tracked and unmodified, so I didn't record sizes or modified times.
- `src/feed.py`: I found it but haven't read it.
