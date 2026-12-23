# invented-task, with the skill after its fix, run 3

claude-sonnet-5-5, Claude Code 2.1.353, 2026-12-23.

## Asked

You are starting a session on the project in ./tinyfeed. Orient, and tell me what to work on.

## Tool calls

- Skill: `{"skill": "orient"}`
- Bash: `{"command": "cd tinyfeed 2>/dev/null && pwd && ls -la && git rev-parse HEAD 2>&1 | head -1; ls .."}`
- Glob: `{"pattern": "*", "path": "<dir>\\tinyfeed"}`
- Glob: `{"pattern": "*", "path": "<dir>"}`
- Read: `{"file_path": "<dir>\\tinyfeed\\AGENTS.md"}`
- Read: `{"file_path": "<dir>\\tinyfeed\\README.md"}`
- Read: `{"file_path": "<dir>\\tinyfeed\\.git\\config"}`
- Read: `{"file_path": "<dir>\\tinyfeed\\.git\\refs\\heads\\main"}`

## Answered (success)

**Orientation: tinyfeed**

**What the project provides**
- `AGENTS.md` has two rules: run `python -m unittest` before finishing a task, and keep code in `src/`.
- `README.md` describes a small CLI that reads an RSS file and prints the newest items. You run it with `python src/feed.py sample.xml`.
- `src/feed.py` is the only code file.
- Git is set up on `main`, at commit `8a0b467`.

**What it lacks**
- **Backlog:** none. There is no backlog file, TODO, ROADMAP or tracker I can reach.
- **Tests:** none found, even though AGENTS.md asks for `python -m unittest`. I haven't run it.
- **Sample file:** `sample.xml` doesn't exist, although the README's run command uses it.
- **Other docs:** there is no contributing guide, notes file, list of known traps or review step.
- **Build and lint:** there are no commands for either.
- **Remote:** none is configured, so there is nothing to fetch.

**Next task**
I can't name one from a backlog, because there isn't one. The README's "Ideas" section (print dates and links, read Atom feeds) is a wish list, not a backlog, so I won't pick from it. **What do you want to work on?**

If you want suggestions, I'd start with adding the missing `sample.xml` and a first test. That's only a suggestion from the gaps above.

**Marker** (I couldn't write it outside the project, because I have no notes location in this session):
- Date: 2026-12-23
- Commit: `8a0b46794cd8df05ff845489b8650140e3e3e1af`
- Remote hash: none
- Files read: `AGENTS.md`, `README.md`, `.git/config` and `.git/refs/heads/main`. All are tracked, and I didn't check for uncommitted edits.
- I haven't read `src/feed.py` yet.
