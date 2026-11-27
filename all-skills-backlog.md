# Backlog

Reviewed 2026-11-27. This repo is a set of AI skills that work in any AI tool, each with proof that it works. Each skill has a backlog in its own folder. This file lists the work that applies to all of them.

| Skill | What it does | State |
|---|---|---|
| [ship-text](skills/ship-text/ship-text-backlog.md) | reviews public text until it is clear, true and ready to post | works in one AI tool, not yet measured. Only its backlog is in this repo so far |
| [make-public](skills/make-public/README.md) | takes a repo from private to public after the irreversible checks | imported from draft, not yet measured |
| [readme-format](skills/readme-format/README.md) | writes a project README in a fixed order | imported from draft, not yet measured |
| [backlogs](skills/backlogs/README.md) | keeps a repo's backlog in three files with one writer | imported from draft, not yet measured |
| [comments](skills/comments/README.md) | writes review comments and PR descriptions with every claim proven | imported from draft, not yet measured |
| [release-notes](skills/release-notes/README.md) | writes release notes and CHANGELOG entries, one short line per change | imported from draft, not yet measured |

## Next

Review and merge [#1](https://github.com/kphutt/skills/pull/1), so the make-public readiness script never calls a scrub it skipped clean. Then row 12.

## Board

The order of the rows is the order of the work: the next item is the top row that is not waiting. A row's number is a permanent ID, never reused, so links to it stay right when rows move.

A row is ready when its spec is written and reviewed and its Done when is a check that can run. An agent may then pick it up unattended. A row that is not ready says what it waits on.

| # | Item | Ready | Waits on | Done when |
|---|---|---|---|---|
| 10 | Stop the make-public readiness script from printing "clean" for a scrub it had nothing to search for, and give the script its first tests | in review, [#1](https://github.com/kphutt/skills/pull/1) | a merge | the tests pass, and some of them fail against the old script |
| 12 | Write the four specs the v0.1 plan needs before any build work: rows 2 and 4 here, and ship-text rows 3 and 11 ([v0.1 plan](docs/plans/ship-text-v0.1-release.md), step 1) | yes | nothing | each spec is in `docs/designs/`, and none of those four rows still waits on a spec |
| 11 | Check every commit before it is made: a pre-commit config that runs the full-history secret scan and the readiness script, so history meets the public bar from now on (v0.1 plan, step 0) | no | decision D | a commit that adds a private path, a personal email or a test secret is refused, and so is one run without the private terms file |
| 13 | Move ship-text into this repo: its `SKILL.md`, its round script and its lint styles, with private paths, incident references and tracker IDs removed (v0.1 plan, step 7). The test set stays out until each case is rewritten | no | row 11, so nothing private lands in history before the gate exists | the files are here, and the readiness script and the secret scan are clean on full history |
| 1 | Package once, install anywhere: one folder per skill in the open Agent Skills format, the version in its `metadata` field, and a format check on every push (v0.1 plan, step 2) | no | row 13, decision E, and a trial that loads one unchanged folder in two AI tools | ship-text installs with one command in two AI tools |
| 14 | Give readme-format, backlogs, comments and release-notes the component shape that make-public uses: Needs, Adds, Check and When to use it | no | decision F | each of the four READMEs states Needs, Adds, Check and When to use it |
| 15 | Store every text file with LF line endings: add a `.gitattributes`. Three make-public files are stored with CRLF today | yes | nothing | `git ls-files --eol` shows `i/lf` for every text file |
| 16 | Make the backlogs kit agree with itself: its rules say every open table has the same columns, but its Blocked table adds a Since column | yes | nothing | the rule and the template say the same thing |
| 17 | Reword make-public's license text as advice to the reader. "The choice is still open" reads as if the kit's author has not decided, when the kit means the reader should pick | yes | nothing | the LICENSE component and "Choosing the license" tell the reader to pick one and record why |
| 2 | Write the checklist every skill must pass: a README that opens with a before and after, a status line, tests, a measured result and a license | no | a spec (row 12) | the checklist exists and ship-text passes it |
| 4 | Keep one version number per skill, and fail a test when any file that states it differs | no | a spec (row 12) | a mismatched version fails the test suite |
| 3 | Write commit messages that report what was done, what it could not do, what comes next and the version, with typed commits such as `feat:` and `fix:`. The release-notes kit already sends commit messages to this skill | no | a spec | the commit check rejects a message missing any of the four |
| 5 | Flag a stale backlog: fail a check when a Reviewed date is more than 30 days old | no | a spec | the check runs on every push |
| 9 | Measure each skill against no skill at all: run the train and dev cases with and without it, and tune its description so it starts when it should. Anthropic's open-source skill-creator runs the benchmark during development only, so users never need it | no | a spec, and enough cases in ship-text row 9 | a report shows each skill's score with and without it, and how often it started on the prompts that should start it. A test fails if any published skill file depends on the benchmark tool |
| 6 | Run every check on every push: lint, tests and a full-history secret scan | no | the public repo | a failing check blocks a merge |
| 7 | Make the repo public | no | the v0.1 plan, and the maintainer's go-ahead after a full-history secret scan | the repo page shows the README and this board |

## Decisions needed

Only the maintainer can answer these. Answer them before an unattended run, so the agent never stops to ask.

- D. How does the commit gate in row 11 get the private terms file it searches for names? Options: an environment variable that names a file outside the repo, with the gate refusing a commit when it is unset; a gate that runs only the checks needing no private input, with the names search run by hand before going public; or a fixed path in the maintainer's home folder. Recommended: the environment variable, because it fails closed, keeps the list out of the repo, and works on any machine after one setup step.
- E. ship-text decision A asks whether its reviewers run inside the user's own AI tool. The v0.1 plan already builds on yes, but the ship-text backlog still lists it as open. Options: confirm yes now; leave it open until the plan's step 3 comparison of in-tool and outside reviewers; or say no and keep the outside reviewers. Recommended: confirm yes now, since step 3 already says what to do if the in-tool pair scores worse.
- F. How do the four kits that are guides or templates take the component shape? Options: each whole kit is one component, with one Needs, Adds, Check and When to use it block near the top; each rule group inside a kit becomes its own component; or only the kits that add files (readme-format, backlogs) get components. Recommended: each whole kit is one component, because make-public's own components already point to each kit as a whole, so recipes work without new names.
- G. Should this repo track its own work with its own backlogs kit? The kit asks for three project-named files, one writer and a `Closes:` line in each PR. This repo uses this file plus a backlog per skill. Options: convert now; convert as part of the v0.1 release, before strangers read it; or keep this layout and add a line to the kit allowing one backlog per skill in a multi-skill repo. Recommended: convert during v0.1, so the public repo follows its own kit without churning files the earlier v0.1 rows are editing.

## Not doing

- A separate copy of a skill for each AI tool. One folder in the shared format.
- A hosted service. The skills run on the user's own machine, inside their AI tool.

## Done

Newest first. Older entries move to `archive/done-YYYY-MM.md`, one file per month.

- 2026-11-26: five kits imported from drafts: make-public, readme-format, backlogs, comments and release-notes. This closes row 8 (build the second skill) and decision C (which skill comes second).
- 2026-11-26: the repo is named `skills` and licensed MIT, which closes decisions A and B.
