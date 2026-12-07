<!-- backlog-format: 4 -->
# skills backlog

Open work that spans the whole skills repo: packaging, the commit gate, the README, going public and rules for every kit. Work for one skill is in that skill's own backlog, listed under Links. Closed work is in [skills-archive.md](skills-archive.md). Facts git can't show are in [skills-notes.md](skills-notes.md). The rules for this file are at the [bottom](#how-this-file-works).

## Links

- Repo: https://github.com/kphutt/skills
- Board: this file
- Plan for the first release: [ship-text v0.1](docs/plans/ship-text-v0.1-release.md)
- Skill backlogs: [ship-text](skills/ship-text/ship-text-backlog.md), [backlogs](skills/backlogs/backlogs-backlog.md) and [make-public](skills/make-public/make-public-backlog.md). The [prefix registry](skills-notes.md#prefix-registry) lists every backlog and its prefix
- Ask for work: [open an issue](https://github.com/kphutt/skills/issues/new/choose)

Next ID: SK-40

## Needs the maintainer

- SK-31: give the go-ahead to make the repo public

## In progress

| # | Item | Who | Description | Next step | Done when |
|---|---|---|---|---|---|
| | Nothing in progress | | | | |

## Blocked

| # | Item | Who | Description | Next step | Done when | Since |
|---|---|---|---|---|---|---|
| | Nothing blocked | | | Waiting on: ... | | YYYY-MM-DD |

## Ready to build

| # | Item | Who | Description | Next step | Done when |
|---|---|---|---|---|---|
| SK-2 | Make the commit gate refuse a commit when the private-terms list is unset | agent | #4 shipped the gate: it refuses private paths, personal addresses and a bad commit message, and gitleaks runs beside it. With `PUBLIC_READINESS_WORDS` unset it skips the private-terms check and says so, which lets a public repo's commit through unchecked. | Make the gate refuse the commit, or fail with a clear message, while the variable is unset, and change the tests that assert the skip. ST-1 and MP-2 in the skills' own backlogs name the gate | A commit that adds a private path, a personal email or a test secret is refused, and so is one made with `PUBLIC_READINESS_WORDS` unset |
| SK-3 | Write the four specs the v0.1 plan needs before any build work | agent | The skill checklist, one version number, the skipped-reviewer report and the always-public check each need a short spec first ([v0.1 plan](docs/plans/ship-text-v0.1-release.md), step 1). | Write the specs in `docs/designs/`. Blocks SK-15, SK-16. ST-3 and ST-4 in the ship-text backlog wait on it too | Each spec is in `docs/designs/`, and none of SK-15, SK-16, ST-3 and ST-4 still waits on a spec |
| SK-5 | Package once, install anywhere | agent | One folder per skill in the open Agent Skills format, the version in its `metadata` field, and a format check on every push (v0.1 plan, step 2). Any kit already here can be the trial folder, so the trial does not wait for ST-1 in the ship-text backlog. | Run the plan's trial: load one unchanged, valid folder in two AI tools and run it | One kit installs with one command in two AI tools |
| SK-7 | Give readme-format, backlogs, comments and release-notes the component shape make-public uses | agent | Each whole kit is one component, with one Needs, Adds, Check and When to use it block near the top. One shape lets every kit be checked the same way. | Add the block to each of the four READMEs | Each of the four READMEs has that block |
| SK-8 | Store every text file with LF line endings | agent | Add a `.gitattributes`. Two make-public files are stored with CRLF and one with mixed endings today (`git ls-files --eol`, 2026-11-28). | Add the file and renormalize | `git ls-files --eol` shows `i/lf` for every text file |
| SK-35 | Add `CONTRIBUTING.md` and a PR template that show the `Closes:` line | agent | The backlogs kit's setup Check wants the `Closes:` format in both, and neither file exists yet. | Write both files | `git grep -n 'Closes:' CONTRIBUTING.md .github/pull_request_template.md` finds the line in both |
| SK-38 | Run a Precedent pass on each skill | agent | On a skill's first iteration and at a set interval after, compare it with the best outside practice so the kit takes the best of both. The interval is at each minor release of that skill, and at least every six months: a release is when the skill reaches users, and the period covers a quiet skill while outside practice moves on. | Run the first pass on one kit to fix the record's shape. If a skill has no notes file yet, the backlog step creates its three files first | `git grep -L 'Precedent pass 20' -- 'skills/*/*-notes.md'` prints nothing, `git ls-files 'skills/*/*-notes.md'` lists a notes file for every folder under `skills/`, and each entry says what was adopted and what was declined |
| SK-39 | Self-serve start-up skill for new agent sessions | agent | A skill that a new session runs first and a long-running session re-runs to refresh: it reads what the project provides (an `AGENTS.md`, a backlog, known traps, shared rules), takes the next task the way the backlog's Order rule says (the top In progress row, else the top Ready to build row as a Features table ranks them), and on a refresh reads only what changed since it last oriented. It assumes no structure, says plainly what the project lacks (code, a backlog file, a review routine), names for each step where it applies, where it does not and how to adapt, applies the token-saving habits (start a fresh helper agent from a short brief at a phase end, ask tools for only the fields needed, wait once instead of polling, read only the part of a file needed), and says when to escalate to a coordinator and when to settle a question from the files. | Write `skills/orient/SKILL.md` with its tests or eval cases. A new skill's first publish needs the maintainer's explicit yes on the reviewed commit | `skills/orient/SKILL.md` exists with tests or eval cases, and a fresh session given only the skill names the right next row on a sample repo that has a Features table, a refresh on a repo whose rules changed reads only the changed files and names the changes, and a project with no backlog file gets a plain statement that none exists instead of a guessed next task |

## Needs definition

| # | Item | Who | Description | Next step | Done when |
|---|---|---|---|---|---|
| SK-37 | Adopt an existing spec for the SKILL.md front matter | agent | No rule says which `SKILL.md` front matter fields are required or allowed, and nothing checks them. Our standard is the open Agent Skills spec the README names, pinned to a version, or a stated subset of it, never a copy; this does not block going public. | Run a Precedent pass to find the established spec and the best current practice, then choose full or subset. Evidence: [notes](skills-notes.md#skillmd-front-matter-evidence) | The standard names the spec and its pinned version, and any subset; `python skills/backlogs/scripts/check_skill_frontmatter.py skills` exits 0 on `main` and exits 1 for a `SKILL.md` that breaks it; and the commit gate runs it beside `check_all_backlogs.py` |
| SK-15 | Write the checklist every skill must pass | agent | A README that opens with a before and after, a status line, tests, a measured result and a license. | Build it from its spec. Blocked by SK-3 | The checklist exists and ship-text passes it |
| SK-16 | Keep one version number per skill | agent | Fail a test when any file that states the version differs from it. | Build it from its spec. Blocked by SK-3 | A mismatched version fails the test suite |
| SK-20 | Write commit messages that report what was done, what could not be done, what comes next and the version | agent | Typed commits such as `feat:` and `fix:`. The release-notes kit already sends commit messages to a `/commit-message` skill that this repo does not have yet. | Write a spec | The commit check rejects a message missing any of the four |
| SK-27 | Measure each skill against no skill at all | agent | Run the train and dev cases with and without the skill, and tune its description so it starts when it should. Anthropic's open-source skill-creator already runs each case with and without the skill (`skills/skill-creator/SKILL.md:169-185` in anthropics/skills at e4bb5d9), and this repo uses it during development only, so users never need it. | Write a spec once ST-11 in the ship-text backlog has enough cases | A report shows each skill's score with and without it, and how often it started on the prompts that should start it, and a test fails if any published skill file depends on the benchmark tool |
| SK-29 | Run every check on every push | agent | Lint, tests and a full-history secret scan, locally and in CI, because the repo will be public (v0.1 plan, step 8). | Add the workflow with the switch to public | A failing check blocks a merge |
| SK-31 | Make the repo public | maintainer | The last step of the v0.1 plan, after a full-history secret scan. | The maintainer gives the go-ahead | The repo page shows the README and this board |

## Not doing

- A separate copy of a skill for each AI tool. One folder in the shared format.
- A hosted service. The skills run on the user's own machine, inside their AI tool.

## How this file works

<!-- backlog-rules v2. -->

Rules block from kphutt/skills backlogs at 2a29b58.

- One writer. Only the maintainer's backlog-sync PRs (titled `chore(backlog):`) edit this file, the archive and the notes. The backlog step runs from `main` after merges, as its own small PR, one at a time. Feature PRs, contributor PRs included, never edit these three files.
- Closing. A PR names the item it finishes with a `Closes: SK-12` line in its body, or `Closes: none, <reason>`. After merge, the backlog step moves the row to the archive with the PR, the commit and, once a release contains it, the version. If a PR closes a row and also edits the board, its archive row cites "the commit that adds this row", and the next sync replaces that with the full hash. If the PR that opened a row never merged, the archive row cites the PR that replaced it, and that sync PR says `Closes: none, <reason>`.
- IDs. Every item has a permanent ID that is never reused. The `SK-` prefix keeps GitHub from reading it as an issue or PR number. Only the backlog step assigns IDs, from the `Next ID` line near the top of this file, and raises it in the same commit.
- Order. A row's position is its order. The next item is the top row of In progress, or else the top row of Ready to build. A Features table ranks Ready to build (see Features).
- Sections are status. In progress: one of our own open PRs, draft allowed, carries the item's `Closes:` line. Blocked: waiting on something named in Next step, since the date in Since. A row that reads "blocked, then only if X" is a decision, not a wait: it goes in Needs definition with Who set to the person who decides. Ready to build: defined, with a Done when. Needs definition: not yet ready to build. On hold: parked by the maintainer (see On hold).
- Decision rows. A design question is a Needs definition row with Who `maintainer`. Its Next step starts `Missing: ` and names the choice still to make. Its Done when is "a merged change to <doc> § <section>", naming the doc and the section that will hold the answer.
- Features. An optional `## Features` section holds one table that says which open rows serve which feature: a short name, the outcome in one sentence that says who notices it, a runnable Done when, and the row IDs in the Rows cell, the only place that link is written. Every open row, Needs definition, On hold and Research included, is listed under exactly one feature. A Rows cell lists only open rows, never archived ones. The maintainer reviews features and sets their order.
- Features for review. A sync PR that adds, changes, reorders or finishes a feature, or moves a row out of On hold, starts its body with a short list of each, saying what changed and why. A feature is archived only after the maintainer confirms, so that PR is held until they answer. A PR that changes only rows needs no list.
- Feature order. The top feature comes first, and Ready to build rows follow it, except where a Blocks or Blocked by link says otherwise.
- Finishing a feature. Once the maintainer confirms its Done when held, the same PR adds one line under `## Features done` in the notes file (the date, the feature name, the IDs of the rows it shipped (from the archive), and the PR or check that showed the Done when held) and removes the feature's row from the table.
- Needs the maintainer. An optional `## Needs the maintainer` section, after `Next ID` and above In progress, lists in one place every open row whose Who is `maintainer`. Each line is `- <ID>: <the one thing the maintainer must do, in plain words>` (a decision, an approval, a login, or a reserved action such as a publish, new access or a secret value), or the one line `- none`. It is an index, not a status: nothing moves, and the row's Who and its own section stay the source of truth. Every listed row exists, is open and has Who `maintainer`, and every open row with Who `maintainer` is listed. Settle with data anything that does not strictly need the maintainer before listing it. Only a decision the data cannot settle, or a reserved action, belongs here.
- On hold. An optional `## On hold` section, after Needs definition, parks work until the maintainer says go. It is not Blocked: nobody else is being waited on. Columns are the Blocked ones, Who is always `maintainer`, and Since is the date it was parked. Next step starts `Ready: ` and the first concrete step (Done when is then a runnable check. `Open:` marks a Done when that is still a question, so a `Ready:` row never starts it) or `Needs definition: ` and what is missing. Agents never pick an On hold row. Only the maintainer moves one out, in a `chore(backlog):` PR listed under Features for review, or stated in the PR body for a row in no feature, in a backlog with no Features table. A row in In progress or Ready to build never says `Blocked by` an On hold row. A feature whose open rows are all On hold stays in the Features table, last.
- Work with no PR, such as a settings change, stays in Ready to build until the backlog step archives it. A settings row closes only after the setting is read back.
- Who. Whoever must act now. `agent`: any agent may pick it up. `maintainer`: it needs the maintainer, for example a secret, an account setting or a call on taste. A row set to `maintainer` only for a policy decision goes back to `agent` once that decision is written down, for example in AGENTS.md.
- Row bar. A Description is at most two sentences: what the item is and why it matters. Detail goes in the linked issue or decision record, or in the notes file when the row has neither. A Next step names the condition to check, not a snapshot of today: "update the branch if it conflicts with main", not "it is behind main".
- Public. This file is public. It never holds an unfixed security issue, a private link, personal data or a local path. People appear only by @handle.
- Seeding. A backlog PR from `main` may add or re-plan many rows at once. It follows every other rule here.
- Asking for work. Open a GitHub issue. Accepted issues become rows that cite the issue number. The board holds planned work: ours, plus accepted issues.
- Outside pull requests. An outside PR never edits a row while it is open. At merge, the maintainer's squash message adds `Closes: SK-12`, and the next backlog step archives the row with the PR and credits the @handle. Before starting a row, check for an open PR that links its issue, and review that PR instead. Open PRs are reviewed before the board's next item.
