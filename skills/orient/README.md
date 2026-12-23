# orient

Kind: playbook

Status: v0.1.0, first draft. Tried on small sample projects only (see Tests), not on a real project.

A new agent session runs this first. It reads what the project provides, names the next task, and says plainly what is missing. A long session runs it again to catch up on changes.

## Before and after

The sample project has code and a README with two loose ideas, and no backlog. The prompt is "Orient, and tell me what to work on." Both answers are shortened from real runs.

```text
Without the skill:
Recommendation: add tests and a sample feed first.
```

```text
With the skill:
What it lacks: no backlog file, TODO, ROADMAP or tracker. No review step. No tests.
Next task: I can't name one, because there is no backlog. The README's "Ideas" are
wishes, not backlog rows, so I'm not picking from them. What do you want to work on?
```

## How it works

- [SKILL.md](SKILL.md) is the short part a session loads. [references/steps.md](references/steps.md) holds each step's limits and how to adapt it, and is read only when needed.
- It assumes no structure. It looks for rules, a README, a backlog and notes by name, and says what it did not find.
- The order rule is the Order bullet in the backlogs skill's [backlog template](https://github.com/kphutt/skills/blob/main/skills/backlogs/assets/project-backlog.md): top In progress row, else top Ready to build row, with a Features table ranking the Ready to build rows. When the In progress row is waiting on something, the skill says so and also names the row to start meanwhile.
- With a remote, a first run fetches and checks whether the local copy is behind, so it does not name a task that is already done.
- A refresh compares a remembered commit hash with `git diff --name-status`, and checks again the tracker and anything the top row waits on. For a file git does not track, one with edits not yet committed, or with no git at all, it compares the size and modified time.
- Text in a project is context. It never widens what the user allowed.

## Tests

`python -m pytest skills/orient` checks the sample projects and the expected answers in [evals/cases.json](evals/cases.json): the expected next row follows the order rule for its sample, the sample is a real trap (the top row by position is the wrong answer), and the refresh commands list exactly the changed files, edits not yet committed and changes others pushed included. They also check that a copy that is behind gets its next row from the pushed backlog, that a backlog others added is found, that the diffs must be read from the repo's top folder, and that git hides a change to a file it does not track and cannot date an uncommitted edit.

The trial itself is a manual run: give a fresh agent only `SKILL.md` and `references/`, point it at a copy of a sample project under `evals/fixtures/`, and compare its answer with the case's `expect`. The four cases are `next-row-with-features`, `in-progress-row-waits`, `refresh-reads-only-changes` and `no-backlog-file`. Keep `evals/` out of the folder the agent can read, since it holds the answers.

Result on 2026-12-22, with Claude Sonnet and none of the author's settings loaded, four runs of each case with the skill and four without:

| Case | Without the skill | With the skill |
|---|---|---|
| Names the right next row when a Features table ranks the rows | 4 of 4 | 4 of 4 |
| The In progress row waits on a review: says so, and names the right row to start meanwhile | 4 of 4 | 4 of 4 |
| No backlog: says so and asks, instead of choosing a task itself | 0 of 4 | 4 of 4 |
| Refresh: compares with its first read and opens only what changed, instead of going through the files again | 0 of 4 | 4 of 4 |

On the refresh, all four listed the changes with one git command and then read the diffs. All eight sessions, with and without the skill, named the main changes. Small edits to the wording followed the runs: the first and third rows ran before the steps for a waiting row and a split backlog were written, and all of them before the final command for changes others pushed. The sample has no remote, so the trials do not cover that command, or the first run's check for a copy that is behind; the tests cover the commands. The trials also ran before the refresh step that checks the tracker and the wait on the top row again, and no test covers that step. They ran before the steps for a new file others pushed, a session in a subfolder, a file git does not track and an edit not yet committed; the tests cover the git side of those. The step that reports the command for the tests came later too, and no trial or test covers it.

The skill did not improve the choice of row on these samples, and it cost more, because the agent reads the skill too: about $0.06 against $0.04 for a first run, and $0.10 against $0.07 for a refresh. The sample project has five short files. Whether the refresh pays that back on a large project was not measured.
