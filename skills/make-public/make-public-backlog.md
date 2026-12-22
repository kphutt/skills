<!-- backlog-format: 4 -->
# make-public backlog

Open work for the make-public skill. Closed work is in [make-public-archive.md](make-public-archive.md). Facts git can't show are in [make-public-notes.md](make-public-notes.md). The rules for this file are at the [bottom](#how-this-file-works).

## Links

- Repo: https://github.com/kphutt/skills
- Board: this file
- Work across the whole repo: the [root backlog](../../skills-backlog.md)
- Ask for work: [open an issue](https://github.com/kphutt/skills/issues/new/choose)

Next ID: MP-5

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
| MP-4 | Never print a private term from the readiness scan | agent | `public_readiness.py` prints each matched private term, and the line it matched on, in its human output. A run on 2026-12-21 put a term into an agent's tool output. | Change `report` so a `word` finding prints where the hit is (the commit and the file or `message`, or the PR or issue number) and the term's index in the words file (or a short hash of it), with no match text and no line snippet. Mask every term in the rest of the output too: a `path`, `id` or `email` finding's match and snippet, and the file name in the location. Test it with a words file of known terms and a repo that contains each, including one on the same line as a private path and one in a file name | A test in `test_public_readiness.py` fails if any term's text, in any case, appears in the output of a run that has findings, and the output still says where each finding's first hit is |
| MP-3 | Read the private terms file the way the commit gate does | agent | `public_readiness.py` reads `--words` as plain UTF-8 and keeps a leading byte order mark, which the commit gate strips. The first term then never matches, and the scrub reads as clean. | Read the file as `utf-8-sig` in `load_words`, and add a test | A test in `test_public_readiness.py` gives a terms file that starts with a byte order mark and expects its first term found; it fails today |
| MP-1 | Reword make-public's license text as advice to the reader | agent | "The choice is still open" reads as if the kit's author has not decided, when the kit means the reader should pick. | Reword the three places it appears: `skills/make-public/README.md` lines 38 and 292, and `skills/make-public/assets/make-public-backlog.md` line 14 | The LICENSE component, "Choosing the license" and the license row in `assets/make-public-backlog.md` each tell the reader to pick one and record why |
| MP-2 | Fold the fixes from make-public's first real run into the kit | agent | Running the kit on this repo showed missing steps and wrong Done when lines in its README and its backlog rows. The list is in the Done when. | Apply them, with the Commit gate component describing `skills/make-public/scripts/commit_gate.py` | The kit has a Commit gate and a Repository page component; the tracker-ID scrub says to list real prefixes, not a generic pattern; with history kept, a scrub closes when every remaining finding is history-only and accepted; the employer-name row's Who is `maintainer`; rows the repo already meets go straight to the archive; and the going-public checklist stays out of the repository |

## Needs definition

| # | Item | Who | Description | Next step | Done when |
|---|---|---|---|---|---|

## How this file works

<!-- backlog-rules v2. -->

Rules block from kphutt/skills backlogs at 882d6d2.

- One writer. Only the maintainer's backlog-sync PRs (titled `chore(backlog):`) edit this file, the archive and the notes. The backlog step runs from `main` after merges, as its own small PR, one at a time. Feature PRs, contributor PRs included, never edit these three files.
- Closing. A PR names the item it finishes with a `Closes: MP-12` line in its body, or `Closes: none, <reason>`. After merge, the backlog step moves the row to the archive with the PR, the commit and, once a release contains it, the version. If a PR closes a row and also edits the board, its archive row cites "the commit that adds this row", and the next sync replaces that with the full hash. If the PR that opened a row never merged, the archive row cites the PR that replaced it, and that sync PR says `Closes: none, <reason>`.
- IDs. Every item has a permanent ID that is never reused. The `MP-` prefix keeps GitHub from reading it as an issue or PR number. Only the backlog step assigns IDs, from the `Next ID` line near the top of this file, and raises it in the same commit.
- Order. A row's position is its order. The next item is the top row of In progress, or else the top row of Ready to build. A Features table ranks Ready to build (see Features). The top In progress row names its PR in Description or Next step, and its Next step says when with `Waiting on:`, once, when, if, until or after; the top Ready to build row names a PR, path or link to start from.
- Sections are status. In progress: one of our own open PRs, draft allowed, carries the item's `Closes:` line. Blocked: waiting on something named in Next step, since the date in Since. A row that reads "blocked, then only if X" is a decision, not a wait: it goes in Needs definition with Who set to the person who decides. Ready to build: defined, with a Done when. Needs definition: not yet ready to build. On hold: parked by the maintainer (see On hold).
- Decision rows. A design question is a Needs definition row with Who `maintainer`. Its Next step starts `Missing: ` and names the choice still to make. Its Done when is "a merged change to <doc> § <section>", naming the doc and the section that will hold the answer.
- Features. An optional `## Features` section holds one table that says which open rows serve which feature: a short name, the outcome in one sentence that says who notices it, a runnable Done when, and the row IDs in the Rows cell, the only place that link is written. Every open row, Needs definition, On hold and Research included, is listed under exactly one feature. A Rows cell lists only open rows, never archived ones. The maintainer reviews features and sets their order.
- Features for review. A sync PR that adds, changes, reorders or finishes a feature, or moves a row out of On hold, starts its body with a short list of each, saying what changed and why. A feature is archived only after the maintainer confirms, so that PR is held until they answer. A PR that changes only rows needs no list.
- Feature order. The top feature comes first, and Ready to build rows follow it, except where a Blocks or Blocked by link says otherwise.
- Finishing a feature. Once the maintainer confirms its Done when held, the same PR adds one line under `## Features done` in the notes file (the date, the feature name, the IDs of the rows it shipped (from the archive), and the PR or check that showed the Done when held) and removes the feature's row from the table.
- Needs the maintainer. An optional `## Needs the maintainer` section, after `Next ID` and above In progress, lists in one place every open row whose Who is `maintainer`. Each line is `- <ID>: <the one thing the maintainer must do>`, a copy of the first sentence of the row's ask (see Who), or the one line `- none`. It is an index, not a status: nothing moves, and the row's Who and its own section stay the source of truth. Every listed row exists, is open and has Who `maintainer`, and every open row with Who `maintainer` is listed. Who is `maintainer` here only when the maintainer must act now: a reserved action (a publish, an install, new access, a secret value, a public post), or a decision that blocks ready work and that data cannot settle. A row the maintainer parked in On hold also has Who `maintainer`, since only they can move it out, and its index line says what they must decide (for example "say go or keep holding"). A row parked under a recorded Deferred line with a reopen trigger has Who `agent`, even in On hold, and the agent re-checks the trigger. When the trigger fires, the agent sets Who to `maintainer`, says in the Next step that the trigger fired, and lists the row in the index, so the maintainer decides whether to move it out. A choice that no data ranks becomes a Dial or Deferred line with Who `agent`, never an ask, unless deferring it would block ready work (then it is a decision row with Who `maintainer`), and a wording approval is settled by review, so Who is `agent`.
- On hold. An optional `## On hold` section, after Needs definition, parks work until the maintainer says go. It is not Blocked: nobody else is being waited on. Columns are the Blocked ones, Who is `maintainer` unless the row is parked under a recorded Deferred line with a reopen trigger, which sets Who to `agent` and names the line as `Deferred line of <date>` in its Next step, and Since is the date it was parked. Next step starts `Ready: ` and the first concrete step (Done when is then a runnable check. `Open:` marks a Done when that is still a question, so a `Ready:` row never starts it) or `Needs definition: ` and what is missing. Agents never pick an On hold row. Only the maintainer moves one out, in a `chore(backlog):` PR listed under Features for review, or stated in the PR body for a row in no feature, in a backlog with no Features table. A row in In progress or Ready to build never says `Blocked by` an On hold row. A feature whose open rows are all On hold stays in the Features table, last.
- Work with no PR, such as a settings change, stays in Ready to build until the backlog step archives it. A settings row closes only after the setting is read back.
- Who. Whoever must act now. `agent`: any agent may pick it up. `maintainer`: the maintainer must act now, for a reserved action (such as a secret value or an account setting) or a decision that blocks ready work and that data cannot settle. A row set to `maintainer` only for a policy decision goes back to `agent` once that decision is written down, for example in AGENTS.md. A row with Who `maintainer` is its gate's one home: outside On hold, its Next step starts `Ask: ` and the one thing the maintainer must decide or do (a decision, an approval, a login, or a reserved action such as a publish, new access or a secret value), and a decision row's `Missing: ` counts as its ask. Any other row that waits on the maintainer names that row's ID and does not restate the ask.
- Row bar. A Description is at most two sentences: what the item is and why it matters. Detail goes in the linked issue or decision record, or in the notes file when the row has neither. A Next step names the condition to check, not a snapshot of today: "update the branch if it conflicts with main", not "it is behind main".
- Public. This file is public. It never holds an unfixed security issue, a private link, personal data or a local path. People appear only by @handle.
- Seeding. A backlog PR from `main` may add or re-plan many rows at once. It follows every other rule here.
- Asking for work. Open a GitHub issue. Accepted issues become rows that cite the issue number. The board holds planned work: ours, plus accepted issues.
- Outside pull requests. An outside PR never edits a row while it is open. At merge, the maintainer's squash message adds `Closes: MP-12`, and the next backlog step archives the row with the PR and credits the @handle. Before starting a row, check for an open PR that links its issue, and review that PR instead. Open PRs are reviewed before the board's next item.
