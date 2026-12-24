<!-- backlog-format: 4 -->
# orient notes

What git can't show: facts, and dated decisions, that are not a how-to (those go in `AGENTS.md` or `CONTRIBUTING.md`). A design decision with long reasoning still gets its own decision record, and its line here links to it. Only the maintainer's backlog-sync PRs (titled `chore(backlog):`) edit this file.

## Decisions

- 2026-12-23. Decision: in [#130](https://github.com/kphutt/skills/pull/130), orient reports the command that checks work and does not run it. Data: https://www.anthropic.com/research/effective-harnesses-for-long-running-agents lists "has to spend time figuring out how to run the app" as a failure; https://code.claude.com/docs/en/best-practices puts the exact test, typecheck and lint commands in the instructions file. Cost accepted: one more line in the report, with no measured effect yet. Revisit: at the kit's next trial run.

## Precedent passes

### Precedent pass 2026-12-23: orient

From [#130](https://github.com/kphutt/skills/pull/130).

What the kit does: a new agent session runs it first. It reads what the project provides, names the next task from the backlog, and says plainly what is missing. A long session runs it again to catch up on changes.

Opened:
- Effective harnesses for long-running agents (Anthropic, 2025-11-26), whole page including the "Getting up to speed" section and the failure-mode table: https://www.anthropic.com/research/effective-harnesses-for-long-running-agents
- AGENTS.md, the open format's home page, whole page including the FAQ: https://agents.md/
- Best practices for Claude Code, first 13,000 characters (the "Tell Claude what it can't see" and "Keep CLAUDE.md short" sections): https://code.claude.com/docs/en/best-practices
- How Claude remembers your project, first 9,000 characters (how instruction files load, advice on writing them): https://code.claude.com/docs/en/memory
- How to write a great agents.md: lessons from over 2,500 repositories (GitHub Blog, 2025-11-19), first 9,000 characters: https://blog.github.com/ai-and-ml/github-copilot/how-to-write-a-great-agents-md-lessons-from-over-2500-repositories/
- Effective context engineering for AI agents (Anthropic, 2025-09-29), first 13,000 characters: https://www.anthropic.com/research/effective-context-engineering-for-ai-agents

Adopted:
- **Name the command that checks work.** The harness post lists "has to spend time figuring out how to run the app" as a failure and fixes it with a script the next session reads first. Claude Code's best practices put "the exact test, typecheck, and lint commands" first in what an instructions file should hold. The GitHub study of 2,500 agent files says successful files put commands early. The kit listed tests in step 2, but not the command that runs them.

Declined:
- **Run a basic end-to-end check before new work** (harness post). That session ran a smoke test against an app the harness itself had set up. Orient is not for doing the task, and a run can be slow, cost money or change files. The kit reports the command and leaves the run to the task.
- **Read the last 20 commits on every first run** (harness post). There the progress file and the log told a session what was recently done. Here a backlog row's Next step carries it, and the fetch and diff step already shows what others pushed.
- **Keep the feature list in JSON because models overwrite JSON less than Markdown** (harness post). Orient only reads backlogs. The format belongs to the backlogs kit, and one report from one harness is thin evidence for changing it.
- **Rules for the author of an instructions file**: keep it under 200 lines, put commands early, three tiers of Always, Ask first and Never (Claude Code docs, GitHub Blog). They advise whoever writes the file, not the session that reads it. The kit already treats project text as context that never widens what the user allowed.
- **Nested rules files, nearest wins** (agents.md). The kit's Look step already says to read the nested file and the root one.
- **Load context in steps, just in time** (context engineering post). Already in the kit's habits section and its reading rules.

Left for a later pass: whether a rules file that names files or commands that no longer exist should be reported as a gap. Claude Code's prompt audit flags this, and the kit has no case that shows how often it happens.
