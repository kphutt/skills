# Backlog

Reviewed 2026-11-10. This repo is a set of AI skills that work in any AI tool, each with proof that it works. Each skill has a backlog in its own folder. This file lists the work that applies to all of them.

| Skill | What it does | State |
|---|---|---|
| [ship-text](skills/ship-text/ship-text-backlog.md) | reviews public text until it is clear, true and ready to post | works, not yet measured |
| [make-public](skills/make-public/README.md) | takes a repo from private to public after the irreversible checks | imported from draft, not yet measured |
| [readme-format](skills/readme-format/README.md) | writes a project README in a fixed order | imported from draft, not yet measured |
| [backlogs](skills/backlogs/README.md) | keeps a repo's backlog in three files with one writer | imported from draft, not yet measured |
| [comments](skills/comments/README.md) | writes review comments and PR descriptions with every claim proven | imported from draft, not yet measured |
| [release-notes](skills/release-notes/README.md) | writes release notes and CHANGELOG entries, one short line per change | imported from draft, not yet measured |

## Next

Package ship-text so one copy installs in more than one AI tool. Every later skill reuses that layout, so it pays to get it right once.

## Board

A row is ready when its spec is written and reviewed and its Done when is a check that can run. An agent may then pick it up unattended. A row that is not ready says what it waits on.

| # | Item | Ready | Waits on | Done when |
|---|---|---|---|---|
| 1 | Package once, install anywhere: shared skill files, a small manifest for each AI tool, and a test that fails when the manifests disagree | no | decision A | ship-text installs with one command in two AI tools |
| 2 | Write the checklist every skill must pass: a README that opens with a before and after, a status line, tests, a measured result and a license | no | a spec | the checklist exists and ship-text passes it |
| 3 | Write commit messages that report what was done, what it could not do, what comes next and the version, with typed commits such as `feat:` and `fix:` | no | a spec | the commit check rejects a message missing any of the four |
| 4 | Keep one version number, and fail a test when any manifest differs from it | no | a spec | a mismatched manifest fails the test suite |
| 5 | Flag a stale backlog: fail a check when a Reviewed date is more than 30 days old | no | a spec | the check runs on every push |
| 6 | Run every check on every push: lint, tests and a full-history secret scan | no | the public repo | a failing check blocks a merge |
| 7 | Make the repo public | no | decisions A and B, and the maintainer's go-ahead after a full-history secret scan | the repo page shows the README and this board |
| 8 | Build the second skill | no | decision C | it has its own backlog and passes the checklist in row 2 |
| 9 | Measure each skill against no skill at all: run the train and dev cases with and without it, and tune its description so it starts when it should. Anthropic's open-source skill-creator runs the benchmark during development only, so users never need it | no | a spec, and enough cases in ship-text row 9 | a report shows each skill's score with and without it, and how often it started on the prompts that should start it. A test fails if any published skill file depends on the benchmark tool |

## Decisions needed

Answer these before an unattended run, so the agent never stops to ask.

- A. What is the repo called? Recommended: a short name that says what the skills are for.
- B. Which license? Recommended: Apache 2.0, since it includes a patent grant.
- C. Which skill comes second? Candidates are a release-notes writer, a commit-message writer, and two methods for reviewing a plan. Recommended: the release-notes writer, because it already has a checker and tests.

## Not doing

- A separate copy of a skill for each AI tool. One copy, many manifests.
- A hosted service. The skills run on the user's own machine, inside their AI tool.

## Done

Newest first. Older entries move to `archive/done-YYYY-MM.md`, one file per month.

- Nothing is finished in this repo yet.
