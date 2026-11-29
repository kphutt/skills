# backlogs

Kind: template

Track a repository's work in three Markdown files in the repository itself, kept by one writer so parallel pull requests never conflict over them. Copy the files in [assets/](assets/) and replace `<project>` and `<PREFIX>`.

## The three files

| File | Holds |
|---|---|
| `<project>-backlog.md` | Open work, as tables. The section a row sits in is its status |
| `<project>-archive.md` | Closed work, newest first, with the PR and commit that closed it |
| `<project>-notes.md` | Facts git can't show that are neither a decision record nor a how-to |

They are named after the project so they stay findable when several repositories' files sit side by side.

## The rules

1. One writer. Only the maintainer's backlog-sync PRs (titled `chore(backlog):`) edit the three files. The rule belongs to the role, not the title: anyone can type a prefix, so a PR from anyone else never edits them, whatever it is titled. The backlog step is a short procedure run from fresh `main` after merges, as its own small PR, with at most one such PR open at a time. Feature PRs, contributor PRs included, never edit them.
2. Closing. A PR names the item it finishes with a `Closes: <PREFIX>-12` line in its body, or `Closes: none`. After merge, the backlog step moves the row to the archive with the real PR number and commit.
3. IDs. Every item has a permanent ID that is never reused. The prefix is two or three capital letters (`<PREFIX>` stands for them), and it keeps GitHub from reading the ID as an issue number. The check script rejects anything else. Only the backlog step assigns IDs, from the `Next ID` line.
4. Order. Position is the order: the next item is the top row of In progress, else of Ready to build. With a Features table, feature order is the priority and Ready to build rows follow it (see rule 15). There is no priority column.
5. Sections are status: In progress, Blocked, Ready to build, Needs definition, and an optional Research. A "blocked, then only if X" row is a decision, not a wait: it goes in Needs definition with Who set to the person who decides. Every open table has the same columns, so a row loses nothing when it moves.
6. In progress means one of our own open PRs, draft allowed, carries the item's `Closes: <PREFIX>-NN` line in its body. Outside PRs are never claims: the PR list already tracks them. Before starting a row, check for an open PR that links its issue, and review that PR instead. Work done outside the repository, such as a settings change, has no PR. Its row stays in Ready to build until the backlog step archives it, citing where the change can be seen.
7. Blocked rows carry a `Since` date, set once when the row enters Blocked. An edit to the row does not change it, so the wait is measured from the right day.
8. A row that is a repository setting is closed only after the setting is read back from the live settings page or API.
9. Seeding. A backlog PR from `main` may add or re-plan many rows at once, for example to turn design docs into a plan. It follows every other rule.
10. Public. The files are public. They never hold an unfixed security issue, a private link, personal data or a local path. People appear only by @handle. A reported vulnerability goes to GitHub's private vulnerability reporting, not a row. A row never points at a private tracker item, not even unnamed ("see the private ticket"): it stands on its own, and the private item stays private.
11. Asking for work. Outsiders open an issue. An accepted issue becomes a row that cites the issue number. The board holds planned work, ours plus accepted issues. Outside work touches it only through an issue that a row cites. An outside PR never edits a row while it is open. At merge, the maintainer's squash message adds `Closes: <PREFIX>-NN`, and the next backlog step archives the row with the PR and credits the @handle. Open PRs are reviewed before the board's next item.
12. Who. The Who cell names whoever must act now. A row set to the maintainer only for a policy decision goes back to the agent once that decision is written down, for example in AGENTS.md.
13. Row bar. A Description is at most two sentences, what and why, with detail in the linked issue or decision record, or in the notes file when the row has neither. A Next step names the condition to check, not a snapshot ("update the branch if it conflicts", not "it is behind main"). The script checks the conservative form of the two-sentence cap (see HOW-TO-START audit item 11). The condition rule is an audit item.
14. Format. Each of the three files carries one `<!-- backlog-format: 3 -->` line near the top. The check script fails a missing, malformed or unknown version. See [Format versions](HOW-TO-START.md#format-versions).

15. Features (optional). A `## Features` section after the `Next ID` line holds one table, `Feature | Outcome | Done when | Rows`, that says which open rows serve which feature. The Outcome sentence says who notices it: a user, a contributor or a maintainer. Infrastructure, supply-chain safety, CI reliability, proofs and docs can all be features. The Rows cell is the one home for that link: rows carry no `Part of` column. Every open row should belong to a feature; an unlisted row is allowed, but it is the exception, not a default bucket. The maintainer reviews features; agents manage rows. A `chore(backlog):` PR that adds, changes, reorders or finishes a feature starts its body with a short "Features for review" list (each feature, what changed, why); a row-only change needs no maintainer review. A feature is archived only after the maintainer confirms that its Done when held: the sync PR asks for that confirmation in its list and is not merged until it comes, and the same PR writes one line under `## Features done` in the notes file (date, name, Rows IDs, the PR or check that showed it) and removes the feature's row from the table, and the archive format does not change. The table's row order is the priority: the top feature comes first, the maintainer sets it with each project's session, and Ready to build rows follow feature order apart from linked dependencies. A row no feature lists goes where the maintainer places it, and reordering features goes in the "Features for review" list. For each new or split row, the backlog step adds its ID to its feature's Rows, or leaves it out on purpose. The check script fails a malformed section, an empty cell, an ID with the wrong prefix or missing from both files, an ID or a name used twice, and a feature whose rows are all archived. A missing section passes, so the format stays 3. See [Features section](HOW-TO-START.md#features-section-optional).

## The check script

`scripts/check_backlog.py` is lint-clean under ruff's default rules plus E, B and E501 (`ruff check --select E,B --line-length 100`) and `ruff format --check --line-length 100`, both at 100 columns, so a repo can paste it in unchanged. Its tests are in `scripts/test_check_backlog.py` and follow the same rules. A bad-prefix test must create valid files first, so the prefix is the only thing wrong. Every structural rule has a test where only that one thing is wrong, and it asserts the exact single finding, not only the exit code, so it cannot pass because another check failed first. A rule that always brings a second finding (an empty file, a renamed section) asserts the whole list.

## Commit and PR format

The PR body becomes the squash commit body, and ends with the trailers:

```text
fix(loop): keep the run when temp cleanup recurses on older Python (#382)

One plain line on what changed and why.

- What changed, one bullet each.

Closes: <PREFIX>-12
Closes #377
```

- `Closes: <ID>` (with a colon) names backlog items, comma-separated, or `none`.
- `Closes #NNN` (no colon) is GitHub's own keyword for closing an issue, on its own line.
- A contributor's PR has no `Closes:` line and is not matched to a row. The maintainer adds `Closes: <PREFIX>-NN` and `Closes #NNN` to the squash message at merge and leaves the contributor's PR body as written.
- A backlog-step PR is titled `chore(backlog): sync to <short hash of main>` and carries `Closes: none`.
- A commit message says what was done. A next step never goes in it: it becomes an issue, or a row through the backlog step.
- Put this format in the repository's `AGENTS.md` and `CONTRIBUTING.md`, not in the backlog file.

## Moving an existing backlog in

For the full first-day walkthrough, new or existing, see [HOW-TO-START.md](HOW-TO-START.md).

Read three sources, not one: the old backlog, the open PRs, and the repository's live settings. A change made on a settings page may never have been written down. Map each old item to a row, move nothing private, and check that the count of rows plus items kept private equals the count of items read.

## When one file gets in the way

If the backlog step falls behind (a `Closes:` line on `main` unarchived for more than 7 days, twice in 30 days), or two backlog-step PRs conflict, switch to one file per item and build the tables with a script.

## Sources

- The three-file model, as used in a public repository: [purnell-maneuver-backlog.md](https://github.com/kphutt/purnell-maneuver/blob/main/purnell-maneuver-backlog.md).
- Conventional Commits, for the title format: https://www.conventionalcommits.org/en/v1.0.0/
- GitHub Docs, closing an issue with a keyword: https://docs.github.com/en/issues/tracking-your-work-with-issues/using-issues/linking-a-pull-request-to-an-issue
- Maintainer decisions: one set of three project-named files per repository, kept up by agents, one agent at a time, to the public bar (2026-11-21); the one-writer rule and the `Closes:` trailer, proposed 2026-11-26 after closing items inside feature PRs led to conflicts between parallel PRs.
- Rules 6, 7, 8 and the three-source conversion come from the first conversion to this format, in a private repository (2026-11-26): an item done on a settings page was lost because no file held it, a row with no PR sat in In progress against the rule, and a blocker's wait read as 0 days because every edit reset the date.
