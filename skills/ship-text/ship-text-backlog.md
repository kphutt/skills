<!-- backlog-format: 4 -->
# ship-text backlog

Open work for the ship-text skill. Closed work is in [ship-text-archive.md](ship-text-archive.md). Facts git can't show are in [ship-text-notes.md](ship-text-notes.md). The rules for this file are at the [bottom](#how-this-file-works).

## Links

- Repo: https://github.com/kphutt/skills
- Board: this file
- Work across the whole repo: the [root backlog](../../skills-backlog.md)
- Plan for the first release: [ship-text v0.1](../../docs/plans/ship-text-v0.1-release.md)
- Ask for work: [open an issue](https://github.com/kphutt/skills/issues/new/choose)

Next ID: ST-14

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
| ST-1 | Move ship-text's skill files into this repo | agent | Its `SKILL.md`, its round script and its lint styles, with private paths, incident references and tracker IDs removed (v0.1 plan, step 7). The test set stays out until each case is rewritten. | Move the files, now that the commit gate is on `main` | The files are here, and the readiness script and the secret scan are clean on full history |
| ST-2 | Run ship-text's reviewers inside the user's own AI tool | agent | Two fresh-context reviews with no outside tools installed, and no outside-reviewer code in the public copy (v0.1 plan, step 3). | First run the plan's dev-split comparison of the in-tool pair against the outside pair; if the in-tool pair catches about 20% fewer fix cases or blocks more keep cases, the maintainer picks the next step | A run with no outside tools installed still gets two reviews |
| ST-3 | Report a skipped reviewer in the first line of ship-text's report | agent | A run that lost a reviewer must not open with a clean summary (v0.1 plan, step 4). | Build it from the [skipped-reviewer spec](../../docs/designs/ship-text-skipped-reviewer.md) once ST-1 has moved ship-text's round script here | A test that forces one reviewer into each status but `ok` gets a first line naming that reviewer and status, in both the round summary and the final report, and a fully reviewed run keeps its clean first line |
| ST-4 | Treat every ship-text draft as public | agent | An always-on check that flags personal email addresses, other personal data, private paths, tracker references and the names of private people (v0.1 plan, step 5). The one exception is the maintainer's own content in a repo the maintainer has marked private by design. | Build it from the [always-public spec](../../docs/designs/ship-text-always-public.md) once ST-1 has moved ship-text's files here | Each kind of leak in a test draft is flagged, and the exception case passes |

## Needs definition

| # | Item | Who | Description | Next step | Done when |
|---|---|---|---|---|---|
| ST-5 | Prove every fact in a ship-text draft | agent | Before round 1 and after each revision, list every number, name, date, link, version and "X does Y" statement with the command, file and line, or source that proves it. In real use, every false sentence that got through was a claim nobody had run against the code. | Write the spec from the [proof-step concept](../../docs/designs/ship-text-proof-step-concept.md) | Every false fact in the train and dev drafts shows up as a false row, and no keep draft is blocked |
| ST-6 | Keep ship-text's output short, with the context its reader needs | agent | The `first-read` and `flow` questions ask about both failures, too terse to follow and padded, so an expert and a newcomer can both read it. | Write a spec and golden cases for both failures | The terse cases and the padded cases in train and dev each fail, and the keep cases pass |
| ST-7 | Review the edits ship-text makes after its last round | agent | A late edit is never reviewed today. | Write a spec | The report shows a review of each late edit, or lists it as unreviewed |
| ST-8 | Set a length budget for each kind of text | agent | A release note and a PR body need different limits. | Write a spec | The lint flags a draft over its budget |
| ST-9 | Decide whether a code-blind reviewer's unchecked claims count as findings | agent | Recommended: no, because the proof step (ST-5) checks those claims instead. | Once ST-1 and ST-5 are done, run the dev cases both ways, and keep the policy that catches every false fact with no keep case blocked. Record it as a Decision line in the notes | `ship-text-notes.md` has a Decision line that names the policy kept and both runs' dev scores, and ship-text follows that policy |
| ST-10 | Decide whether to merge ship-text's playbook rules into fewer | agent | The old ship-text board recorded 53 rules. Recommended: merge them, because a reviser applies only the rules it remembers. | Once ST-1 is done, score the train and dev cases with the rules as they are and merged, and keep the merge only if every case scores the same or better. Record it as a Decision line in the notes | `ship-text-notes.md` has a Decision line with both scores, and the playbook is merged only if every test case scored the same or better |
| ST-11 | Score ship-text against its bars | agent | A published score needs more cases first. The old ship-text board set the bar at 20 fix and 15 keep cases per scoring set, from 8 or more threads. | Add cases until each scoring set has enough | A scored result is published with the test set it used |
| ST-12 | Publish ship-text | agent | It installs with one command, in the layout SK-5 in the root backlog sets. | Write a spec that follows the install commands in the repo README's Quick start, which SK-5 tested | ship-text installs with one command |
| ST-13 | Make a long doc easier to read without losing facts or going bland | agent | A method of five techniques for a deeper but easier long doc, with flow, readability and less duplication as goals alongside the fact check: list every fact before and after a rewrite and report any that dropped, put a short skimmable top over depth below with long tables and logs in `<details>` folds, swap abstract prose for concrete mechanism (a traced example, the actual rule, a small diagram), cut only repeats and repeated hedges so each limit is stated once, and give reference material as tables in the order the reader meets it with word counts before and after; it keeps every fact, and dropping one on purpose (stale, wrong or not needed) is a separate decision, made and recorded on its own, never a side effect of a rewrite. The last technique worked in [purnell-maneuver #49](https://github.com/kphutt/purnell-maneuver/pull/49) and [#118](https://github.com/kphutt/purnell-maneuver/pull/118). | Read the result of the method's pilot on one page in purnell-maneuver ([#173](https://github.com/kphutt/purnell-maneuver/pull/173), merged): which techniques held, the fact-list diff, the word counts before and after, whether a cold reader's paraphrase improved, and how the page scored on flow, readability and less duplication. Write skill text only after that | The pilot's result is recorded in `ship-text-notes.md`, and the techniques that held are written into ship-text with a case that fails without them |

## Not doing

- ship-text posting the text. A person always makes the final call.
- A switch to skip ship-text's lint. A skip switch is a bypass.

## How this file works

<!-- backlog-rules v2. -->

Rules block from kphutt/skills backlogs at 882d6d2.

- One writer. Only the maintainer's backlog-sync PRs (titled `chore(backlog):`) edit this file, the archive and the notes. The backlog step runs from `main` after merges, as its own small PR, one at a time. Feature PRs, contributor PRs included, never edit these three files.
- Closing. A PR names the item it finishes with a `Closes: ST-12` line in its body, or `Closes: none, <reason>`. After merge, the backlog step moves the row to the archive with the PR, the commit and, once a release contains it, the version. If a PR closes a row and also edits the board, its archive row cites "the commit that adds this row", and the next sync replaces that with the full hash. If the PR that opened a row never merged, the archive row cites the PR that replaced it, and that sync PR says `Closes: none, <reason>`.
- IDs. Every item has a permanent ID that is never reused. The `ST-` prefix keeps GitHub from reading it as an issue or PR number. Only the backlog step assigns IDs, from the `Next ID` line near the top of this file, and raises it in the same commit.
- Order. A row's position is its order. The next item is the top row of In progress, or else the top row of Ready to build. A Features table ranks Ready to build (see Features). The top In progress row names its PR in Description or Next step, and its Next step says when with `Waiting on:`, once, when, if, until or after; the top Ready to build row names a PR, path or link to start from.
- Sections are status. In progress: one of our own open PRs, draft allowed, carries the item's `Closes:` line. Blocked: waiting on something named in Next step, since the date in Since. A row that reads "blocked, then only if X" is a decision, not a wait: it goes in Needs definition with Who set to the person who decides. Ready to build: defined, with a Done when. Needs definition: not yet ready to build. On hold: parked by the maintainer (see On hold).
- Decision rows. A design question is a Needs definition row with Who `maintainer`. Its Next step starts `Missing: ` and names the choice still to make. Its Done when is "a merged change to <doc> § <section>", naming the doc and the section that will hold the answer.
- Features. An optional `## Features` section holds one table that says which open rows serve which feature: a short name, the outcome in one sentence that says who notices it, a runnable Done when, and the row IDs in the Rows cell, the only place that link is written. Every open row, Needs definition, On hold and Research included, is listed under exactly one feature. A Rows cell lists only open rows, never archived ones. The maintainer reviews features and sets their order.
- Features for review. A sync PR that adds, changes, reorders or finishes a feature, or moves a row out of On hold, starts its body with a short list of each, saying what changed and why. A feature is archived only after the maintainer confirms, so that PR is held until they answer. A PR that changes only rows needs no list.
- Feature order. The top feature comes first, and Ready to build rows follow it, except where a Blocks or Blocked by link says otherwise.
- Finishing a feature. Once the maintainer confirms its Done when held, the same PR adds one line under `## Features done` in the notes file (the date, the feature name, the IDs of the rows it shipped (from the archive), and the PR or check that showed the Done when held) and removes the feature's row from the table.
- Needs the maintainer. An optional `## Needs the maintainer` section, after `Next ID` and above In progress, lists in one place every open row whose Who is `maintainer`. Each line is `- <ID>: <the one thing the maintainer must do>`, a copy of the first sentence of the row's ask (see Who), or the one line `- none`. It is an index, not a status: nothing moves, and the row's Who and its own section stay the source of truth. Every listed row exists, is open and has Who `maintainer`, and every open row with Who `maintainer` is listed. Who is `maintainer` here only when the maintainer must act now: a reserved action (a publish, an install, new access, a secret value, a public post), or a decision that blocks ready work and that data cannot settle. A row the maintainer parked in On hold also has Who `maintainer`, since only they can move it out, and its index line says what they must decide (for example "say go or keep holding"). A row parked under a recorded Deferred line with a reopen trigger has Who `agent`, even in On hold, and the agent re-checks the trigger. When the trigger fires, the agent sets Who to `maintainer`, says in the Next step that the trigger fired, and lists the row in the index, so the maintainer decides whether to move it out. A choice that no data ranks becomes a Dial or Deferred line with Who `agent`, never an ask, unless deferring it would block ready work (then it is a decision row with Who `maintainer`), and a wording approval is settled by review, so Who is `agent`.
- On hold. An optional `## On hold` section, after Needs definition, parks work until the maintainer says go. It is not Blocked: nobody else is being waited on. Columns are the Blocked ones, Who is `maintainer` unless the row is parked under a recorded Deferred line with a reopen trigger, which sets Who to `agent` and names the line as `Deferred line of <date>` in its Next step, and Since is the date it was parked. Next step starts `Ready: ` and the first concrete step (Done when is then a runnable check. `Open:` marks a Done when that is still a question, so a `Ready:` row never starts it) or `Needs definition: ` and what is missing. Agents never pick an On hold row. Only the maintainer moves one out, in a `chore(backlog):` PR listed under Features for review, or stated in the PR body for a row in no feature, in a backlog with no Features table. A row in In progress or Ready to build never says `Blocked by` an On hold row. A feature whose open rows are all On hold stays in the Features table, last.
- Decide before measuring (optional). When work runs experiments, a migration or a measured comparison, its plan merges as its own PR before the first run. The check: the plan PR's merge time comes before the first run's start time. Delete this line if the project runs no such work.
- Work with no PR, such as a settings change, stays in Ready to build until the backlog step archives it. A settings row closes only after the setting is read back.
- Who. Whoever must act now. `agent`: any agent may pick it up. `maintainer`: the maintainer must act now, for a reserved action (such as a secret value or an account setting) or a decision that blocks ready work and that data cannot settle. A row set to `maintainer` only for a policy decision goes back to `agent` once that decision is written down, for example in AGENTS.md. A row with Who `maintainer` is its gate's one home: outside On hold, its Next step starts `Ask: ` and the one thing the maintainer must decide or do (a decision, an approval, a login, or a reserved action such as a publish, new access or a secret value), and a decision row's `Missing: ` counts as its ask. Any other row that waits on the maintainer names that row's ID and does not restate the ask.
- Row bar. A Description is at most two sentences: what the item is and why it matters. Detail goes in the linked issue or decision record, or in the notes file when the row has neither. A Next step names the condition to check, not a snapshot of today: "update the branch if it conflicts with main", not "it is behind main".
- Public. This file is public. It never holds an unfixed security issue, a private link, personal data or a local path. People appear only by @handle.
- Seeding. A backlog PR from `main` may add or re-plan many rows at once. It follows every other rule here.
- Asking for work. Open a GitHub issue. Accepted issues become rows that cite the issue number. The board holds planned work: ours, plus accepted issues.
- Outside pull requests. An outside PR never edits a row while it is open. At merge, the maintainer's squash message adds `Closes: ST-12`, and the next backlog step archives the row with the PR and credits the @handle. Before starting a row, check for an open PR that links its issue, and review that PR instead. Open PRs are reviewed before the board's next item.
