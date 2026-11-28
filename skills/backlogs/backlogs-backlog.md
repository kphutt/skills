<!-- backlog-format: 3 -->
# backlogs backlog

Open work for the backlogs skill. Closed work is in [backlogs-archive.md](backlogs-archive.md). Facts git can't show are in [backlogs-notes.md](backlogs-notes.md). The rules for this file are at the [bottom](#how-this-file-works).

## Links

- Repo: https://github.com/kphutt/skills
- Board: this file
- Work across the whole repo: the [root backlog](../../skills-backlog.md)
- Ask for work: [open an issue](https://github.com/kphutt/skills/issues/new/choose)

Next ID: BL-5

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
| BL-2 | Use `<PREFIX>` for every example ID in the backlogs kit | agent | One example in the input table of HOW-TO-START's Check section breaks the kit's own rule to never borrow a real prefix for an example ID. | Replace it with a `<PREFIX>` ID | `git grep -nE '\b[A-Z]{2,3}-[0-9]+\b' -- 'skills/backlogs/*.md' ':!skills/backlogs/backlogs-*.md'` prints only names that are not IDs, such as `UTF-8`. The test file's made-up prefixes are out of scope |
| BL-3 | Name no hosted tracker product in the backlogs skill's description | agent | The `description` in `skills/backlogs/SKILL.md` names one product where "another tracker" says the same thing. | Reword the description | The description names no tracker product |

## Needs definition

| # | Item | Who | Description | Next step | Done when |
|---|---|---|---|---|---|
| BL-4 | Flag a stale backlog | agent | The old boards had a Reviewed date to check; the three-file format has none, so stale needs a new definition. | Write a spec that says what stale means here | A check that runs on every push fails a stale backlog |

## How this file works

<!-- backlog-rules v2. -->

- One writer. Only the maintainer's backlog-sync PRs (titled `chore(backlog):`) edit this file, the archive and the notes. The backlog step runs from `main` after merges, as its own small PR, one at a time. Feature PRs, contributor PRs included, never edit these three files.
- Closing. A PR names the item it finishes with a `Closes: BL-12` line in its body, or `Closes: none`. After merge, the backlog step moves the row to the archive with the PR, the commit and, once a release contains it, the version.
- IDs. Every item has a permanent ID that is never reused. The `BL-` prefix keeps GitHub from reading it as an issue or PR number. Only the backlog step assigns IDs, from the `Next ID` line near the top of this file, and raises it in the same commit.
- Order. A row's position is its order. The next item is the top row of In progress, or else the top row of Ready to build.
- Sections are status. In progress: one of our own open PRs, draft allowed, carries the item's `Closes:` line. Blocked: waiting on something named in Next step, since the date in Since. A row that reads "blocked, then only if X" is a decision, not a wait: it goes in Needs definition with Who set to the person who decides. Ready to build: defined, with a Done when. Needs definition: not yet ready to build.
- Work with no PR, such as a settings change, stays in Ready to build until the backlog step archives it. A settings row closes only after the setting is read back.
- Who. Whoever must act now. `agent`: any agent may pick it up. `maintainer`: it needs the maintainer, for example a secret, an account setting or a call on taste. A row set to `maintainer` only for a policy decision goes back to `agent` once that decision is written down, for example in AGENTS.md.
- Row bar. A Description is at most two sentences: what the item is and why it matters. Detail goes in the linked issue or decision record, or in the notes file when the row has neither. A Next step names the condition to check, not a snapshot of today: "update the branch if it conflicts with main", not "it is behind main".
- Public. This file is public. It never holds an unfixed security issue, a private link, personal data or a local path. People appear only by @handle.
- Seeding. A backlog PR from `main` may add or re-plan many rows at once. It follows every other rule here.
- Asking for work. Open a GitHub issue. Accepted issues become rows that cite the issue number. The board holds planned work: ours, plus accepted issues.
- Outside pull requests. An outside PR never edits a row while it is open. At merge, the maintainer's squash message adds `Closes: BL-12`, and the next backlog step archives the row with the PR and credits the @handle. Before starting a row, check for an open PR that links its issue, and review that PR instead. Open PRs are reviewed before the board's next item.
