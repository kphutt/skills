<!-- backlog-format: 4 -->
# release-notes backlog

Open work for the release-notes skill. Closed work is in [release-notes-archive.md](release-notes-archive.md). Facts git can't show are in [release-notes-notes.md](release-notes-notes.md). The rules for this file are at the [bottom](#how-this-file-works).

## Links

- Repo: https://github.com/kphutt/skills
- Board: this file
- Work across the whole repo: the [root backlog](../../skills-backlog.md)
- Ask for work: [open an issue](https://github.com/kphutt/skills/issues/new/choose)

Next ID: RN-9

## Features

| Feature | Outcome | Done when | Rows |
|---|---|---|---|
| Release-notes standard that stands on its own | A maintainer who adopts the standard gets one entry per user-facing feature and checks that catch shape problems before a release goes out | The checks run from `skills/release-notes/`, a fixture for each shape problem fails its check (or, for the advisory "unchanged" warning, prints it and exits 0), and the two previous published releases' notes pass with no warning | RN-1, RN-2, RN-3, RN-4, RN-5, RN-6, RN-7, RN-8 |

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
| RN-1 | Move the release-notes plan and check scripts, with their fixtures, into this kit | agent | They live today in the operator's private toolkit, so the standard cannot be used or tested by anyone else. Evidence: one real draft release of gdmutant, v0.1.10 (not yet published), passed 12 of 13 checks and still had six shape problems the checks missed. | Copy the plan script, the check script and their fixtures into `skills/release-notes/`, point `SKILL.md` at them, and keep each file's behaviour unchanged | The checks run from `skills/release-notes/` with no outside files, and the two previous published releases' notes pass them |
| RN-2 | Add an optional `feature:` key to the release-note capture, and group the plan by it | agent | One user-facing feature gets one entry in the notes, however many PRs built it, and the key is optional, so no adopting repo has to change. Evidence: one real draft release of gdmutant, v0.1.10 (not yet published), passed 12 of 13 checks and still had six shape problems the checks missed. | Add the key to the capture format in `SKILL.md`, and make the plan script group entries by it, with entries that lack it listed as before | A capture with `feature:` on two PRs yields one entry, a repo that never sets the key gets the same plan as before, and the two previous published releases still plan the same |
| RN-3 | Check that an Added entry's guide link, the upgrade section and the link format are right | agent | Three shape checks: an Added entry that introduces a flag or command links its guide, a PR cited in "Before you upgrade" is not repeated below, and links and the footer use the exact house format (`(#N)` links, "Full changelog"). Evidence: one real draft release of gdmutant, v0.1.10 (not yet published), passed 12 of 13 checks and still had six shape problems the checks missed. | Add the three checks to the check script, one fixture per check taken from the v0.1.10 draft's matching problem | Each of the three fixtures fails its own check, and the notes of the two previous published releases still pass all three |
| RN-4 | Check that a release's headings match the previous release's shape | agent | Headings that drift from the last release surprise readers, unless a Decision line says the change is on purpose. Evidence: one real draft release of gdmutant, v0.1.10 (not yet published), passed 12 of 13 checks and still had six shape problems the checks missed. | Add a check that compares the draft's headings with the previous release's, and reads the notes file's Decisions section for a line that changes them | A fixture taken from that shape problem fails the new check, and the notes of the two previous published releases still pass it. A draft whose headings changed passes only with such a Decision line. |
| RN-5 | Warn, but do not fail, on "unchanged" sentences outside the upgrade section | agent | A sentence saying something is unchanged tells the reader nothing outside "Before you upgrade", but it is a style call, so it is advisory only. Evidence: one real draft release of gdmutant, v0.1.10 (not yet published), passed 12 of 13 checks and still had six shape problems the checks missed. | Add an advisory warning to the check script that never changes the exit code | A fixture with an "unchanged" sentence outside the upgrade section prints the warning and still exits 0, and the two previous published releases' notes print no warning |
| RN-6 | Drop the pointer to a commit-message skill this repo does not have | agent | `SKILL.md` sends commit messages and PR bodies to `/commit-message`, which is not in this repo. Found by the 2026-12-22 audit in [#109](https://github.com/kphutt/skills/pull/109). | In the description in `skills/release-notes/SKILL.md`, say what the kit does not cover without naming that skill. Add the name back if SK-20 ships it here | `git grep -n /commit-message origin/main -- skills/release-notes/SKILL.md` prints nothing, or `skills/commit-message/SKILL.md` is on `main` |
| RN-7 | Show an example of what each PR records for the notes | agent | The README lists what a PR should record, but shows no example to copy. Found by the 2026-12-22 audit in [#109](https://github.com/kphutt/skills/pull/109). | Add one filled-in example to `skills/release-notes/README.md`, below that list | The README holds one example that fills in every field the list names |
| RN-8 | Give each limit in release-notes its reason | agent | The kit states limits with no reason, such as about 25 words a sentence and 60 an entry, so a reader can't tell when to change one. Found by the 2026-12-22 audit in [#109](https://github.com/kphutt/skills/pull/109). | List every number and fixed rule in `skills/release-notes/README.md` and `skills/release-notes/SKILL.md`, then give each one its reason or its source and say when to change it | The PR body lists each number and fixed rule in those files with the line that now gives its reason, and none is missing one |

## Needs definition

| # | Item | Who | Description | Next step | Done when |
|---|---|---|---|---|---|

## How this file works

<!-- backlog-rules v2. -->

Rules block from kphutt/skills backlogs at 10e6e59.

- One writer. Only the maintainer's backlog-sync PRs (titled `chore(backlog):`) edit this file, the archive and the notes. The backlog step runs from `main` after merges, as its own small PR, one at a time. Feature PRs, contributor PRs included, never edit these three files.
- Closing. A PR names the item it finishes with a `Closes: RN-12` line in its body, or `Closes: none, <reason>`. After merge, the backlog step moves the row to the archive with the PR, the commit and, once a release contains it, the version. If a PR closes a row and also edits the board, its archive row cites "the commit that adds this row", and the next sync replaces that with the full hash. If the PR that opened a row never merged, the archive row cites the PR that replaced it, and that sync PR says `Closes: none, <reason>`.
- IDs. Every item has a permanent ID that is never reused. The `RN-` prefix keeps GitHub from reading it as an issue or PR number. Only the backlog step assigns IDs, from the `Next ID` line near the top of this file, and raises it in the same commit.
- Order. A row's position is its order. The next item is the top row of In progress, or else the top row of Ready to build. A Features table ranks Ready to build (see Features). The top In progress row names its PR in Description or Next step, and its Next step says when with `Waiting on:`, once, when, if, until or after; the top Ready to build row names a PR, path or link to start from.
- Sections are status. In progress: one of our own open PRs, draft allowed, carries the item's `Closes:` line. Blocked: waiting on something named in Next step, since the date in Since. A row that reads "blocked, then only if X" is a decision, not a wait: it goes in Needs definition with Who set to the person who decides. Ready to build: defined, with a Done when. Needs definition: not yet ready to build. On hold: parked by the maintainer (see On hold).
- Decision rows. A design question is a Needs definition row with Who `maintainer`. Its Next step starts `Missing: ` and names the choice still to make. Its Done when is "a merged change to <doc> § <section>", naming the doc and the section that will hold the answer.
- Features. An optional `## Features` section holds one table that says which open rows serve which feature: a short name, the outcome in one sentence that says who notices it, a runnable Done when, and the row IDs in the Rows cell, the only place that link is written. Every open row, Needs definition, On hold and Research included, is listed under exactly one feature. A Rows cell lists only open rows, never archived ones. The maintainer sets their order; agents manage the features and rows.
- Features for review. A sync PR that adds, changes, reorders or finishes a feature, or moves a row out of On hold, starts its body with a short list of each, saying what changed and why. An agent marks a feature done once its Done when is met and every one of its rows is closed or moved, and links the proof in that list, so the PR does not wait for an answer. The maintainer reopens a feature by saying so. A PR that changes only rows needs no list.
- Feature order. The top feature comes first, and Ready to build rows follow it, except where a Blocks or Blocked by link says otherwise.
- Finishing a feature. Once a PR or a check shows its Done when held, the same PR adds one line under `## Features done` in the notes file (the date, the feature name, the IDs of the rows it shipped (from the archive), and the PR or check that showed the Done when held) and removes the feature's row from the table.
- Needs the maintainer. An optional `## Needs the maintainer` section, after `Next ID` and above In progress, lists in one place every open row whose Who is `maintainer`. Each line is `- <ID>: <the one thing the maintainer must do>`, a copy of the first sentence of the row's ask (see Who), or the one line `- none`. It is an index, not a status: nothing moves, and the row's Who and its own section stay the source of truth. Every listed row exists, is open and has Who `maintainer`, and every open row with Who `maintainer` is listed. Who is `maintainer` here only when the maintainer must act now: a reserved action (a publish, an install, new access, a secret value, a public post), or a decision that blocks ready work and that data cannot settle. A row the maintainer parked in On hold also has Who `maintainer`, since only they can move it out, and its index line says what they must decide (for example "say go or keep holding"). A row parked under a recorded Deferred line with a reopen trigger has Who `agent`, even in On hold, and the agent re-checks the trigger. When the trigger fires, the agent sets Who to `maintainer`, says in the Next step that the trigger fired, and lists the row in the index, so the maintainer decides whether to move it out. A choice that no data ranks becomes a Dial or Deferred line with Who `agent`, never an ask, unless deferring it would block ready work (then it is a decision row with Who `maintainer`), and a wording approval is settled by review, so Who is `agent`.
- On hold. An optional `## On hold` section, after Needs definition, parks work until the maintainer says go. It is not Blocked: nobody else is being waited on. Columns are the Blocked ones, Who is `maintainer` unless the row is parked under a recorded Deferred line with a reopen trigger, which sets Who to `agent` and names the line as `Deferred line of <date>` in its Next step, and Since is the date it was parked. Next step starts `Ready: ` and the first concrete step (Done when is then a runnable check. `Open:` marks a Done when that is still a question, so a `Ready:` row never starts it) or `Needs definition: ` and what is missing. Agents never pick an On hold row. Only the maintainer moves one out, in a `chore(backlog):` PR listed under Features for review, or stated in the PR body for a row in no feature, in a backlog with no Features table. A row in In progress or Ready to build never says `Blocked by` an On hold row. A feature whose open rows are all On hold stays in the Features table, last.
- Work with no PR, such as a settings change, stays in Ready to build until the backlog step archives it. A settings row closes only after the setting is read back.
- Who. Whoever must act now. `agent`: any agent may pick it up. `maintainer`: the maintainer must act now, for a reserved action (such as a secret value or an account setting) or a decision that blocks ready work and that data cannot settle. A row set to `maintainer` only for a policy decision goes back to `agent` once that decision is written down, for example in AGENTS.md. A row with Who `maintainer` is its gate's one home: outside On hold, its Next step starts `Ask: ` and the one thing the maintainer must decide or do (a decision, an approval, a login, or a reserved action such as a publish, new access or a secret value), and a decision row's `Missing: ` counts as its ask. Any other row that waits on the maintainer names that row's ID and does not restate the ask.
- Row bar. A Description is at most two sentences: what the item is and why it matters. Detail goes in the linked issue or decision record, or in the notes file when the row has neither. A Next step names the condition to check, not a snapshot of today: "update the branch if it conflicts with main", not "it is behind main".
- Public. This file is public. It never holds an unfixed security issue, a private link, personal data or a local path. People appear only by @handle.
- Seeding. A backlog PR from `main` may add or re-plan many rows at once. It follows every other rule here.
- Asking for work. Open a GitHub issue. Accepted issues become rows that cite the issue number. The board holds planned work: ours, plus accepted issues.
- Outside pull requests. An outside PR never edits a row while it is open. At merge, the maintainer's squash message adds `Closes: RN-12`, and the next backlog step archives the row with the PR and credits the @handle. Before starting a row, check for an open PR that links its issue, and review that PR instead. Open PRs are reviewed before the board's next item.
