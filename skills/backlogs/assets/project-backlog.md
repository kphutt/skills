<!-- backlog-format: 3 -->
# <project> backlog

Open work for <project>. Closed work is in [<project>-archive.md](<project>-archive.md). Facts git can't show are in [<project>-notes.md](<project>-notes.md). The rules for this file are at the [bottom](#how-this-file-works).

## Links

- Repo: https://github.com/<owner>/<repo>
- Board: this file
- Releases: [CHANGELOG.md](CHANGELOG.md) <!-- Optional: only for a repo that tags releases. -->
- Ask for work: [open an issue](https://github.com/<owner>/<repo>/issues/new/choose)

Next ID: <PREFIX>-1

<!-- sample optional section: Features. To use it, add a `## Features` section here, after the Next ID line and before In progress, with this one table and one row per feature that is not done yet. The columns are `Feature | Outcome | Done when | Rows`. Delete the section when no feature is open.
| Supply-chain safety | A maintainer can trust that every dependency is pinned and audited | <the runnable check> | <PREFIX>-22, <PREFIX>-32 |
-->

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

## Needs definition

| # | Item | Who | Description | Next step | Done when |
|---|---|---|---|---|---|

<!-- Optional section:
## Research

Each item ends in tests or a written result, not a feature. Same columns as above.
-->

## How this file works

<!-- backlog-rules v2. -->

- One writer. Only the maintainer's backlog-sync PRs (titled `chore(backlog):`) edit this file, the archive and the notes. The backlog step runs from `main` after merges, as its own small PR, one at a time. Feature PRs, contributor PRs included, never edit these three files.
- Closing. A PR names the item it finishes with a `Closes: <PREFIX>-12` line in its body, or `Closes: none`. After merge, the backlog step moves the row to the archive with the PR, the commit and, once a release contains it, the version.
- IDs. Every item has a permanent ID that is never reused. The `<PREFIX>-` prefix keeps GitHub from reading it as an issue or PR number. Only the backlog step assigns IDs, from the `Next ID` line near the top of this file, and raises it in the same commit.
- Order. A row's position is its order. The next item is the top row of In progress, or else the top row of Ready to build. With a Features table, Ready to build follows the table's feature order (see Features).
- Sections are status. In progress: one of our own open PRs, draft allowed, carries the item's `Closes:` line. Blocked: waiting on something named in Next step, since the date in Since. A row that reads "blocked, then only if X" is a decision, not a wait: it goes in Needs definition with Who set to the person who decides. Ready to build: defined, with a Done when. Needs definition: not yet ready to build.
- Features. An optional `## Features` section holds one table that says which open rows serve which feature: a short name, the outcome in one sentence that says who notices it (a user, a contributor or a maintainer), a runnable Done when, and the row IDs. A row appears under at most one feature, and the Rows cell is the only place that link is written. Infrastructure, supply-chain safety, CI reliability, proofs and docs can all be features. Every open row should belong to a feature; a row no feature lists is allowed, but it is the exception, not a default bucket. The maintainer reviews features; agents manage rows. A `chore(backlog):` PR that adds, changes, reorders or finishes a feature starts its body with a short "Features for review" list: each feature, what changed and why. A row-only change needs no maintainer review. A feature is archived only after the maintainer confirms that its Done when held: the sync PR asks for that confirmation and is not merged until it comes, and the same PR writes one line under a `## Features done` heading in `<project>-notes.md`: the date, the feature name, its Rows IDs, and the PR or check that showed the Done when holds. In the same step it removes the feature's row from the Features table. The archive file's format does not change. The Features table's row order is the priority: the top feature comes first, and the maintainer sets that order with each project's session. Ready to build rows follow feature order, so rows of a higher feature come before rows of a lower one; the only exception is a dependency, which the Blocks and Blocked by links show. A row no feature lists goes wherever the maintainer places it. Reordering features goes in the PR's "Features for review" list. For each new or split row, add its ID to its feature's Rows, or leave it out on purpose.
- Work with no PR, such as a settings change, stays in Ready to build until the backlog step archives it. A settings row closes only after the setting is read back.
- Who. Whoever must act now. `agent`: any agent may pick it up. `maintainer`: it needs the maintainer, for example a secret, an account setting or a call on taste. A row set to `maintainer` only for a policy decision goes back to `agent` once that decision is written down, for example in AGENTS.md.
- Row bar. A Description is at most two sentences: what the item is and why it matters. Detail goes in the linked issue or decision record, or in the notes file when the row has neither. A Next step names the condition to check, not a snapshot of today: "update the branch if it conflicts with main", not "it is behind main".
- Public. This file is public. It never holds an unfixed security issue, a private link, personal data or a local path. People appear only by @handle.
- Seeding. A backlog PR from `main` may add or re-plan many rows at once. It follows every other rule here.
- Asking for work. Open a GitHub issue. Accepted issues become rows that cite the issue number. The board holds planned work: ours, plus accepted issues.
- Outside pull requests. An outside PR never edits a row while it is open. At merge, the maintainer's squash message adds `Closes: <PREFIX>-12`, and the next backlog step archives the row with the PR and credits the @handle. Before starting a row, check for an open PR that links its issue, and review that PR instead. Open PRs are reviewed before the board's next item.
