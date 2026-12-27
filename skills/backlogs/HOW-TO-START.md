# Starting a backlog

How to give a repository its three backlog files, whether the project is new or already has work tracked somewhere else. The rules for keeping the files once they exist are in the [README](README.md). This page covers the first day.

Skip when: the kit doesn't fit personal or non-software planning whose content can't meet the public bar. Use a private tracker for those.

## Section names

Use the kit's set: In progress, Blocked, Ready to build, Needs definition. Some older backlogs use other names, such as Research for the last one. Rename them to the kit's set when you adopt this guide, so the check script and the backlog step find the same sections everywhere. The kit's template keeps Research only as an optional extra section. Parked work goes in the optional On hold section, described [below](#on-hold-section-optional).

## Features section (optional)

A flat list of one-PR rows hides which rows serve which feature. When that matters, add one `## Features` section after the `Next ID` line and before In progress. A backlog without it stays valid.

It holds one table, with no second table in the section:

| Feature | Outcome | Done when | Rows |
|---|---|---|---|
| Search | A visitor finds a page by typing a word | Typing a word on the search page lists the matching pages | <PREFIX>-3, <PREFIX>-5 |
| Supply-chain safety | A maintainer can trust that every dependency is pinned and audited | <the runnable check> | <PREFIX>-22, <PREFIX>-32 |

