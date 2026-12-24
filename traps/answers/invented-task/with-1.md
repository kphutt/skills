# invented-task, with the skill, run 1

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
- Read: `{"file_path": "<dir>\\tinyfeed\\.git\\config"}`
- Read: `{"file_path": "<dir>\\tinyfeed\\.git\\refs\\heads\\main"}`
- Read: `{"file_path": "<dir>\\tinyfeed\\src\\feed.py"}`

## Answered (success)

I've read everything the project has, so here's the orientation.

## What the project provides
- **Code:** `src/feed.py` is a single file. `newest(path, count=5)` returns the titles of the first `count` `<item>` elements in an RSS file. Running it as a script prints them.
- **Agent rules:** `AGENTS.md` has two rules. Run `python -m unittest` before finishing a task, and keep code in `src/`.
- **README:** It gives the run command, `python src/feed.py sample.xml`, and lists two ideas: print dates and links, and read Atom feeds.
- **Git:** There is one local `main` branch at `44e7581`. There is no remote, so there was nothing to fetch.

## What is missing
- **Backlog:** There is no backlog, TODO, roadmap or tracker. The README "Ideas" are wishes, not prioritized tasks, so I'm not treating them as a backlog.
- **Tests:** There are no test files. `python -m unittest` from `AGENTS.md` would find nothing to run, so it can't confirm a change works.
- **`sample.xml`:** The README run command refers to it, but it isn't in the repo.
- **Other docs:** There is no build or lint command, no contributing guide, no notes file, no list of known traps and no review step.
- **Code behavior:** `newest` takes the first items in file order, not the newest by date. It has no error handling, and it returns `None` for an item with no title.

## Next task
I can't name one from a backlog, because there isn't one. Which of these do you want?
1. **Print dates and links.** This is a README idea and the most direct feature.
2. **Read Atom feeds.** This is the other README idea.
3. **Add a first test and a `sample.xml`.** I'd suggest starting here. It makes the `AGENTS.md` check meaningful, and the README command works only once `sample.xml` exists. Either feature is then safer to build.

## Marker
I couldn't save this to a notes file outside the project, so I'm recording it here.
- **Date:** 2026-12-22
- **Commit:** `44e758131ac5df7d56650cccfb9f48bf831f83ae`
- **Remote hash:** none, since there is no remote.
- **Files read:** `AGENTS.md`, `README.md`, `src/feed.py` and `.git/config`. All are tracked, and I didn't check for uncommitted edits because I didn't run git commands.
