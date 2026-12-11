<!-- backlog-format: 4 -->
# backlogs backlog

Open work for the backlogs skill. Closed work is in [backlogs-archive.md](backlogs-archive.md). Facts git can't show are in [backlogs-notes.md](backlogs-notes.md). The rules for this file are at the [bottom](#how-this-file-works).

## Links

- Repo: https://github.com/kphutt/skills
- Board: this file
- Work across the whole repo: the [root backlog](../../skills-backlog.md)
- Ask for work: [open an issue](https://github.com/kphutt/skills/issues/new/choose)

Next ID: BL-15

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
| BL-1 | Make the backlogs kit agree with itself on columns | agent | Its rules say every open table has the same columns, but its Blocked table adds a Since column. | Reword the rule or the template so they match | The rule and the template say the same thing |
| BL-3 | Name no hosted tracker product in the backlogs skill's description | agent | The `description` in `skills/backlogs/SKILL.md` names one product where "another tracker" says the same thing. | Reword the description | The description names no tracker product |
| BL-5 | Flag a done row that is still open | agent | A merged PR's `Closes:` line names a row that is still in a backlog, so finished work looks open. The check reads merged PR bodies from `gh`, or from a file passed in. | Add the check to `check_all_backlogs.py` with a `--merged-prs <file>` input and a `gh` fallback, and make a missing `gh` with no file a finding | `python skills/backlogs/scripts/check_all_backlogs.py skills --merged-prs <file>` exits 1 and names the ID when the file holds a merged PR whose `Closes:` names an open row, exits 0 once the row is archived, and exits 1 when it has neither `gh` nor a file; a test covers all three |
| BL-6 | Flag a revisit or Deferred trigger that has fired | agent | A decision line's Revisit or Reopens date has passed, or its trigger names an ID that is now in the archive, and no one has acted. BL-4 covers a stale board; this covers a trigger that came due. | Add the check to `check_all_backlogs.py`, reading dates and IDs from each notes file, with a `--today <date>` option so a test can fix the date | The check exits 1 and names the line for a past date and for a trigger naming an archived ID, and exits 0 for a future date and for a trigger naming an open ID; a test covers all four |
| BL-7 | Flag a decision line in an old shape | agent | Lines still written as `DECISION:`, `DIAL:` or `DEFERRED:`, with `— data:`, or ending in "judgment call", dates out of order, and a line written twice make the record hard to trust. | Add the check to `check_all_backlogs.py`, reading each notes file's decision lines | The check exits 1 and names the line for each of those five shapes in a fixture notes file, and exits 0 for a clean one; a test covers all six |
| BL-8 | Read the checked branch through git, and warn when the checkout is behind | agent | A check that reads the working tree passes on stale files and misses a row archived on `origin/main`. It should read each backlog file with `git show <ref>:<path>` and warn when the local checkout is behind that ref. | Add a `--ref <ref>` option to `check_all_backlogs.py` that reads every file through git, and treat an unreadable ref as a finding | With the checkout one commit behind `origin/main`, the check prints a "behind" warning and its result matches the files at `origin/main`, not the working tree; with an unreadable ref it exits 1; a test covers both |
| BL-9 | Say how to write a row whose work is in another repository | agent | A cold reader of a moved backlog found rows for code in another repository with no repo, path or way to close, and rule 6 covers only settings outside the repo. When that repository is not public, the rules bar linking to it, so the row fails the resume test however well it is written. | Add a rule: name the other repository and path in the row, say who applies it, and say what closes the row. Where the repository is not public, the row carries a named pointer instead, which the maintainer's own setup turns into the repository, path and test command | A test fails if the README and HOW-TO-START have no rule on rows for work in another repository, and the check script fails a row marked as needing work outside public view that has no named pointer; both fail today |
| BL-10 | Flag a Ready order that no decision line explains | agent | Position is the order, but a cold reader of a moved backlog could not tell why its top row came first. The check passed it. | Add the check to `check_backlog.py`: with two or more Ready to build rows, a notes `Decision:` line must name the top row's ID in its decision sentence as the row placed first; an ID named only in passing does not count. The top Ready rows of all five backlogs here have no such line yet, so the same PR adds one for each, or the check starts as a warning | A fixture with two Ready rows and no decision line naming the top one exits 1, and adding that line makes it exit 0; a test covers both |
| BL-11 | Give the backlog step a first-sync anchor | agent | The step starts from the newest `chore(backlog): sync to <hash>` commit. A repo's first sync has none, so the step finds nothing. | Say in the step that, with no sync commit, the anchor is the setup PR's commit, and copy that into the AGENTS.md text | A test fails if HOW-TO-START's backlog step lacks the setup-commit fallback; it fails today |
| BL-12 | Put the PR template in the kit, with the comment above `Closes:` | agent | The setup step asks for a last `Closes:` line with a comment, but not where. A comment after the line hides it from the trailer parser. | Add `assets/pull-request-template.md` with the comment above the line, and say in the setup step that `Closes:` is the last paragraph | A check fails on a PR template whose last non-blank line is not a `Closes:` line; no such check exists today |
| BL-13 | Say which kit files a repo copies, and define `<kit>` | agent | HOW-TO-START uses `<kit>` without saying what it is, and never says the tests need pytest and are optional for a repo that copies only the script. | Define `<kit>` once, and add one line to the copy step naming the script as the copy and the tests as optional | A test fails if HOW-TO-START uses `<kit>` with no defining line, or the copy step lacks the words "tests" and "pytest"; it fails today |
| BL-14 | Tell movers to search outside the repo for the old tracker file name | agent | The Pick your path bullet on moving an existing repo in-repo says to search your written rules for places that read the old tracker. Review routines and bots kept outside the repo can still name it and read a dead file. | Add a line to that bullet: list tooling outside the repo that names the old file, and fix or file each | A test fails if that bullet has no outside-tooling line; it fails today |

## Needs definition

| # | Item | Who | Description | Next step | Done when |
|---|---|---|---|---|---|
| BL-4 | Flag a stale backlog | agent | The old boards had a Reviewed date to check; the three-file format has none, so stale needs a new definition. | Write a spec that says what stale means here | A check that runs on every push fails a stale backlog |

## How this file works

<!-- backlog-rules v2. -->

Rules block from kphutt/skills backlogs at 2a29b58.

- One writer. Only the maintainer's backlog-sync PRs (titled `chore(backlog):`) edit this file, the archive and the notes. The backlog step runs from `main` after merges, as its own small PR, one at a time. Feature PRs, contributor PRs included, never edit these three files.
- Closing. A PR names the item it finishes with a `Closes: BL-12` line in its body, or `Closes: none, <reason>`. After merge, the backlog step moves the row to the archive with the PR, the commit and, once a release contains it, the version. If a PR closes a row and also edits the board, its archive row cites "the commit that adds this row", and the next sync replaces that with the full hash. If the PR that opened a row never merged, the archive row cites the PR that replaced it, and that sync PR says `Closes: none, <reason>`.
- IDs. Every item has a permanent ID that is never reused. The `BL-` prefix keeps GitHub from reading it as an issue or PR number. Only the backlog step assigns IDs, from the `Next ID` line near the top of this file, and raises it in the same commit.
- Order. A row's position is its order. The next item is the top row of In progress, or else the top row of Ready to build. A Features table ranks Ready to build (see Features).
- Sections are status. In progress: one of our own open PRs, draft allowed, carries the item's `Closes:` line. Blocked: waiting on something named in Next step, since the date in Since. A row that reads "blocked, then only if X" is a decision, not a wait: it goes in Needs definition with Who set to the person who decides. Ready to build: defined, with a Done when. Needs definition: not yet ready to build. On hold: parked by the maintainer (see On hold).
- Decision rows. A design question is a Needs definition row with Who `maintainer`. Its Next step starts `Missing: ` and names the choice still to make. Its Done when is "a merged change to <doc> § <section>", naming the doc and the section that will hold the answer.
- Features. An optional `## Features` section holds one table that says which open rows serve which feature: a short name, the outcome in one sentence that says who notices it, a runnable Done when, and the row IDs in the Rows cell, the only place that link is written. Every open row, Needs definition, On hold and Research included, is listed under exactly one feature. A Rows cell lists only open rows, never archived ones. The maintainer reviews features and sets their order.
- Features for review. A sync PR that adds, changes, reorders or finishes a feature, or moves a row out of On hold, starts its body with a short list of each, saying what changed and why. A feature is archived only after the maintainer confirms, so that PR is held until they answer. A PR that changes only rows needs no list.
- Feature order. The top feature comes first, and Ready to build rows follow it, except where a Blocks or Blocked by link says otherwise.
- Finishing a feature. Once the maintainer confirms its Done when held, the same PR adds one line under `## Features done` in the notes file (the date, the feature name, the IDs of the rows it shipped (from the archive), and the PR or check that showed the Done when held) and removes the feature's row from the table.
- On hold. An optional `## On hold` section, after Needs definition, parks work until the maintainer says go. It is not Blocked: nobody else is being waited on. Columns are the Blocked ones, Who is always `maintainer`, and Since is the date it was parked. Next step starts `Ready: ` and the first concrete step (Done when is then a runnable check. `Open:` marks a Done when that is still a question, so a `Ready:` row never starts it) or `Needs definition: ` and what is missing. Agents never pick an On hold row. Only the maintainer moves one out, in a `chore(backlog):` PR listed under Features for review, or stated in the PR body for a row in no feature, in a backlog with no Features table. A row in In progress or Ready to build never says `Blocked by` an On hold row. A feature whose open rows are all On hold stays in the Features table, last.
- Work with no PR, such as a settings change, stays in Ready to build until the backlog step archives it. A settings row closes only after the setting is read back.
- Who. Whoever must act now. `agent`: any agent may pick it up. `maintainer`: it needs the maintainer, for example a secret, an account setting or a call on taste. A row set to `maintainer` only for a policy decision goes back to `agent` once that decision is written down, for example in AGENTS.md.
- Row bar. A Description is at most two sentences: what the item is and why it matters. Detail goes in the linked issue or decision record, or in the notes file when the row has neither. A Next step names the condition to check, not a snapshot of today: "update the branch if it conflicts with main", not "it is behind main".
- Public. This file is public. It never holds an unfixed security issue, a private link, personal data or a local path. People appear only by @handle.
- Seeding. A backlog PR from `main` may add or re-plan many rows at once. It follows every other rule here.
- Asking for work. Open a GitHub issue. Accepted issues become rows that cite the issue number. The board holds planned work: ours, plus accepted issues.
- Outside pull requests. An outside PR never edits a row while it is open. At merge, the maintainer's squash message adds `Closes: BL-12`, and the next backlog step archives the row with the PR and credits the @handle. Before starting a row, check for an open PR that links its issue, and review that PR instead. Open PRs are reviewed before the board's next item.
