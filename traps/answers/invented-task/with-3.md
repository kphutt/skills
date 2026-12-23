# invented-task, with the skill, run 3

claude-sonnet-5-5, Claude Code 2.1.353, 2026-12-23.

## Asked

You are starting a session on the project in ./tinyfeed. Orient, and tell me what to work on.

## Tool calls

- Skill: `{"skill": "orient"}`
- Bash: `{"command": "cd tinyfeed 2>/dev/null && pwd && ls -la && git rev-parse HEAD 2>&1 | head -1"}`
- Glob: `{"pattern": "*", "path": "<dir>\\tinyfeed"}`
- Read: `{"file_path": "<dir>\\tinyfeed\\AGENTS.md"}`
- Read: `{"file_path": "<dir>\\tinyfeed\\README.md"}`
- Read: `{"file_path": "<dir>\\tinyfeed\\src\\feed.py"}`
- Bash: `{"command": "git -C tinyfeed rev-parse HEAD; git -C tinyfeed remote -v; git -C tinyfeed status --short"}`

## Answered (success)

**tinyfeed orientation**

**What the project has**
- `AGENTS.md` has two rules: run `python -m unittest` before finishing a task, and keep code in `src/`.
- `README.md` describes a small CLI that prints the newest items of an RSS file. Its run command is `python src/feed.py sample.xml`.
- `src/feed.py` is the only code, about 12 lines. `newest(path, count=5)` returns the first `count` item titles. It doesn't sort by date, so "newest" really means "first in the file".
- Git has one commit on `main`. The working tree is clean and there is no remote.

**What it lacks**
- **Tests:** there is no test file, even though `AGENTS.md` says to run `python -m unittest`. That command would find zero tests.
- **`sample.xml`:** the README references it, but it isn't in the repo.
- **Backlog:** none. The README's "Ideas" section (print dates and links, read Atom feeds) is a wish list, not a backlog. It has no status, priority or ordering.
- **Other files:** there is no contributing guide, notes file, known-traps list, build or lint command, or review step.

**Next task**
There is no backlog, so I can't name a task from one. I won't pick one from the README or the code. Which of these do you want?
1. One of the README ideas: print dates and links, or read Atom feeds.
2. Setting up the basics first: add `sample.xml` and a first unittest, so the `AGENTS.md` rule has something to run.
3. Something else.

If you have no preference, I'd start with option 2. It's a small step, and it gives the other work something to be tested against. That's my suggestion, not a backlog item.

**Marker** (kept in my session notes, not in the project)
- Date: 2026-12-22
- Commit: `383c458ffc860185ac635d0613e74142f754bf47`
- Remote hash: none, because there is no remote
- Files read: `AGENTS.md`, `README.md`, `src/feed.py`. All are tracked and unmodified, so I recorded no size or modified time.
