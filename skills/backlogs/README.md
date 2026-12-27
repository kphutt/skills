# backlogs

Kind: template

Track a repository's work in three Markdown files in the repository itself, kept by one writer so parallel pull requests never conflict over them. Copy the files in [assets/](assets/) and fill in the placeholders that [step 2 of the setup](HOW-TO-START.md#steps-for-every-path) lists. For one person and one AI in a single sitting, copy [assets/quick-backlog.md](assets/quick-backlog.md) instead. See [Quick backlog for a single sitting](HOW-TO-START.md#quick-backlog-for-a-single-sitting).

- Needs: Python 3.10 or later for the check scripts. The steps use GitHub, and three of them call its command line tool, `gh`: checking that a prefix is free, matching open PRs to rows, and renaming a prefix. Each says what to do without it.
- Adds: The three files below in the repository, and the [commit and PR format](#commit-and-pr-format) in its `AGENTS.md` and `CONTRIBUTING.md`, with the `Closes:` line in its PR template. The [setup steps](HOW-TO-START.md#steps-for-every-path) also add the backlog step to `AGENTS.md` and the check to the repository's gate.
- Check: Every item in the [setup check](HOW-TO-START.md#check) that applies to your repository holds. The first one is a script run. A quick backlog has no check.
- When to use it: Work on a repository goes on past one sitting, and people or AI agents need to see what is open, what is next and what closed each item.

## The three files

| File | Holds |
|---|---|
| `<project>-backlog.md` | Open work, as tables. The section a row sits in is its status |
| `<project>-archive.md` | Closed work, newest first, with the PR and commit that closed it |
| `<project>-notes.md` | Facts git can't show, and dated decisions, that are not a how-to |

They are named after the project so they stay findable when several repositories' files sit side by side.

## The rules

1. One writer. Only the maintainer's backlog-sync PRs (titled `chore(backlog):`) edit the three files. The rule belongs to the role, not the title: anyone can type a prefix, so a PR from anyone else never edits them, whatever it is titled. The backlog step is a short procedure run from fresh `main` after merges, as its own small PR, with at most one such PR open at a time. Feature PRs, contributor PRs included, never edit them.
2. Closing. A PR names the item it finishes with a `Closes: <PREFIX>-12` line in its body, or `Closes: none, <reason>`. After merge, the backlog step moves the row to the archive with the real PR number and commit. If a PR closes a row and also edits the board, its archive row cites "the commit that adds this row", and the next sync replaces that with the full hash. If the PR that opened a row never merged, the archive row cites the PR that replaced it, and that sync PR says `Closes: none, <reason>`. A row that will not be built (out of date, a duplicate, or no longer wanted) is archived too, never deleted, because its ID stays taken. Its What wrapped up cell starts with `Dropped:` and the reason, and its Shipped in cell reads `Not built`.
3. IDs. Every item has a permanent ID that is never reused. The prefix is two or three capital letters (`<PREFIX>` stands for them), and the check script rejects anything else. It keeps GitHub from reading the ID as an issue number, so don't use `GH`: GitHub reads `GH-12` as issue 12. Only the backlog step assigns IDs, from the `Next ID` line.
4. Order. Position is the order: the next item is the top row of In progress, else of Ready to build. With a Features table, feature order ranks Ready to build (rule 15). There is no priority column.
5. Sections are status: In progress, Blocked, Ready to build, Needs definition, an optional On hold for work the maintainer parked, and an optional Research. A "blocked, then only if X" row is a decision, not a wait: it goes in Needs definition with Who set to the person who decides. Every open table has the same columns, and Blocked and On hold add `Since`, so a row that moves loses nothing but that date.
6. In progress means one of our own open PRs, draft allowed, carries the item's `Closes: <PREFIX>-NN` line in its body. Outside PRs are never claims: the PR list already tracks them. Before starting a row, check for an open PR that links its issue, and review that PR instead. Work done outside the repository, such as a settings change, has no PR. Its row stays in Ready to build until the backlog step archives it, citing where the change can be seen.
7. Blocked rows carry a `Since` date, set once when the row enters Blocked. An edit to the row does not change it, so the wait is measured from the right day.
8. A row that is a repository setting is closed only after the setting is read back from the live settings page or API.
9. Seeding. A backlog PR from `main` may add or re-plan many rows at once, for example to turn design docs into a plan. It follows every other rule.
10. Public. The files are public. They never hold an unfixed security issue, a private link, personal data or a local path. People appear only by @handle. A reported vulnerability goes to GitHub's private vulnerability reporting, not a row. A row never points at a private tracker item, not even unnamed ("see the private ticket"): it stands on its own, and the private item stays private.
11. Asking for work. Outsiders open an issue. An accepted issue becomes a row that cites the issue number. The board holds planned work, ours plus accepted issues. Outside work touches it only through an issue that a row cites. An outside PR never edits a row while it is open. At merge, the maintainer's squash message adds `Closes: <PREFIX>-NN`, and the next backlog step archives the row with the PR and credits the @handle. Open PRs are reviewed before the board's next item.
12. Who. The Who cell names whoever must act now. A row set to the maintainer only for a policy decision goes back to the agent once that decision is written down, for example in AGENTS.md.
13. Row bar. A Description is at most two sentences, what and why, with detail in the linked issue or decision record, or in the notes file when the row has neither. A Description may not promise more than its Done when checks. Split the rest into rows of their own, and name them. A Next step names the condition to check, not a snapshot ("update the branch if it conflicts", not "it is behind main"). The script checks the conservative form of the two-sentence cap (see HOW-TO-START audit item 11). The Done when rule is audit item 28. The condition rule is an audit item; the script checks the top rows for the resume test (see HOW-TO-START audit item 25).
14. Format. Each of the three files carries one `<!-- backlog-format: 4 -->` line near the top. The check script fails a missing, malformed or unknown version. See [Format versions](HOW-TO-START.md#format-versions).

15. Features (optional). A `## Features` section after the `Next ID` line holds one table, `Feature | Outcome | Done when | Rows`, that says which open rows serve which feature. Any outcome can be a feature. Every open row, Needs definition, On hold and Research included, is listed under exactly one feature, and a Rows cell lists only open rows. The rows live in the Rows cell only: rows carry no `Part of` column. The maintainer sets feature order. Agents manage features and rows. The review list, feature order and finishing rules are in one place (an agent marks a feature done on linked proof that its Done when is met, with every row closed or moved), the [Features section](HOW-TO-START.md#features-section-optional). The check script fails a malformed section, an empty cell, an ID with the wrong prefix, an archived or unknown ID, an ID or a name used twice, an open row no feature lists, and a Ready to build row out of the table's order with no Blocks or Blocked by link to explain it. A missing section passes.

16. On hold (optional). An `## On hold` section after Needs definition parks work until the maintainer says go. It is not Blocked and its rows are not blockers. Agents never pick its rows. The columns, the `Ready:` and `Needs definition:` prefixes, who moves a row out and how held features work are in one place, [On hold section](HOW-TO-START.md#on-hold-section-optional). A missing section passes.

17. Decision rows. A design question is a Needs definition row with Who `maintainer`, a Next step that starts `Missing:`, and a Done when of "a merged change to <doc> § <section>". See [Decision rows](HOW-TO-START.md#decision-rows).

18. Overview (optional). A `## Overview` section after Links holds the project's Goal and a short Background, for a repo whose goal is not plain from its README. See [Overview](HOW-TO-START.md#overview-section-optional).

19. Decide before measuring (optional). For experiments, a migration or a measured comparison, the plan merges as its own PR before the first run starts. See [Decide before measuring](HOW-TO-START.md#decide-before-measuring-optional).

20. Decisions (optional). Add a `## Decisions` section to the notes file when a project decision is worth a dated line. A design decision with long reasoning still gets its own decision record. The archive's Release column and the backlog's Releases link are optional, for a repo that tags releases. Where each newer rule applies, and when to skip it, is in [one table](HOW-TO-START.md#where-the-newer-rules-apply).

21. Needs the maintainer (optional). A `## Needs the maintainer` section after the `Next ID` line and above In progress lists, one line each, every open row whose Who is `maintainer`: `- <ID>: <the one thing the maintainer must do, in plain words>`, or the one line `- none`. It is an index, not a status: the row's Who and its own section stay the source of truth. A row's Who is `maintainer` only when the maintainer must act now: a reserved action (a publish, an install, new access, a secret value, a public post), or a decision that blocks ready work and that data cannot settle. A row the maintainer parked in On hold also has Who `maintainer`, since only they can move it out, and its index line says what they must decide (for example "say go or keep holding"). A row parked under a recorded Deferred line with a reopen trigger has Who `agent`, even in On hold, and the agent re-checks the trigger. When the trigger fires, the agent sets Who to `maintainer`, says in the Next step that the trigger fired, and lists the row in the index, so the maintainer decides whether to move it out. A choice that no data ranks becomes a Dial or Deferred line with Who `agent`, never an ask, unless deferring it would block ready work (then it is a decision row with Who `maintainer`), and a wording approval is settled by review, so Who is `agent`. See [Needs the maintainer](HOW-TO-START.md#needs-the-maintainer-section-optional). The check script, only when the section is present, fails a listed ID that is not an open row with Who `maintainer`, and an open row with Who `maintainer` that is not listed. A missing section passes, unless an index line (`- <ID>: <text>`) sits under some other heading: name that heading exactly. An On hold row parked under a Deferred line has Who `agent` only when its Next step names the line as `Deferred line of <date>` and the notes file has a line `<date>. Deferred: <what>. Reopens: <trigger>`.

22. After each finished item. Check that the next few rows are still needed, still the most useful and in the right order, and post any change as a `Next rows:` comment on the merged PR for the next sync to make. See [After each finished item](HOW-TO-START.md#after-each-finished-item).

## The check script

The resume test is the bar, and this script is only a floor: a backlog can pass the script and still leave a new reader unable to start. Whether each term is defined is checked by a person. See [The resume test](HOW-TO-START.md#the-resume-test).

`scripts/check_backlog.py` is lint-clean under ruff's E, B, F, SIM, UP and I rules (`ruff check skills/backlogs/scripts --select E,B,F,SIM,UP,I --line-length 100`) and `ruff format --check --line-length 100`, both at 100 columns (run both on every change to `scripts/`), so a repo with those settings can paste it in unchanged. Its tests are in `scripts/test_check_backlog.py` and follow the same rules. That file needs only pytest, and `check_backlog.py` beside it, so a repo that copies the script can copy the tests too. They are optional (see [Check](HOW-TO-START.md#check)). The tests call the script's `main` in process through `run_script`, so the whole file ran in 10 to 18 s on one Windows PC; only the tests that need a real process (the `--help` entry, a console that cannot print every character, and a copy of the script checked against its kit's hash) start one. The tests that read the kit's own templates or `HOW-TO-START.md`, or the make-public skill's backlog template, are in `scripts/test_kit_layout.py` and stay in the kit; one of them copies the two files into an empty folder and runs the tests there, so a test that reaches for a kit file fails in this repo. A bad-prefix test must create valid files first, so the prefix is the only thing wrong. Every structural rule has a test where only that one thing is wrong, and it asserts that there is one finding and what it says, not only the exit code, so it cannot pass because another check failed first. A rule that always brings a second finding (an empty file, a renamed section) asserts how many there are and what the first one says.

## Commit and PR format

With GitHub's squash message set to "Pull request title and description", the PR body becomes the squash commit body. It ends with the trailers:

```text
fix(loop): keep the run when temp cleanup recurses on older Python (#382)

One plain line on what changed and why.

- What changed, one bullet each.

Closes #377

Closes: <PREFIX>-12
```

- `Closes: <ID>` (with a colon) names backlog items, comma-separated, or `none, <reason>` with a real reason on the same line (a bare `none` breaks the rule).
- `Closes #NNN` (no colon) is GitHub's own keyword for closing an issue. It goes on its own line in the body, above the trailers, because a line without a colon stops git from reading the trailer paragraph.
- A contributor's PR has no `Closes:` line and is not matched to a row. At merge the maintainer adds `Closes #NNN` to the body above the trailer paragraph, puts the `Closes: <PREFIX>-NN` trailer last, and leaves the contributor's PR body as written.
- A backlog-step PR is titled `chore(backlog): sync to <short hash of main>` and carries `Closes: none, backlog sync`.
- A commit message says what was done. A next step never goes in it: it becomes an issue, or a row through the backlog step.
- Put this format in the repository's `AGENTS.md` and `CONTRIBUTING.md`, not in the backlog file.

## Moving an existing backlog in

For the full first-day walkthrough, new or existing, see [HOW-TO-START.md](HOW-TO-START.md).

Read more than one source: the old backlog, the open PRs and issues, the repository's live settings, and any private findings list. A change made on a settings page may never have been written down. Map each old item to a row, move nothing private, and check that rows, items kept private, items already done and items dropped add up to the count of items read.

## When one file gets in the way

If the backlog step falls behind (a `Closes:` line on `main` unarchived for more than 7 days, twice in 30 days), or two backlog-step PRs conflict, switch to one file per item and build the tables with a script.

## Sources

- The three-file model, as used in a public repository: [purnell-maneuver-backlog.md](https://github.com/kphutt/purnell-maneuver/blob/main/purnell-maneuver-backlog.md).
- Conventional Commits, for the title format: https://www.conventionalcommits.org/en/v1.0.0/
- GitHub Docs, closing an issue with a keyword: https://docs.github.com/en/issues/tracking-your-work-with-issues/using-issues/linking-a-pull-request-to-an-issue
- Maintainer decisions: one set of three project-named files per repository, kept up by agents, one agent at a time, to the public bar (2026-11-21); the one-writer rule and the `Closes:` trailer, proposed 2026-11-26 after closing items inside feature PRs led to conflicts between parallel PRs; a finished feature is archived on proof, with no wait for a confirmation, and a recorded choice is a decision, a dial or a deferred choice (2026-11-30).
- Rules 6, 7, 8 and the three-source conversion come from the first conversion to this format, in a private repository (2026-11-26): an item done on a settings page was lost because no file held it, a row with no PR sat in In progress against the rule, and a blocker's wait read as 0 days because every edit reset the date.