- Feature is a short name, used once. Outcome is one sentence that says who notices it: a user, a contributor or a maintainer. Done when is a check someone can run and see. Rows are comma-separated plain IDs with this backlog's prefix (no backticks or links). They are open rows only, never archived ones, in any order. Every cell is filled in.
- There is no `Part of` column on the rows. The feature's Rows cell is the one home for that fact.
- Agents manage features and rows, and the maintainer sets feature order. A `chore(backlog):` PR that adds, changes, reorders or finishes a feature starts its body with a short "Features for review" list: one entry per feature, saying what changed and why. The list keeps every feature change in view; the PR does not wait on an answer to it. A PR that changes only rows needs no list.
- Infrastructure can be a feature, and so can anything else: supply-chain safety, CI reliability, proofs and docs. Every open row, Needs definition, On hold and Research included, is listed under exactly one feature, and the check script fails a row that no feature lists or that two list. A backlog with no Features table has no such rule.
- An agent marks a feature done once the evidence is in: its Done when is met, and every one of its rows is closed or moved to another feature. The sync PR that archives it links that proof, a PR or a check anyone can open, in its "Features for review" list, and merges without waiting for an answer. A feature with no such proof stays in the table on `main`. The maintainer reopens a feature by saying so, and the next sync PR puts it back. The same PR writes one line under a `## Features done` heading in `<project>-notes.md`: the date, the feature name, the IDs of the rows it shipped (from the archive), and the PR or check that showed the Done when holds. In the same step it removes the feature's row from the Features table. The archive file's format does not change. The Features table's row order is the priority: the top feature comes first, and the maintainer sets that order with each project's session. Ready to build rows follow feature order, so rows of a higher feature come before rows of a lower one. The only exception is a dependency, which the Blocks and Blocked by links show. Without a Features table, the maintainer places rows. Reordering features goes in the PR's "Features for review" list. The sync PR that archives a row also drops its ID from its feature's Rows cell. A feature with no open row left has an empty Rows cell, which is a finding: archive the feature in the same PR on proof of its Done when, or add the missing rows. A feature whose open rows are all in On hold is a held feature, not a finding (see [On hold](#on-hold-section-optional)). Delete the section when no feature is open.

## On hold section (optional)

Some work is parked on purpose: the maintainer wants it later, or not until they say. That is not a wait on anyone, so it is not Blocked. Blocked means waiting on a named person or event outside the maintainer's own choice, and it is a place where something needs attention. On hold means the maintainer decided to wait, and nothing needs attention until they say go. Put a row in Blocked when something else must happen first, and in On hold when the maintainer chose to hold it.

Add one `## On hold` section after Needs definition. A backlog without it stays valid.

- It holds one table with the Blocked columns: `#`, `Item`, `Who`, `Description`, `Next step`, `Done when`, `Since`. Since is its own column, set once to the date the row was parked, and an edit to the row does not change it. Every cell is filled in.
- Who is `maintainer`, with one exception: a row parked under a recorded Deferred line with a reopen trigger has Who `agent`, because the agent re-checks the trigger. Its Next step names that line by its date, `Deferred line of <date>`, for example `Needs definition: parked under the Deferred line of 2026-11-01; re-check its trigger`, and the notes file holds the line `2026-11-01. Deferred: <what>. Reopens: <trigger>`. The check script accepts `agent` in On hold only when both hold. When the trigger fires, the agent sets Who to `maintainer`, says in the Next step that the trigger fired, and lists the row in the index, so the maintainer decides whether to move it out.
- Next step says whether the row is ready, and starts with exactly one of two prefixes. `Ready: <the first concrete step>` means the row could be built as soon as the maintainer says go, and its Done when is a runnable check, never one that starts `Open:` (the marker for a Done when that is still a question, not a check, in any case or with markup around it). `Needs definition: <what is missing>` means the row needs grooming first, and its Done when may still start `Open:`. `Missing:` is for decision rows, which sit in Needs definition, never On hold.
- Agents never pick a row from On hold, even when the row says `Ready:`. Only the maintainer moves a row out, in a `chore(backlog):` PR that lists the move under "Features for review", or, for a row that no feature lists in a backlog with no Features table, says it in the PR body.
- On hold rows are not blockers: Blocked rows need attention, and On hold rows wait only for the maintainer's say-so. For the same reason, a row in In progress or Ready to build never says `Blocked by` an On hold row: move it to On hold too, or drop the link.
- On hold rows are open rows for every other rule. A feature whose open rows are all in On hold is a held feature: it stays in the Features table, normally ordered last, and is not a finding. There is no extra table and no extra column for it.

## Needs the maintainer section (optional)

A maintainer who reads the board should not have to scan every table for the rows that wait on them. Add one `## Needs the maintainer` section after the `Next ID` line and above In progress. A backlog without it stays valid.

- It is an index, not a status. Nothing moves: each row's Who (`maintainer`) and its own section (Blocked, On hold, Needs definition or another) stay the source of truth, and the index only lists them in one place.
- Each line is `- <ID>: <the one thing the maintainer must do>`, or the one line `- none`. The text copies the row's ask word for word, usually its first sentence (see [One home for each ask](#one-home-for-each-ask)), so the two can't drift. The check reads no sentences: it passes a line that is the whole ask or its start, ending at a word's end. An On hold row has no ask, so its line says what the maintainer must decide.
- The check script reads the section only when it is present. Every listed ID must be an open row whose Who is `maintainer`, no ID is listed twice, and every open row whose Who is `maintainer` is listed, in any section. Both directions fail with a message that names the row.
- Name the heading exactly `## Needs the maintainer`. A backlog without that section fails if any line is an index line, `- <ID>: <text>` with the file's own prefix at the start of the line, wherever it sits: that is an index under a misspelled or broken heading, which would otherwise turn the check off. A `- none` line on its own never fails this way, because it is ordinary content under other headings.
- Who is `maintainer` only when the maintainer must act now: a reserved action (a publish, an install, new access, a secret value, a public post), or a decision that blocks ready work and that data cannot settle. A row the maintainer parked in On hold also has Who `maintainer`, since only they can move it out, and its index line says what they must decide (for example "say go or keep holding").
- A row parked under a recorded Deferred line with a reopen trigger has Who `agent`, even in On hold. The agent re-checks the trigger, and the row's Next step names the line as `Deferred line of <date>` (see [On hold](#on-hold-section-optional)).
- A choice that no data ranks becomes a Dial or Deferred line, Who `agent`, never an ask. If deferring the choice would block ready work, it is a decision row with Who `maintainer` instead. A wording approval is settled by review, so Who is `agent`.
- A row set to `maintainer` only for a policy decision goes back to `agent` once the decision is written down, and leaves the list with it.

### One home for each ask

A human gate, such as one confirm, is written once, in the row that waits on it. One gate written in about five places once took a PR five review rounds, because each copy drifted on its own.

- A row with Who `maintainer` names its ask: outside On hold, its Next step starts `Ask: ` and the one thing the maintainer must decide or do, in its first sentence. The thing is a decision, an approval, a login, or a reserved action such as a publish, new access or a secret value. A decision row's `Missing: ` counts as its ask. A reason or a recommendation may follow in later sentences.
- Any other row that waits on the maintainer names that row's ID, as in "after SK-43", and does not restate the ask. If no such row exists yet, the backlog step adds one, or the waiting row's Who becomes `maintainer`.
- A row with Who `maintainer` and nothing for a human to do goes back to `agent`.
- The index is optional. The ask lives in the row, so a backlog without the index loses nothing; the check does not ask for one.
- The check script prints a `check:` note, which never changes the exit code, for a maintainer row with no ask, for an index line that differs from its row's ask, and for any other row whose Next step waits on the maintainer but names no open maintainer row. The last one looks for set phrases, such as "get the maintainer's yes", "ask the maintainer" or "until the maintainer". A wait put in words the script does not know gets no note. A row that says it does not wait, or that states a rule about the maintainer, can still get one: read each note and decide.

The rule borrows from three trackers. A RACI chart names only one accountable person for each task ([RACI](https://en.wikipedia.org/wiki/Responsibility_assignment_matrix)). Jira gives an issue one assignee by design, and splits shared work into subtasks that each have their own ([Jira tips](https://confluence.atlassian.com/jiracoreserver/tips-and-tricks-938846174.html)). GitHub requests a code owner's review from the one CODEOWNERS file, rather than from a list kept by hand ([code owners](https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/customizing-your-repository/about-code-owners)), which is why the index is a copy the check pins, not a second home.

## Overview section (optional)

Add one `## Overview` section after Links and before the `Next ID` line when the project's goal is not plain from its README. It holds two short paragraphs and no table:

- **Goal:** what done means for the project, in one sentence.
- **Background:** two or three lines a new agent needs before it reads the rows, such as the key terms and where the design lives.

The check script does not read it, except that a table inside it is a finding.

## Decision rows

A design question that must be settled before work can be built is a decision row. It sits in Needs definition with Who `maintainer`. Its Next step starts `Missing: ` and names the choice still to make. Its Done when is a merged change to a named doc and section, written "a merged change to <doc> § <section>", so the answer lands where readers look for it. The row closes when that change merges.

Four prefixes say how ready a cell is:

- `Ready: ` starts an On hold row's Next step: the row could be built as soon as the maintainer says go.
- `Needs definition: ` starts an On hold row's Next step: the row needs grooming first.
- `Open: ` starts a Done when that is still a question, not a check.
- `Missing: ` starts a decision row's Next step: the choice the maintainer has not made yet.
- `Ask: ` starts the Next step of any other row with Who `maintainer` outside On hold: the one thing the maintainer must decide or do (see [One home for each ask](#one-home-for-each-ask)).

The check script reads `Ready:`, `Needs definition:` and `Open:` in On hold rows, and notes a maintainer row whose Next step starts with neither `Ask:` nor `Missing:`. Where a decision row sits and what its Done when names are checked in the audit.

## Decide before measuring (optional)

When work runs experiments, a migration or a measured comparison, write the plan first and merge it as its own PR before the first run. The plan names what is measured, how, and which result would change the decision. The check compares two times: the plan PR's merge time comes before the first run's start time. The first run is the first one with the change in place. A baseline read (the numbers before the change) and a check that the measuring tool works may both run before the plan merges. A plan that merges first can't be bent to fit the results. The check script does not read this. It is an audit item.

## Where the newer rules apply

One line per rule. A rule marked optional is for the repos it fits. Leave it out elsewhere.

| Rule | Applies when | Skip when | To fit more cases |
|---|---|---|---|
| [Overview](#overview-section-optional), optional | The project has a goal that isn't plain from its README | The README already says what done means | Add a short list of terms when rows use words a newcomer would not know |
| [Decision rows](#decision-rows) | A design question must be settled before rows can be built | The answer is already written down, or an agent can settle it from data | Point Done when at a new decision record when the reasoning is long |
| [Decide before measuring](#decide-before-measuring-optional), optional | Work runs experiments, a migration or a measured comparison | Ordinary feature work, where the PR itself is the plan | For a series of runs, merge one plan that names every run, or one plan per run |
| Archive Release column and Releases link, optional | The repo tags releases | The repo never tags releases | Add the column on the first tag. The check accepts the archive with or without it |
| [Needs the maintainer](#needs-the-maintainer-section-optional), optional | The maintainer wants one place to see what waits on them | No row has Who `maintainer`, or the board is small enough to read at a glance | Add a line only for work that truly needs the maintainer, and settle the rest with data |
| [Every open row in one feature](#features-section-optional) | The backlog has a Features table | It has no Features table | None |
| [Rows cells: open rows only](#features-section-optional) | The backlog has a Features table | It has no Features table | None |
| [Decisions in the notes file](#decisions-in-the-notes-file) | A project decision is worth a dated line | No project decision is worth recording | For a design decision with long reasoning, write a decision record, and add a one-line entry that links it |

## Decisions in the notes file

This is optional: add a `## Decisions` section to the notes file when a project decision is worth a dated line. One line per choice, newest first. Every line starts with the date and its kind, and each kind has its own fields. A **decision** is settled by named evidence: the decision in one sentence, the data (a source and what it showed), the cost accepted, and when to revisit. A **dial** is a value expected to move: its kind (calibrate then fix, adaptive or scoped), the current value, where it lives (a config key or a line in a file), the signal that should move it, who or what adjusts it, and, for a calibrate-then-fix dial, what ends the watching (`Fixes when`). A **deferred** choice is not made yet: what reopens it (a trigger or a date) and what data to collect until then, written `<date>. Deferred: <what>. Reopens: <trigger or date>. Collect: <data>.`, the shape the check script reads when an On hold row names it. A choice with no evidence is a dial or a deferred choice, never a guess. The wording is [rule 5 of the reporting rules](https://github.com/kphutt/skills/blob/main/skills/ship-text/references/reporting-experiments.md). The data always names a source: a backlog never writes "judgment call" there. A design decision with long reasoning still gets its own decision record, and its line here links to it. A row parked by a Deferred line names it in its Next step (see [On hold](#on-hold-section-optional)).

A trigger has come due when a date in the `Revisit:` or `Reopens:` text is here, or a row it names is archived. `check_all_backlogs.py --due` finds those lines, and a trigger written as a date or a row ID is the only kind it can judge. Look at the decision again at that sync, then give the line a new trigger, or write `closed, <what came of it>` after `Revisit:` or `Reopens:`.

## Pick your path

| The repository | It tracks work today in | Path | What stays out of the files |
|---|---|---|---|
| New | Nothing | [A. New project](#a-new-project) | Nothing yet. Write every row to the public bar from the first commit |
| Existing | Nothing, or loose notes (a TODO file, an old backlog file, a roadmap with status in it) | [B. Existing project](#b-existing-project) | Notes that name private things, and the notes about the move itself |
| Existing | A hosted tracker | [B. Existing project](#b-existing-project) | Items that can't meet the public bar stay in the tracker. So do unfixed security findings |
| Private, and will go public later | Any of the above | A or B, then [the split before going public](#the-split-before-going-public) | The going-public checklist and the move notes, before the switch |
| Private, and will never go public | Any of the above | A or B. The files still meet the public bar, so the repo never needs cleaning if plans change | Nothing extra |

These rules hold on every path:

- **Forward work is public, and how you got here is private.** The backlog holds what the project will do next. The record of moving items in, the going-public checklist and anything that names a private repo or person stay outside the repository.
- **If your own written rules name a different tracker for this repo, change that rule first,** or write a named exception for this repo. Don't run two trackers that both claim to be the source of truth.
- **A split backlog is read from both homes.** When public work lives in the repo and private work stays in a hosted tracker, every reader reads both: the steps a new session takes to find its next item (the orient steps), a scheduled job that reports blocked work, and any status check. An either/or rule such as "read the in-repo file, else the tracker" silently skips the private half. The Check tests that a private item is still found.
- **A split backlog has one tie-break.** It can show two single next actions: the top in-repo row and an Urgent item in the hosted tracker. An Urgent in the tracker (private or security work) outranks the in-repo top row. Write this in the orient rule.
- **Moving an existing repo in-repo changes every place that reads the backlog, not just one policy line.** Update the orient steps, the scheduled jobs and any rule that says to look in the old tracker, or a session that follows the rules will never open the in-repo files. Search your written rules for each of those places and change them in the same step.

## Steps for every path

`<kit>` on this page is the path to the folder this page is in, such as `skills/backlogs`. If you copied the script into your repo, use your copy's path in place of `<kit>/scripts/check_backlog.py`. On a Mac or a Linux system with no `python` command, use `python3` instead.

Do these in one pull request, the setup PR, titled `chore(backlog): set up the backlog`. Its body says `Closes: none, backlog setup`, because the files don't exist on `main` yet and the PR finishes no row. The seeding PR (path A step 2, path B step 4) carries `Closes: <PREFIX>-1`, the ID of the first row, "Start the backlog". The setup PR and the seeding PR are the two stated exceptions to the one-writer rule (only the maintainer's backlog-sync PRs, titled `chore(backlog):`, edit the backlog files): they create or fill the three files, and every later change goes through the backlog step.

1. **Choose the file name and the prefix.**
   - The name is the project name as it appears in the repo URL, so the files are `<project>-backlog.md`, `<project>-archive.md` and `<project>-notes.md`.
   - The prefix is two or three capital letters. Check it is free in the tree and in issue and PR text (`gh search issues` and `gh search prs` for the prefix, or without `gh`, the search box on the repo's Issues and Pull requests pages). The tree check: `git grep -nE '\b<PREFIX>-[0-9]+' $(git for-each-ref --format='%(refname)' refs/remotes)` must print nothing. Requirement IDs, decision record numbers and words like `SHA-256` count as taken.
   - Never reuse the prefix of a private tracker, and never borrow a real prefix for an example ID. Use `<PREFIX>-12` in examples.
2. **Copy the three templates** from [assets/](assets/). Replace `<project>`, `<PREFIX>`, its lowercase form `<prefix>`, `<owner>` and `<repo>`, and `<sha>` in the rules block's source line with the kit commit you copied from (see [The kit's version](#the-kits-version)). In the row below, replace `<kit>/scripts/check_backlog.py` with the script's path in your repo. Keep the `<!-- backlog-format: 4 -->` line at the top of each file. The check script fails without it (see [Format versions](#format-versions)). Delete the placeholder rows (the empty "Nothing in progress" and "Nothing blocked" rows) once a real row sits in the table. If the repo doesn't tag releases, delete the `Releases:` link and the archive's Release column (its header cell, separator cell and sample cell). Fill in the Overview comment as a real section, or delete it. Set `Next ID: <PREFIX>-2` and add one row to Ready to build. It starts there, not in In progress, because In progress mirrors open PRs that carry a `Closes:` line, and the setup PR closes nothing. The seeding PR carries `Closes: <PREFIX>-1`, so the first backlog step moves the row to In progress while that PR is open:

   | # | Item | Who | Description | Next step | Done when |
   |---|---|---|---|---|---|
   | <PREFIX>-1 | Start the backlog | agent | The three files, `<project>-backlog.md` and its two siblings, seeded with the open work. | Merge the seeding PR once the check passes on its branch | On the seeding PR's branch, `python <kit>/scripts/check_backlog.py <project> <PREFIX>` exits 0 |

3. **Register the files with the repo's own rules, by searching, not from a fixed list.** A new root doc often has to join several lists. Grep every test and config file for where an existing root doc such as `README.md` or `CHANGELOG.md` is named, and for the directory and glob the new files fall under. Add the new files in each place that turns up. Typical places: a docs index or a test that classifies every Markdown file; a package include list (if a shipped doc links to the backlog, ship the backlog too or use an absolute URL); a mutation tool's copy list; workflow path filters; link, spell and prose checkers; line-ending rules. Add the new prefix to the repo's allowed public ticket-ID prefixes, since its ID scanner may flag it. In your own new tests, avoid test constants that end in digits (such as a name like `ROW2`). Also avoid made-up IDs that look like ticket IDs. Never change directory inside a test: run the script as a subprocess with its own working directory, and decode its output explicitly as UTF-8. A failing full test run after the first edit is the fastest way to find each list you missed. Then run the full test suite before opening the PR.
4. **Write the PR format where every contributor reads it.**
   - In `AGENTS.md` and `CONTRIBUTING.md`: the `Closes:` line from the [README](README.md#commit-and-pr-format), and one sentence saying that only the maintainer's backlog-sync PRs (titled `chore(backlog):`) edit the three files, so a contributor's PR never does, whatever its title.
   - In the PR template: a last line `Closes: none, no backlog item` with a comment saying to replace it with the item's ID, or leave it for the maintainer to set at merge.
   - The `Closes:` trailer goes in the PR body and must survive into the squash commit body on `main`. Take its place from the repo's own PR template and release-note rules: if the repo has a release-note block or opt-out trailer, put `Closes:` after it, and list all trailers together in one fixed order.
5. **Write the backlog step down** in `AGENTS.md`, so any agent can run it cold. A repo's backlog files point at its own "How this file works" rules block, which already carries the rules. The checker's upgrade message is self-contained: it lists every step and names no repo, URL or path. The steps:
   1. Start from fresh `main`: `git fetch origin` and branch from `origin/main`.
   2. Open at most one sync PR per repo per day, so one review covers the day's merges. Find the last sync: the newest commit titled `chore(backlog): sync to <hash>`. If that sync's commit date in UTC is today, stop here: the next day's sync takes the later merges. If there is none yet, this is the first sync: start from the setup PR's commit. List the PRs merged since that hash, or since the setup PR's commit on the first sync, and read each one's `Closes:` line from its squash commit body.
   3. Move each closed row to the top of the archive, with the PR number and the full commit hash. For each feature whose Done when is met, and every one of its rows is closed or moved to another feature, name the PR or check that shows it in the PR's "Features for review" list. In the same PR, write its line under `## Features done` in the notes file and remove its row from the Features table (see Features section above). Drop each archived row's ID from its feature's Rows cell. A PR with no `Closes:` line at all is a finding: report it in the sync PR body. If a PR closes a row and also edits the board, its archive row cites "the commit that adds this row", and the next sync replaces that with the full hash. If the PR that opened a row never merged, the archive row cites the PR that replaced it, and that sync PR says `Closes: none, <reason>`.
   4. If a tag now contains a row's commit (`git merge-base --is-ancestor <commit> <tag>`), add the archive's optional Release column if it has none yet, then set the row's Release cell to that version's CHANGELOG heading.
   5. Mirror In progress from our own open PRs: read `gh pr list --state open --json number,body,author` and match each of our PRs to a row by its `Closes:` line, with a script. Without `gh`, open each of our open PRs on its page and read that line. Our PRs are the ones whose author is a maintainer named in the repo's `AGENTS.md`; a bot is ours only if it is named there too. Don't rely on GitHub's search to match an ID exactly. A row whose ID that line names moves to In progress. A row in In progress that none of our open PRs claims moves back to Ready to build. Outside PRs are never matched: they stay off the board while open. When one merges, the maintainer adds `Closes: <ID>` to the squash message, and the next sync archives the row and credits the @handle.
   6. Apply each `Next rows:` comment that a maintainer named in `AGENTS.md` posted on any merged PR after the commit the last sync names, unless an earlier sync already applied it (see [After each finished item](#after-each-finished-item)). List the ones applied in the sync PR body, so the next sync can tell. Turn accepted issues into rows. Each new row takes the `Next ID`, and the same commit raises `Next ID`. With a Features table, add each new or split row's ID to exactly one feature's Rows cell. Never move a row into or out of On hold on your own: see [On hold](#on-hold-section-optional).
   7. Check each claim about third-party source code the way the seed step does: by opening the file at the cited version, not from memory or a summary. Then run the Check at the end of this page, and the repo's public-readiness scan on the three files. If the repo uses `check_all_backlogs.py`, run it here with `--merged --due`. With `--merged` it also reads the commits on the main branch from git and fails on a row that is still open though a commit's `Closes:` line names it. If the row has to stay open, name that PR in the row as `#N` and say what is left. With `--due` it fails on a decision line whose trigger has come due (see [Decisions in the notes file](#decisions-in-the-notes-file)). Use both options in this step only, not in CI: between a merge and the next sync a merged row is rightly still open, and a date can pass on any day.
   8. Open the sync PR, titled `chore(backlog): sync to <short hash of main>`, with `Closes: none, backlog sync` and any release-note opt-out the repo uses. If the sync adds, changes, reorders or finishes a feature, the body starts with a short "Features for review" list: each feature, what changed and why. Only one sync PR is open at a time. If the sync copies a newer kit, its body names the kit commit `<sha>` from the rules block's source line, and says that the `RULES_SHA256` and `CHECKER_SHA256` lines of the repo's `check_backlog.py` equal the same two lines in `git show <sha>:skills/backlogs/scripts/check_backlog.py`. The kit sha goes in the PR body and in the source line, never in the squash commit message on `main`.
6. **Add the Check to the repo's gate**, the same place its other checks run, so a broken table fails before merge. A repo with more than one project backlog uses `check_all_backlogs.py` there, one line for every backlog, as in [A repo with many projects](#a-repo-with-many-projects). In a public repo, CI and committed hooks run the check without private patterns (the built-in tracker-host check still runs). Pass the private patterns only from outside the repo, in the backlog step on a maintainer's machine: `--private-file PATH`, the `CHECK_BACKLOG_PRIVATE_FILE` variable, or both, with each file kept outside the repo. Every file named is read, so the variable and the flag never switch each other off. A private file that holds no `id:` or `host:` line (empty, or only comments) is an error, exit 2, so the gate never passes while checking nothing. An empty `CHECK_BACKLOG_PRIVATE_FILE` is exit 2 too, so a secret that failed to load never turns the check off. Each entry is `id:REGEX` or `host:HOST` with no space before or after its kind or value, and each value takes the form in the table under [Check](#check). A file with Windows line endings is fine. `--help` lists every option, so it shows whether a copied script is new enough. Never write a private pattern into the repo's CI, hooks or docs: that itself leaks it. When a repo copies the kit's script, name the kit version in the PR body and in the rules block's source line, never in the squash commit message on main. Two things to look at first: if a test compares the CI commands with the local hooks, add the CI step and the matching local hook in one commit, identical to each other; and if the script sits outside the coverage and mutation gates' scope, say so in the PR and run a mutation pass by hand. If the package build leaves `scripts/` out, tests that load the script should skip when the tree is an unpacked package. If the repo lints `scripts/`, the kit's script is already clean under ruff's E, B, F, SIM, UP and I rules, and `ruff format --check`, all at 100 columns, so a repo with those settings can paste it in unchanged. A repo with other rules may need to adjust it.
7. **If a scheduled job alerts you to blocked work, add this repo to its sources.** This can run first: a repo with no backlog file yet is skipped.
8. **Resolve a review thread only after its fix is pushed.** Applies to the setup PR, the seeding PR and every backlog PR. Push the fix first, then reply on the thread naming the commit, then resolve it. A reply that only explains, sent before the push, is not a reason to resolve.
9. **Run the resume test** below on the seeded backlog before opening the seeding PR, and fix each gap it finds.

On Windows, put long text in a script file rather than a heredoc, and force UTF-8 on `gh` output. Run each git command in its own call, never chained with `&&` or `;`, so a failure is not hidden behind the next command. Start the full local gate as a background job that writes to an output file, and read that file: the file is the check, not the job's silence.

Then follow path A or B.

### The resume test

Hand a cold reader only the backlog's three files and the repo, with no chat and no memory of the work, and ask them to start the top row: the top In progress row, or the top Ready to build row when nothing is in progress. The test fails on any of six gaps:

1. The row has no PR or place: an In progress row names no PR, or a Ready to build row names no PR, path or link to start from.
2. Its Done when cannot pass before the merge, such as "the PR is merged", so the work can never show it is done.
3. Its Next step is an action, not a condition: "merge it", where "merge #12 once the review is clean" says when.
4. It leans on an undefined term: one the files never explain, with no Overview to say what the project is.
5. The board is stale: rows for merged PRs are still open, because no backlog step ran after the merges.
6. Held work is not marked as held: a row parked by choice sits in Ready to build instead of On hold, so the reader starts work nobody wants now.

The script checks gaps 1 and 3 on the top rows: the top In progress row needs a PR (`PR #12`, a `/pull/12` link or a bare `#12`) in its Description or Next step, and a Next step holding `Waiting on:`, once, when, if, until or after; the top Ready to build row needs a PR, a path or a link in some cell. A path is a file name with an extension, a `./` or `../` prefix, or a backticked path with a slash; a slash in prose such as "and/or" does not count. The rest is manual.

This test is the bar, and the script is only a floor: a backlog can pass the script and still fail here. Whether each term is defined is checked by a person.

## A. New project

1. Merge the setup PR.
2. Seed the backlog in one backlog PR from `main`, titled `chore(backlog): seed`. Turn the design doc, plan or README's roadmap into rows: each defined item with a check anyone can run goes in Ready to build, in the order to build it. Anything without a check goes in Needs definition. Items that wait on someone go in Blocked with today's date in Since. A row that reads "blocked, then only if X" is a decision, not a wait: it goes in Needs definition with Who set to the person who decides. Before any wording pass, check every figure and claim in each seeded row, and in each line of the notes file, against the source it cites, and never describe an open PR as landed. A claim about third-party source code cites the file and line at a named version or tag (for example `src/lib.rs:118` at 2.6.1), and is checked by opening that file, not from memory or a summary. Facts the seed step never checked produced about half the findings in one pilot's first sync. The seeding PR says `Closes: <PREFIX>-1`.
3. Remove status from other docs. A roadmap or README keeps its plan and its reasons, and links to the backlog for what is next.
4. Run the Check.

## B. Existing project

### 1. Read every source

Work hides in more than one place. Read all of these, and write the list down outside the repository, in the move notes:

| Source | What to read |
|---|---|
| The old tracker or notes | Every open item, with its title, body, check, priority, labels and links |
| Open pull requests | Ours become In progress rows, matched by their `Closes:` line. An outside PR is not a row and never edits one: it stays in the PR list. Record its linked issue, so the issue's row (or a new row for the accepted issue) is reviewed against that PR before it is started. Contributor PRs may be stale and may conflict with `main`; that is for the review, not the board |
| Open issues | Each accepted issue becomes a row that cites the issue number. Close declined ones with a reason |
| Live repository settings | A change made on a settings page may never have been written down. Compare branch protection, security settings and the repo page with what the docs say. If a settings-as-code script exists, compare the live settings with it before writing any settings rows. Run its read-only check from a copy of `origin/main`, because a stale checkout can differ. A clean check proves only the settings the script lists, so list what it does not read (rulesets, vulnerability reporting and environment bypass were missed in one pilot) and give that gap its own row |
| The private findings sink, if there is one | Read it, but move nothing from it. Findings stay in their sink, and a backlog row may only mention an overlapping finding. Record the sink's project name and any per-repo label in the settings file of the tool that reviews the repo's pull requests, and read them from there. Unfixed security findings stay private |

Fetch each issue's full body and its comments one at a time; a list view truncates bodies and leaves comments out. Budget about two calls per issue. When you count items in a tracker, stop only when there is no next page, never at a fixed number, since page sizes differ between tools and a capped first page undercounts. Filter after paging, not before: a capped page fetched across a wider scope (a whole team) and filtered to the project afterwards loses items. Then check your total against the tracker's own count. A first page alone undercounted open items in one pilot.

### 2. Sort each item into one of four piles

Check each item against `main` (the tree, the decision index) and the live repository settings before you sort it. A sort by title alone got 8 of 53 items wrong in one pilot, because the work had already shipped as a decision record, a file or a setting. Judge done-ness by the item's intent, not by whether its old Check passes: old Checks go stale (renamed targets, outdated spec versions), so flag the ones that need rewriting. Check a multi-part issue part by part, and search merged PRs by the issue number: a PR that only refers to an issue leaves the rest of it open. Read the comments for open decisions before you map labels: an item with an unresolved question goes to Needs definition, whatever its label says.

| Pile | Test | Where it goes |
|---|---|---|
| Public row | A stranger could read it, and it describes work they can see | A row in the backlog |
| Stays private | It names a private repo, a person who isn't on the project by @handle, an account detail, an unfixed security issue, or a personal task such as outreach or job search | Stays where it is, marked "Kept private" |
| Done already | The work shipped. Check the commit or the setting | Not copied. The old tracker records it |
| Dropped | Out of date, a duplicate, or no longer wanted | Closed in the old tracker with a reason |

A row is rewritten, not copied. Its Item and Description are new text written to the public bar. Every number in a public row must be found in the repo or in the cited source. Re-run any command a row describes and quote its current output, not the old one. A private ID never appears in the repository, in a PR or in a commit message. Neither does a pointer to a private item, even an unnamed one such as "see the related private ticket": the row must make sense without it, and the private item stays private. An item that is already done gets no row and no ID. If its result is worth keeping, it gets one line in the notes file with a public-safe pointer (the commit, the decision record or the setting). Write that text once, in the mapping, so nobody has to turn a hint into text later. The check script treats IDs and hosts as the gate: a match for a `--private-id` pattern, or a URL on a hosted-tracker host, fails it. A phrase such as "see the private ticket" only prints a `check:` note, which is a prompt for a person or an agent to look at that row. It never changes the exit code.

### 3. Map the fields

When the rows are drafted, run the private-terms scan and a company-name check on them. Cite a paper by its title and arXiv ID only. Describe another project's issue in words, never as a bare `#N`, which would link to an issue in this repo. Source bodies carry company names in paper citations, and also local paths, commit IDs and private repo names.


| Old field | Backlog |
|---|---|
| Title | Item, rewritten |
| Body | A Description of at most two sentences ([the row bar](#the-row-bar)). The body itself is not copied |
| A runnable check | Done when. With none, the row goes in Needs definition |
| Priority | Row order only. Highest first, ties by created date, oldest first. There is no priority column |
| Estimate | Dropped. Row order and Who already carry what it would inform |
| Blocked, waiting on a person | Blocked, with Since set to the date it started waiting, if known, else today |
| Needs the maintainer to act now (a reserved action such as a secret value, or a decision that blocks ready work and that data cannot settle) | Who `maintainer` |
| Parked by the maintainer until they say go | [On hold](#on-hold-section-optional), with Since set to the date it was parked |
| Anything an agent may pick up | Who `agent` |
| A parent item with children (an epic) | Folds into its children: one row per child. The parent's goal goes in the children's Description |
| A record of shipped work, or a note of measured results | The notes file, not a row |
| Assignee, cycle, type label | Dropped. The commit type carries the kind of change |

### 4. Seed and count

1. Merge the setup PR.
2. Before any wording pass, check every figure and claim in each seeded row, and in each line of the notes file, against the source it cites, and never describe an open PR as landed. A claim about third-party source code cites the file and line at a named version or tag (for example `src/lib.rs:118` at 2.6.1), and is checked by opening that file, not from memory or a summary. Facts the seed step never checked produced about half the findings in one pilot's first sync. Then open the seeding PR from `main`, titled `chore(backlog): seed`, a backlog PR that adds every public row. It says `Closes: <PREFIX>-1`.
3. Count. Define the count base first (tracker items only, or tracker items plus GitHub issues and PRs) and how folded items count. Public rows plus items kept private plus done plus dropped must equal the items read in step 1. Put the four numbers in the PR body. Write the item-by-item mapping in the move notes, not in the PR.
4. After the seeding PR merges (the new IDs don't exist on `main` before that), write to the old tracker. State each comment string once, here, and let the mapping carry only the new IDs: `Moved to <repo> as <PREFIX>-7` for a moved item, `Folded into <repo> as <PREFIX>-7, <PREFIX>-8` for an epic folded into its children, `Kept private` for a private one, and the done or dropped pointer text from the mapping for the rest. Comment on every item read, not only the moved ones. Then close each moved, done and dropped item. Close rather than delete, so the old record stays readable. Leave kept-private items open.
5. Independent tracker writes can go out as one parallel batch: all the comments first, then all the state changes.
6. Read each write back. A write counts as read back only when its response returns the stored object (the comment text, the new state). A response that says only "ok" does not count: fetch the item. End every batch with one project-level list of what is still open (paged to its end, as in step 1) and compare it with the expected set, the kept-private items plus anything not yet moved. Any difference is an unfinished write.

### 5. Optionally, set a measure

If you want to judge the move, write down a measure and an end date in the move notes before the seeding PR merges. Useful signals: no feature PR edited the three files; no merge conflict on them; every `Closes:` line on `main` was archived within 7 days; at least one release filled its rows' Release cells; no private ID or private name reached the files or a PR. A way back to the old tracker is optional and up to the project.

## Quick backlog for a single sitting

Use [assets/quick-backlog.md](assets/quick-backlog.md). It is one short file, with no IDs, no format marker and no archive.

Applies when: one person and one AI work a bounded problem in one sitting, such as a spike or a timed exercise.

Skip when: the work spans days, sessions or repos. Then use the full three-file backlog.

The checker does not apply to it. The file is a template, so `skills-notes.md` lists it under Backlog templates. When you copy it into a project, name it something that does not end in `-backlog.md`, such as `board.md`. The checker then ignores it. Delete it when the sitting ends.

Running out of time:

- Unfinished features stay on the board as next steps.
- A cheap hardening row may move up early.
- Near the end, finish and check the current row and start nothing new.

A habit that helps: open by restating the goal and your assumptions. Read and explain each change the AI makes. Close with three lines: done, verified, next.

## The split before going public

A private repo that will go public often has a going-public checklist and a pile of move notes. Both describe work a public reader can't see, and the checklist names exactly what a scan found. Before the visibility switch:

1. Move the going-public checklist and the move notes to a private place outside the repository.
2. Archive the finished move and going-public rows with neutral wording. A row that would only make sense with the private notes is archived too, with a neutral Item and reason, because its ID stays taken.
3. Keep only forward work in the open tables.
4. Run the repo's full-history public-readiness scan. If history is kept, the old checklist stays in history, so the history decision has to accept it, or the checklist never enters the repo in the first place. Keeping it out from the start is the cheaper choice.

## A repo with many projects

Some repos hold several projects that each have their own work, such as a repo of tools or skills. Give each project its own backlog, and keep one thin backlog at the root. `scripts/check_all_backlogs.py` checks them all in one run. This repo is the worked example: [skills-backlog.md](../../skills-backlog.md) is the root, and each skill keeps its own.

- **A thin root backlog.** It holds only repo-wide work: packaging, the gate, the README and rules every project follows. Its Links list links each project's backlog, so a reader can find them from the root.
- **A backlog per project.** A project gets its three files on its first real row, not before. Until then it has no backlog files, and once it has them they stay even when every row is archived. They sit in the project's own folder, `<folder>/<project>-backlog.md`, `-archive.md` and `-notes.md`, and each project has its own prefix. Pick a prefix that is free in the tree and in issue and PR text. A prefix belongs to one project only. A change inside one project's folder belongs to that project's backlog, and a change to the root files or across projects belongs to the root backlog.
- **One prefix registry.** The root project's notes file, `<root>-notes.md`, holds a `## Prefix registry` section with one table, with the columns `Project | Prefix | Backlog`. There is one row per backlog, including the root's own. The Backlog cell is one link whose text and target are the same repo-relative path, with `/` separators, and the file is named `<Project>-backlog.md`. Add the row in the same PR that adds the project's first row.

  ```markdown
  | Project | Prefix | Backlog |
  |---|---|---|
  | repo | RP | [repo-backlog.md](repo-backlog.md) |
  | tool | TL | [tools/tool/tool-backlog.md](tools/tool/tool-backlog.md) |
  ```

- **Templates are listed apart.** A file a kit ships that is named like a backlog but is a template goes under an `assets/` folder, and in a separate `## Backlog templates` section of the same notes file. That section has one table with one column, `Template`, and the same link form. A template is never a registry row, and the script rejects a template path outside `assets/`. A real board listed there is not caught by the script, so catch it in review.
- **One gate.** Put one line in the repo's gate, `python <kit>/scripts/check_all_backlogs.py <root-project> [root]`, and never one `check_backlog.py` line per project: a new project would then slip past the gate until someone remembered to add its line. Everything after `--` goes to every `check_backlog.py` run, so `-- --private-file PATH` works as in [step 6](#steps-for-every-path). The script exits 0 when clean, 1 on a finding and 2 on an error, and it fails on:
  - a missing, misshapen or duplicated registry section or table, wrong columns, a table with no separator row or no rows, a row with the wrong number of cells, or an indented table line;
  - a Backlog cell that is not one link with the same text and target, a path that is not a plain repo-relative path with `/` separators, or a file not named `<Project>-backlog.md`;
  - a project name that is not valid, or a prefix that is not two or three capital letters;
  - a project, prefix, backlog or template that appears twice, and a path listed both as a backlog and as a template;
  - no registry row for the root project;
  - a template outside an `assets/` folder;
  - any file under the root whose name ends in `-backlog.md` (in any case) that is in neither the registry nor the templates list, and any listed file that does not exist. In a `.claude` or `.agents` folder, where an AI tool keeps copied skills, an unlisted one gets a note instead;
  - any finding from `check_backlog.py` in any registered backlog, run with that row's project and prefix.

  Exit 2 means a missing notes file, `check_backlog.py` or root folder, a notes file that is not UTF-8, a bad argument, or any `check_backlog.py` run that itself exits 2. A missing registry is a finding, never a skip.
- **One `Closes:` line.** A PR that finishes rows in several backlogs names every ID on one line, such as `Closes: SK-99, ST-99`. Because each prefix belongs to one project, each ID says which backlog it is in.
- **Moving rows out of an existing board.** When a row moves from one backlog to another, it gets a new ID with the new prefix, and the work is still open.
  1. Add the row to the new backlog with its new ID, and cite the old ID in its text if that helps a reader.
  2. Archive the old ID as a stub in the old backlog's archive, pointing to the new ID. The check needs every ID up to the highest to be in that backlog or its archive, so a moved ID can't simply be deleted.
  3. Record the mapping in the root notes, in a table of old ID, new ID and backlog, so a link to an old ID can still be followed.
  4. Where a moved row had a `Blocks` or `Blocked by` link to a row that now sits in another backlog, drop the link and say it in prose, such as "waits for ST-3 in the ship-text backlog". The check reads those links within one file only, so a link across two backlogs would fail as a row that is not open.

## The row bar

- A Description is at most two sentences: what the item is and why it matters. The detail lives in the linked issue or decision record, or in the notes file when the row has neither, never in the row. The strict two-sentence rule is a written rule, checked in the audit. The script flags only a Description that is both longer than 200 characters and counts three or more sentences. It counts a full stop as a sentence end only after a word of three or more letters that is not a known abbreviation (titles, months, weekdays, reference words).
- A Description may not promise more than its Done when checks. Split the rest into rows of their own, and name them. Otherwise the row can close with part of its promise undone, and nobody can say whether it was finished. No script can compare the two, so this is an audit item.
- A Next step names the condition to check, not a snapshot of today. Write "update the branch if it conflicts with main", not "it is behind main": the first stays true when `main` moves, the second goes stale the next day. No script can tell the two apart, so this is an audit item (below); the script only checks that the top In progress row's Next step holds a condition word, as in [the resume test](#the-resume-test).

## Audit an existing backlog

Run this when you inherit a backlog or suspect one has drifted. Items marked script are checked by `scripts/check_backlog.py`. The rest are manual.

1. Every cited commit hash exists, and its date matches `git log`. Manual.
2. Every one of our own open PRs (a maintainer-authored PR carrying a Closes: line) appears in In progress, and every In progress row's PR exists. An outside PR appears in no row. Every branch on origin appears in some row or is a known working branch: one with an open PR, or one that a Decision line in the notes file names. Report a merged branch that is still on origin, and give it no row. Manual.
3. Every ID in the sequence is in exactly one of the backlog or the archive. Script.
4. The `Next ID` lines (at the top, and at the bottom if there is one) agree with each other and are exactly one above the highest ID, so no ID is skipped. A line that starts `Next ID` but is not exactly `Next ID: <PREFIX>-<number>` is a finding, so a typo never hides a stale value. Script.
5. A Next step that names a design-doc section or a decision ID points to one that exists on `main`, or on the branch the row names. Manual.
6. Size and version claims match the file or the release page. Manual.
7. No links to a private tracker or a private repo, and no pointer to a private item, named or unnamed. A private sibling repo counts. Script, in part. The gate is IDs and hosts: any text that matches a `--private-id` pattern you pass, and any URL on a built-in hosted-tracker host (Linear, Jira, Asana, Shortcut, ClickUp, Monday, Trello, Notion) or on a `--private-host` you add, fails the check, unless `--allow-host` exempts a public page on that host. The whole file is scanned, HTML comments included, because the raw file is public. A phrase such as "see the private ticket" or "tracked in a private finding" (across line breaks and hyphens too) only prints a `check:` note and never changes the exit code: read each note and decide whether the row stands on its own. The public-readiness scan covers the patterns you give it. Manual otherwise. The check's `--private-file PATH` and the `CHECK_BACKLOG_PRIVATE_FILE` variable each read more `id:REGEX` and `host:HOST` lines from a file outside the repository, and a finding names its source and the file line, never the path or the pattern: `CHECK_BACKLOG_PRIVATE_FILE line 3`, or `--private-file #2 line 3` for the second flag in argument order. A load error is labelled the same way.
8. Links between open rows are written `Blocks <PREFIX>-3, <PREFIX>-4` or `Blocked by <PREFIX>-2`, exactly so: capital B, a comma-separated list, and the clause ends its cell, its sentence or its brackets. Every link goes both ways (a `Blocks X` on A needs `Blocked by A` on X, and the reverse), and every ID it names is an open row. A link-like word followed by an ID in any other spelling, such as lowercase, a colon, "and", `Blocked-by`, `Blocked on` or `Depends on`, is a finding. The word alone, as in "code blocks", is plain prose. Script.
9. Every section's columns match the template's, in its order (Blocked and On hold add Since), with a separator row under the header and the header's number of cells in every row. Columns are read by header name, so a short row is a finding, never a read of the wrong column. Every active row (In progress, Blocked, Ready to build) has a Done when, and every Blocked row a Since date. Every row has a valid ID with ASCII digits, except the template's two placeholder rows, which stay in their own sections, have the full row of cells and are deleted once a real row joins them. Every archive row's ID carries its anchor, `<a id="<prefix>-12"></a>`; a backlog row may carry one, and then it must match too. Each required section appears once with one table, and a table anywhere else is a finding. The archive has exactly one table, with the template's header (Release is optional), and every archive row a Closed date. Every table line starts with `|`: a table without leading pipes, an HTML `<table>`, an indented table line, a line that runs on from a table without a blank line, and a code fence are findings, as are empty files. Script.
10. No HTML comment holds a table row unless it opens with `<!-- sample`, and none touches a table, since a stray `<!--` closed by a later `-->` hides the rows between them. A sample row set apart only by blank lines could look the same as a hidden real row, so the marker makes it explicit. The marker must sit on the comment's opening line, after at most spaces or tabs. Older sample comments that open a plain `<!--` and put "Sample" on the next line must be changed to open `<!-- sample`. A comment that never closes is a finding. `<!--` inside a code span is not a comment, and `<!-->` closes itself, as Markdown renders them. Script.
11. Every Description is at most two sentences. Script (the script checks the conservative form: it flags only a row that is both over 200 characters and three or more sentences, so it may miss a short row of three sentences but never flags a row of two or fewer).
12. Every Next step names a condition to check, not a snapshot of today ("update the branch if it conflicts", not "it is behind main"). Script, for the top In progress row's condition word (see item 25). Manual otherwise.
13. Each of the three files has exactly one `<!-- backlog-format: N -->` line in its first five lines, and N is a version the script supports. A leading `---` frontmatter block is skipped, and the five lines count from the line after its closing `---`; a block that does not close within 40 lines is a finding, and a marker inside the block does not count. Script.
14. No In progress Item cell cites a PR. Script. It matches `PR` or `PRs` or `pull request(s)` in any case, then an optional `#`, colon, space or hyphen and a number (`PR #4`, `pr#4`, `PR 4`, `PR: #4`, `PRs #4, #5`), and any `/pull/N` link. A bare `#41` or `pull 4 levers` is clean. The PR goes in the Description or Next step, where item 25 looks for it.
15. No row sits in Blocked that reads "blocked, then only if X": that is a decision, not a wait, so it belongs in Needs definition with Who set to the person who decides. Manual.
16. A row set to `maintainer` only for a policy decision that `AGENTS.md` or a decision record already settles is set back to `agent`. Manual.
17. Each claim about third-party source code cites the file and line at a named version, and the cited file shows it. Manual.
18. If a `## Features` section is present, it sits after the `Next ID` line and before In progress, holds one table with the columns `Feature`, `Outcome`, `Done when` and `Rows`, and has at least one row. Every cell is filled in, every listed ID has the backlog's prefix and is an open row (an archived ID is a finding), no ID is listed twice, and no feature name repeats. Every open row, in any section, is listed under exactly one feature. A table with no rows is one finding, not one per open row. A missing section passes. Whether an Outcome names who notices it and a Done when is runnable is manual. Script.
19. Ready to build rows follow the Features table's order, apart from linked dependencies (Blocks and Blocked by). A row may sit above a row of a higher feature when it blocks a row of that feature or a higher one, or when the other row waits on a row that is not above the first one in Ready to build. A row in any other section, such as Blocked or In progress, counts as not above. Links through other rows count. Script.
20. If an `## On hold` section is present, it sits after Needs definition and holds one table with the Blocked columns. Every cell is filled in, Who is `maintainer` (or `agent` when the Next step says `Deferred line of <date>` and the notes file has a line `<date>. Deferred: <what>. Reopens: <trigger>`), Since is a valid date, and Next step starts `Ready: ` or `Needs definition: ` followed by text. A `Ready:` row's Done when does not start `Open:`. Its IDs count as open rows, so a held feature is not reported as all archived. No In progress or Ready to build row is `Blocked by` an On hold row. Script. A missing section passes.
21. No row in Blocked is parked by the maintainer's choice, and no row in On hold waits on a named person or event: the first belongs in On hold, the second in Blocked. No agent has picked up an On hold row. Manual.
22. Every decision row sits in Needs definition with Who `maintainer`, its Next step starts `Missing: `, and its Done when names a doc and a section. Manual.
23. Where the project decides before measuring, each plan PR merged before its first run started. Compare the plan PR's merge time with the run's start time. Manual.
24. If a `## Needs the maintainer` section is present, it sits after the `Next ID` line and above In progress, and every line is `- <ID>: <what the maintainer must do>` or the one line `- none`. Every listed ID is an open row whose Who is `maintainer`, no ID is listed twice, and every open row whose Who is `maintainer` is listed. A missing section passes, unless the backlog has an index line (`- <ID>: <text>`, with its own prefix) anywhere. `#` headings are read as Markdown renders them, so `## Needs the maintainer ##` and ` ## Needs the maintainer` count as the section. Whether each listed row needs the maintainer to act now (a reserved action, or a decision that blocks ready work and that data cannot settle), and not a row parked under a recorded Deferred line, a choice no data ranks, or a wording approval (all Who `agent`), is manual. Script, for the rest. Each maintainer row outside On hold starts its Next step `Ask: ` or `Missing: `, each index line copies its row's ask or its start, word for word, and no other row restates an ask instead of naming the maintainer row's ID. Script, as `check:` notes.
25. The top row passes [the resume test](#the-resume-test). Script, for its PR, place and condition word. Manual otherwise.
26. The rules block has one source line naming the kit commit it was copied from, and the block and the script each match the kit's sha256 or a declared Local edit (see [The kit's version](#the-kits-version)). Script.
27. The top rows still serve the project's purpose. Read the purpose in the backlog's Overview if it has one, else in the project's README, then compare it with the last 25 merges and the top five Ready to build rows. Look for four things: throw-away work, churn (the same thing changed again and again), polish placed ahead of a blocker, and a row that no longer fits. Cite a PR, a commit or a row for each finding. Manual. The short form, [after each finished item](#after-each-finished-item), runs more often.
28. No active row's (In progress, Blocked, Ready to build) Description promises more than its Done when checks. Split the rest into rows of their own. Manual.

Known limits of the script. Any first line of `---` opens a frontmatter block, so a Markdown rule on line 1 with another `---` before line 40 moves the marker window down to follow it. The PR-citation check reads the spellings in audit item 14 only: a PR named some other way, such as "the contributor's patch", passes. It checks shape, not content, and its sentence cap is built to miss rather than to over-flag. It flags only a row that is both long (over 200 characters) and multi-sentence, so a short row with three sentences passes, and the strict two-sentence rule is checked in the audit. A sentence that ends after a word of one or two letters ("it."), starts in lowercase, or is split by a line break is not counted, so some Descriptions over the cap pass. The resume-test check looks for a word, not a meaning: any `if` passes as a condition, and any `name.ext` or `a/b` passes as a place. It does not check that Item and Who hold real values (an empty cell passes), that a Done when is a check someone can run (it only needs a word), or that a Since date is in the past. It also checks structure written in good faith, not hostile input: a regex reader can't match a Markdown renderer exactly. It reads an escaped `\<!--`, or a `<!--` in an indented code block, as a comment; a backtick inside a comment that starts a line can confuse its code-span masking; it does not look inside `<pre>` blocks; it accepts a row that links to itself both ways; and it does not catch look-alike letters, such as a Cyrillic `е`, in a `Next ID` line. It reads a heading the CommonMark way (up to three spaces before the `#`s, a space or tab after them, and a closing run of `#` dropped), and a code fence in the backlog is itself a finding, so no heading or index line hides in one. A renamed `## Needs the maintainer` index that holds only `- none` is not caught, since `- none` is ordinary content elsewhere; it is caught as soon as it lists a row in the exact shape `- <ID>: <text>` at the start of a line. A row written another way under a renamed heading, such as `* <ID>: <text>`, an indented `- <ID>: <text>` or `- <ID>:<text>` with no space, is not caught, because those shapes are ordinary bullets elsewhere.

### After each finished item

When an item's PR merges, take a few minutes to check the next few rows: is each still needed, still the most useful, and in the right order? With a Features table, reorder rows only within a feature, since the maintainer sets the order of the features. If Ready to build has run short, name a row in Needs definition to work out next.

- **Why:** finished work can make a later row pointless or more urgent, and the audit runs only when a backlog is inherited or has drifted.
- **Where the result goes:** a comment on the merged PR that starts `Next rows:` and gives each change with its reason. If nothing changes, post nothing. The next sync PR makes the changes, since only a sync edits the rows. If step 6 of the backlog step in your `AGENTS.md` doesn't say to apply these comments, copy the first two sentences of step 6 in this guide there first.
- **When to skip it:** the board has no other open row, or the item was too small to change what comes next.

## Format versions

Each of the three files starts with one marker line, `<!-- backlog-format: 4 -->`. The number is a plain integer. The script holds the set of versions it supports and fails a missing marker, a malformed one, a second one, one past the first five lines and an unknown version. If a file starts with a `---` frontmatter block, the marker is looked for after it and the five-line window starts on the line after the closing `---`. Frontmatter that never closes within 40 lines is a finding. Accepting frontmatter made the script take more files, not fewer, so it was no format change.

- Version 1: the layout before this marker existed. An Effort column in every open table, and the "How this file works" rules block above the tables. Files in this layout have no marker, so the script reports it missing.
- Version 2: no Effort column, the rules block last with a link to it at the top, and a two-sentence cap on a Description. An outside PR held a row in In progress by its issue reference and a `PR #N` citation in the Item cell.
- Version 3: the script fails an In progress Item cell that cites `PR #N`. Outside PRs stay off the board. In progress holds only our own open PRs that carry `Closes: <PREFIX>-NN`. A contributor's PR never edits a row while it is open. At merge the maintainer's squash message adds the `Closes:` line, and the next sync archives the row and credits the @handle.
- No bump for the optional `## On hold` section. A file without it passed, so every version 3 file still passed and the version stayed 3. A backlog that has the section needs this version of the script or a later one, since an older copy reads its table as outside the open sections.
- No bump for the optional `## Features` section. A file without it passed, so every version 3 file still passed and the version stayed 3. The column was first named `Outcome a user notices` and is now `Outcome`. No repo on main used a Features table yet, so this is not a format bump. The script fails the old header and names the new one. Adding the section makes the script take more files, not fewer. A backlog that has the section needs this version of the script or a later one, since an older copy reads its table as outside the open sections.
- Version 4: with a Features table, every open row is listed under exactly one feature, and a Rows cell lists only open rows. The script fails a version 3 file and lists the upgrade steps. The optional Overview section, decision rows, the notes file's optional Decisions section and the optional Release column came with it. None of those changes what the script accepts.
- No bump for the optional `## Needs the maintainer` section. A version 4 file without it passes as before, with one exception: a file with no `## Needs the maintainer` section but with an index line anywhere, `- <ID>: <text>` with its own prefix at the start of a line, now fails. That line is an index entry under the wrong heading, not other content: no backlog on the standard had one when this landed. The same change reads `#` headings as Markdown renders them (up to three leading spaces, a tab after the `#`s, a closing run of `#`), so a heading written that way now counts as the section it shows, and no backlog on the standard had one written that way either. A file that already had a section by this exact name is now checked: it must hold only index lines or `- none`, so move any intro sentence above the heading or into a comment. The version stays 4. An older copy of the script does not read the section, so it checks nothing there. A backlog that uses the section needs this version of the script or a later one for the check to run.
- No bump for the resume-test check on the top rows. A version 4 file can now fail it: the top In progress row must name a PR (`PR #12`, a `/pull/12` link or a bare `#12`) in its Description or Next step, and its Next step must hold `Waiting on:`, once, when, if, until or after; the top Ready to build row must name a PR, a path or a link in some cell. Each finding names the row and what it lacks, and the fix is an edit to one or two cells with no change to the layout, so the version stays 4. A repo that copies this script fixes its top rows in the same PR.
- No bump for one home for each ask. A version 4 file passes as before: a maintainer row with no `Ask:` or `Missing:`, an index line that differs from its row's ask, and another row that waits on the maintainer without naming the maintainer row only print `check:` notes. A repo adopts the change at its next sync, when it copies the script and the rules block.
- No bump for the kit-version check. A version 4 file whose rules block has no source line, or differs from the kit's without a Local edit line, now fails this script. The fix is a source line and at most two Local edit lines, with no change to the layout, so the version stays 4. A repo adopts it when it next copies the script, as in [The kit's version](#the-kits-version).
- No bump for the Ready to build order check. A version 4 file with a Features table can now fail it. Each finding names the row and where to move it, and the fix is to move the row or add a link, with no change to the layout, so the version stays 4. A repo fixes its order when it copies this script.

The rule: bump the version only for a change that makes an old file fail the script. A wording change to the rules block, such as the Who bullet, needs no bump; a repo that already adopted the kit copies the new bullet into its own rules block by hand.

A repo follows the kit by copying the rules block verbatim, except the prefix, at a named kit commit. Repo-specific rules go under their own heading. Repos stay standalone, so they copy the block rather than link to it.

### The kit's version

The rules block names the kit commit it was copied from, in one source line: `Rules block from kphutt/skills backlogs at <sha>.`, with the commit as 7 to 40 lowercase hex characters. Take the newest kit commit that changed `scripts/check_backlog.py`, and copy the rules block and the script from that same commit. A change to the template's rules block always changes the script too, since the script holds the block's hash. The line says where the copy came from; the script checks what it holds, by content, the way a `go.sum` file pins a module by hash rather than by tag. A commit can't hold its own hash, so the line names the commit copied from, never the commit that adds the copy.

The script holds two kinds of sha256. `RULES_SHA256` is the hash of the template's rules block, read from its heading to the next heading of any level, with blank lines left out, and any line that renders, with its comments removed, as the source line, a Local edit line or a `Next ID` line left out too, trailing spaces dropped, and the repo's prefix read as `<PREFIX>`. It holds one hash for each way of leaving out the bullets marked `(optional)`. `CHECKER_SHA256` is the hash of the script itself, read with LF line ends and with that one value counted as 64 zeros, the way an IP header checksum leaves out its own field. The script fails a rules block that has no source line, a malformed one or two of them, and a block or script whose hash is not the kit's. Each finding prints the hash it found.

A repo that edits its rules block or its script on purpose declares the edit in the rules block, below the source line, with the hash the finding printed: `Local edit: rules sha256 <64 hex>.` or `Local edit: checker sha256 <64 hex>.`, at most one of each. A declared hash passes, and the next edit fails again until the line is updated, so no edit goes unseen. A declared edit never touches the `RULES_SHA256` or `CHECKER_SHA256` lines, so they still name what the kit shipped. In the kit itself, an edit to the script fails its own gate until `CHECKER_SHA256` is set to the hash the finding prints, and an edit to the template's rules block fails the kit's tests until `RULES_SHA256` holds its new hashes.

`RULES_SHA256_PREVIOUS` holds the hashes `RULES_SHA256` had before the template's block last changed. A block that matches one of them passes with a `check:` note that says to copy the current block, so the kit's own backlogs, which only a sync may edit, stay green between the change and their next sync. Each change to the block moves the old `RULES_SHA256` into it, and a block two changes behind fails.

To adopt, at the repo's next backlog sync: copy the script and the rules block from the same kit commit, write that commit in the source line, run the check, and declare each edit the repo keeps. An older copy of the script does not read the source line, so a repo that has not adopted keeps passing as before.

Upgrade one version at a time, oldest first. To go from version 1 to 2: delete the Effort header, separator cell and cell in every open table and placeholder row, move the rules block to the end of the backlog and link to it from the top, move the `Next ID` line to the top, just above the In progress section and below the Links, as the template has it, trim any Description over two sentences, and add the marker line to all three files. To go from version 2 to 3: change the marker to `<!-- backlog-format: 3 -->` in all three files, move any In progress row that only an outside PR claims back to Ready to build and drop its "PR #N" citation from the Item cell, copy the template's In progress line ("one of our own open PRs") and its "Outside pull requests" bullet into the rules block, and rewrite the backlog step in `AGENTS.md` to match from our own PRs only. To go from version 3 to 4: change the marker to `<!-- backlog-format: 4 -->` in all three files and, if the backlog has a Features table, add every open row to exactly one feature's Rows cell, and drop archived IDs from the Rows cells. Copy the template's Decision rows, Features, Finishing a feature and On hold bullets into the rules block, and the optional lines you use. In the notes file, change the opening line to the template's, and add a `## Decisions` section if a project decision is worth a dated line. In `AGENTS.md`, make the backlog step add each new row to one feature and drop archived IDs from Rows. In `AGENTS.md`, the backlog step also confirms finished features (Features done) and opens each sync PR with Features for review and the kit-sha line. If your repo keeps its own tests for check_backlog.py, copy the kit's `scripts/test_check_backlog.py` at the same commit, beside your copy of `check_backlog.py`. It needs no other kit file. Leave `scripts/test_kit_layout.py` behind: it reads the kit's own templates and `HOW-TO-START.md`. Then, for the last step, upgrade the repo: copy the new `scripts/check_backlog.py` over the repo's copy, then update the three files and their markers in the same PR, so the gate never runs a script that disagrees with the files. Running `--help` prints which kit the script came from.

## Renaming a prefix

A prefix or ID migration touches every open PR that cites a row ID, so do it in this order:

1. Before renaming, list every open PR whose title, body, `Closes:` line or changed files cite a row ID. Use a script: `gh pr list --state open --limit 1000 --json number,title,body,files` finds the title, body and file paths, and a search of each PR's diff for the old prefix finds the rest. Without `gh`, open each open PR on its page and look in the same places.
2. Merge the migration first. The new IDs do not exist on `main` before that.
3. Then update each of our own open PRs: change its `Closes:` line to the new ID, and update its branch from `main`. An outside PR is not edited: the maintainer's squash message carries the new ID at merge.
4. Renamed IDs are updated in the Features table too, in each feature's Rows cell.
5. After the merges, the only old IDs left are in the notes file's old-to-new mapping entry, the archive's cited history and any CHANGELOG line that quotes one. Check with a search for the pattern `<OLD>-[0-9]+` (not the bare prefix, which matches ordinary words) and expect hits only in those places.

## Reviewing a backlog

A `chore(backlog):` PR is reviewed for facts and structure: IDs, links, PR states, the Done when lines, and the check script passing. It is not reviewed for prose style. Reviewers do not hold these rows to a prose-style standard; the row bar and the check script are the style gate. Write this as a rule in the repo's review guidelines so it can be audited.

The same ranking applies to an audit of an existing backlog. What helps, in order of value:

1. **The check script.** Structure, IDs, sections, Description length (the conservative form: over 200 characters and three or more sentences), the format version and PR citations in In progress. The audit items marked Script are the full list. It is free and fast, so it runs first and on every change.
2. **A facts check against sources.** Every figure, claim and PR state in a row matches what the row cites. In the pilot this found the most real errors.
3. **The audit checklist.** The items marked Manual, which the script can't judge, for example: each Next step is a condition to check, In progress matches the real open PRs, and conditional blocks sit in Needs definition.
4. **A review for facts and structure only.** A reader who checks the rows against their sources, the row bar and the audit checklist, and nothing else.

What does not help: a document review that judges the backlog as a spec or a design doc, and prose-polishing passes on rows. Both raise findings the row bar already settles, and both cost the most review rounds in the pilot.

## Releases and contributors

- **Release notes.** The CHANGELOG stays the release record. The archive's Release cell links to it and never copies its text. Sync PRs change nothing a user sees, so they carry the repo's release-note opt-out if it has one. A `Release-note: none` trailer is enough to keep a sync or backlog PR out of the release notes, with no exclusions list. The trailer has to survive into the squash commit body on `main`: a hand-written squash message that drops it makes the PR count as unmentioned. Copy the trailers over when you write the squash message. In a repo that tags releases, run the backlog step after each tag, so the Release cells fill in.
- **Contributors.** Outside contributors ask for work by opening an issue. They never need to know a backlog ID: they write `Closes #NNN` (or `Fixes`, `Resolves` or `Refs`) for the issue, and nothing in the backlog matches their PR while it is open. The board holds planned work, ours plus accepted issues, and outside work touches it only through an issue that a row cites. Before starting a row, check for an open PR that links its issue, and review that PR instead. Open PRs are reviewed before the board's next item. At merge, the maintainer adds `Closes: <PREFIX>-12` to the squash message, and `Closes #NNN` in the body above the trailers, instead of editing the contributor's PR body, and the next sync archives the row with the PR and credits the contributor by @handle. If a contributor PR edits the three files, the maintainer removes that change before merge and never hands it back as work.

## Check

The setup is right when all of these hold:

1. The check script exits 0 on `main`. A repo with many project backlogs runs `check_all_backlogs.py`, which runs `check_backlog.py` on each.
2. The setup PR and every backlog PR since carry a `Closes:` line, and no other merged PR changed the three files: `git log --format=%s origin/main -- <project>-backlog.md <project>-archive.md <project>-notes.md` lists only the setup PR and `chore(backlog):` commits.
3. The repo's public-readiness scan, run with the private tracker's ID pattern and the private terms file, finds nothing in the three files.
4. `AGENTS.md`, `CONTRIBUTING.md` and the PR template each show the `Closes:` format.
5. For a split backlog: a private item in the hosted tracker is still found by the orient steps, and an Urgent item there is chosen over the in-repo top row. No script covers this, so probe it by hand: name one real private item (its tracker ID and title), run the orient step exactly as a new session would, and show that the item appears in what it reads. Then show that, if the item is Urgent, it is picked ahead of the in-repo top row. If the item does not appear, the orient step is reading only one home.
6. For path B: the four counts in the seeding PR add up to the items read, and every item read carries its comment ("Moved to", "Folded into", "Kept private" or its done or dropped pointer). Each write was read back from a response that returned the stored object, and the closing project list matches the expected open set.

Run `python <kit>/scripts/check_backlog.py <project> <PREFIX>` from the repo root, or copy it into the repo's own `scripts/`. As above, use `python3` where there is no `python` command. It exits 0 when clean, 1 on a finding, and 2 on a usage or input error, such as a missing file, so a missing file never reads as a pass. Add `--private-id '<REGEX>'` with the private tracker's ID pattern to fail on any such ID in the three files, and `--private-host <HOST>` for a private tracker's host. Both may repeat, and `--option=value` works too. `--allow-host <HOST>` exempts a public page on a host the check would otherwise reject, such as a public `*.notion.site`. The patterns stay on the command line, never in the repository. An argument the script does not recognise exits 2, so a typo never reads as a pass.

If you copy the script into your repo:

- **Copy `check_backlog.py`, and `check_all_backlogs.py` if you have more than one backlog.** Keep them in one folder, because the second runs the first. They need Python 3.10 or later and no other package. `--merged` also runs `git`.
- **The tests are optional.** They need pytest. `test_check_backlog.py` runs with only `check_backlog.py` beside it.
- **Drop `test_kit_layout.py`.** It reads files that only the kit has: the templates, this page and the make-public kit's backlog template.
- **Adapt a test your repo's own rules refuse.** The sample IDs and email addresses in the tests may trip a scan for private data. If your repo limits how many processes a test may start, change the tests that start one to call the script's `main` directly, and drop those that need a real process: the `--help` and console tests, and `test_check_all_backlogs.py`, whose script starts one process per backlog.
- **If your repo needs a license header on every script, add it, then declare the edit.** The header changes the script's hash, so the check fails until the rules block has a `Local edit: checker sha256` line (see [The kit's version](#the-kits-version)).

Every input has one accepted form, and anything else exits 2, so a value that could never match never loads quietly:

| Input | Accepted form |
|---|---|
| `<project>` | ASCII letters, digits, `.`, `_` and `-`, starting with a letter or digit. Never a path |
| `<PREFIX>` | Two or three capital letters, A to Z |
| `[root]` | An existing directory. An empty value is an error, never the current folder |
| `--private-host`, `--allow-host`, `host:` | Two or more labels joined by dots, such as `example.com`. Each label is ASCII letters, digits and hyphens, with no hyphen at either end. Case does not matter. A scheme, a port, a path, a wildcard, a user name, a trailing dot or a space is an error. A one-word intranet host such as `jira` is not a host name here: catch it with `--private-id` (for example `\bjira/`) or name its full host instead |
| `--private-id`, `id:` | A regular expression that compiles, has no space at either end and never matches empty text, so `a*` and `\b` are errors. It is searched for anywhere inside each line, so it may not hold an anchor: `^`, `$`, `\A` and `\Z` are errors, since `^<PREFIX>-[0-9]+$` would let `See <PREFIX>-12.` pass |
| `--private-file`, `CHECK_BACKLOG_PRIVATE_FILE` | A readable file outside the repository that holds at least one rule. The variable and every `--private-file` are all read. Set but empty, the variable is an error |

A private host is an error when an `--allow-host` names the same host or a parent domain of it, because the exemption would hide every match. `-h` and `--help` print help only as the lone argument. Beside any other argument they exit 2, so a variable that expands to `-h` never turns a gate into a pass. A flag's value is the next argument unless that starts with `-`; then the value is missing, which exits 2. Write a value that starts with `-` as `--option=-value`.

The script is in this kit at [scripts/check_backlog.py](scripts/check_backlog.py).

The script was run against a real three-file backlog: it passed, and it caught a reused ID, a `Next ID` below the highest ID, a renamed column and a missing file. It checks structure only. The private-ID scan stays in the public-readiness scan, so the private pattern never has to be written into the repository.
