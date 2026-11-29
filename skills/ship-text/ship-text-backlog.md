<!-- backlog-format: 3 -->
# ship-text backlog

Open work for the ship-text skill. Closed work is in [ship-text-archive.md](ship-text-archive.md). Facts git can't show are in [ship-text-notes.md](ship-text-notes.md). The rules for this file are at the [bottom](#how-this-file-works).

## Links

- Repo: https://github.com/kphutt/skills
- Board: this file
- Work across the whole repo: the [root backlog](../../skills-backlog.md)
- Plan for the first release: [ship-text v0.1](../../docs/plans/ship-text-v0.1-release.md)
- Ask for work: [open an issue](https://github.com/kphutt/skills/issues/new/choose)

Next ID: ST-13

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
| ST-1 | Move ship-text's skill files into this repo | agent | Its `SKILL.md`, its round script and its lint styles, with private paths, incident references and tracker IDs removed (v0.1 plan, step 7). The test set stays out until each case is rewritten. | Move the files once the commit gate, SK-2 in the root backlog, is on `main` | The files are here, and the readiness script and the secret scan are clean on full history |
| ST-2 | Run ship-text's reviewers inside the user's own AI tool | agent | Two fresh-context reviews with no outside tools installed, and no outside-reviewer code in the public copy (v0.1 plan, step 3). | First run the plan's dev-split comparison of the in-tool pair against the outside pair; if the in-tool pair catches about 20% fewer fix cases or blocks more keep cases, the maintainer picks the next step | A run with no outside tools installed still gets two reviews |

## Needs definition

| # | Item | Who | Description | Next step | Done when |
|---|---|---|---|---|---|
| ST-3 | Report a skipped reviewer in the first line of ship-text's report | agent | A run that lost a reviewer must not open with a clean summary (v0.1 plan, step 4). | Build it from its spec once SK-3 in the root backlog is done | A run with a missing reviewer cannot open with a clean summary |
| ST-4 | Treat every ship-text draft as public | agent | An always-on check that flags personal email addresses, other personal data, private paths, tracker references and the names of private people (v0.1 plan, step 5). The one exception is the maintainer's own content in a repo the maintainer has marked private by design. | Build it from its spec once SK-3 in the root backlog is done | Each kind of leak in a test draft is flagged, and the exception case passes |
| ST-5 | Prove every fact in a ship-text draft | agent | Before round 1 and after each revision, list every number, name, date, link, version and "X does Y" statement with the command, file and line, or source that proves it. In real use, every false sentence that got through was a claim nobody had run against the code. | Write the spec from the [proof-step concept](../../docs/designs/ship-text-proof-step-concept.md) | Every false fact in the train and dev drafts shows up as a false row, and no keep draft is blocked |
| ST-6 | Keep ship-text's output short, with the context its reader needs | agent | The `first-read` and `flow` questions ask about both failures, too terse to follow and padded, so an expert and a newcomer can both read it. | Write a spec and golden cases for both failures | The terse cases and the padded cases in train and dev each fail, and the keep cases pass |
| ST-7 | Review the edits ship-text makes after its last round | agent | A late edit is never reviewed today. | Write a spec | The report shows a review of each late edit, or lists it as unreviewed |
| ST-8 | Set a length budget for each kind of text | agent | A release note and a PR body need different limits. | Write a spec | The lint flags a draft over its budget |
| ST-9 | Decide whether a code-blind reviewer's unchecked claims count as findings | maintainer | Recommended: no, because the proof step (ST-5) checks those claims instead. | The maintainer decides | A round with only unchecked claims can end clean, and the claims appear in the proof table |
| ST-10 | Decide whether to merge ship-text's playbook rules into fewer | maintainer | The old ship-text board recorded 53 rules. Recommended: merge them, because a reviser applies only the rules it remembers. | The maintainer decides | The playbook is shorter and every test case still scores the same or better |
| ST-11 | Score ship-text against its bars | agent | A published score needs more cases first. The old ship-text board set the bar at 20 fix and 15 keep cases per scoring set, from 8 or more threads. | Add cases until each scoring set has enough | A scored result is published with the test set it used |
| ST-12 | Publish ship-text | agent | It installs with one command, in the layout SK-5 in the root backlog sets. | Write a spec once SK-5 is done | ship-text installs with one command |

## Not doing

- ship-text posting the text. A person always makes the final call.
- A switch to skip ship-text's lint. A skip switch is a bypass.

## How this file works

<!-- backlog-rules v2. -->

- One writer. Only the maintainer's backlog-sync PRs (titled `chore(backlog):`) edit this file, the archive and the notes. The backlog step runs from `main` after merges, as its own small PR, one at a time. Feature PRs, contributor PRs included, never edit these three files.
- Closing. A PR names the item it finishes with a `Closes: ST-12` line in its body, or `Closes: none`. After merge, the backlog step moves the row to the archive with the PR, the commit and, once a release contains it, the version.
- IDs. Every item has a permanent ID that is never reused. The `ST-` prefix keeps GitHub from reading it as an issue or PR number. Only the backlog step assigns IDs, from the `Next ID` line near the top of this file, and raises it in the same commit.
- Order. A row's position is its order. The next item is the top row of In progress, or else the top row of Ready to build.
- Sections are status. In progress: one of our own open PRs, draft allowed, carries the item's `Closes:` line. Blocked: waiting on something named in Next step, since the date in Since. A row that reads "blocked, then only if X" is a decision, not a wait: it goes in Needs definition with Who set to the person who decides. Ready to build: defined, with a Done when. Needs definition: not yet ready to build.
- Work with no PR, such as a settings change, stays in Ready to build until the backlog step archives it. A settings row closes only after the setting is read back.
- Who. Whoever must act now. `agent`: any agent may pick it up. `maintainer`: it needs the maintainer, for example a secret, an account setting or a call on taste. A row set to `maintainer` only for a policy decision goes back to `agent` once that decision is written down, for example in AGENTS.md.
- Row bar. A Description is at most two sentences: what the item is and why it matters. Detail goes in the linked issue or decision record, or in the notes file when the row has neither. A Next step names the condition to check, not a snapshot of today: "update the branch if it conflicts with main", not "it is behind main".
- Public. This file is public. It never holds an unfixed security issue, a private link, personal data or a local path. People appear only by @handle.
- Seeding. A backlog PR from `main` may add or re-plan many rows at once. It follows every other rule here.
- Asking for work. Open a GitHub issue. Accepted issues become rows that cite the issue number. The board holds planned work: ours, plus accepted issues.
- Outside pull requests. An outside PR never edits a row while it is open. At merge, the maintainer's squash message adds `Closes: ST-12`, and the next backlog step archives the row with the PR and credits the @handle. Before starting a row, check for an open PR that links its issue, and review that PR instead. Open PRs are reviewed before the board's next item.
