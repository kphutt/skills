---
name: backlogs
description: Set up or keep a repository's in-repo backlog (three project-named Markdown files that only the maintainer's backlog-sync PRs (titled `chore(backlog):`) edit, with Closes trailers in PRs). Use when asked to add a backlog to a repo, move a backlog into one, run the backlog step, or write a PR's Closes line. Not for tickets in another tracker.
license: MIT
---

Three files per repo, named for the project: `<project>-backlog.md` (open work), `<project>-archive.md` (closed work), `<project>-notes.md` (facts git can't show). Copy them from [assets/](assets/) and fill in the placeholders that [step 2 of the setup](HOW-TO-START.md#steps-for-every-path) lists.

- Only the maintainer's backlog-sync PRs (titled `chore(backlog):`) edit them, from fresh `main`, one open at a time. The rule belongs to the role, not the title. A feature PR or contributor PR never edits them. Our own PR ends its body with `Closes: <PREFIX>-12`, or `Closes: none, <reason>`. An outside PR is never matched to a row while it is open: the maintainer adds `Closes: <PREFIX>-12` to the squash message at merge.
- After merge, move the row to the archive with the real PR and commit. A row that will not be built is archived too, never deleted: What wrapped up starts with `Dropped:` and the reason, and Shipped in reads `Not built`. IDs are permanent and never reused. The prefix is two or three capital letters.
- After each finished item, check that the next few rows are still needed, still the most useful and in the right order. Post any change as a `Next rows:` comment on the merged PR, for the next sync PR to make.
- Position is the order, except that a Features table's order ranks Ready to build. Sections are status: In progress, Blocked, Ready to build, Needs definition.
- An optional `## Features` table (after `Next ID`, before In progress) lists which open rows serve each feature, in its Rows cell. Any outcome can be a feature. With the table, every open row is listed under exactly one feature, and a Rows cell lists only open rows. The maintainer sets their order; agents manage the features and rows. See the Features section of HOW-TO-START for the rules. A missing section is valid.
- An optional `## On hold` section (after Needs definition) parks work until the maintainer says go. It is not Blocked, and agents never pick its rows. The rules are in the On hold section of HOW-TO-START. A missing section is valid.
- An optional `## Needs the maintainer` section (after `Next ID`, above In progress) lists every open row whose Who is `maintainer`, one line each, `- <ID>: <what they must do>`, or `- none`. It is an index: Who and the row's own section stay the source of truth. Who is `maintainer` only when the maintainer must act now: a reserved action, or a decision that blocks ready work and that data cannot settle. A row the maintainer parked in On hold counts, since only they can move it out. A row parked under a recorded Deferred line with a reopen trigger has Who `agent`, even in On hold, and its Next step names the line as `Deferred line of <date>`, a date the notes file has. When the trigger fires, the agent sets Who to `maintainer` and lists the row. A choice no data ranks becomes a Dial or Deferred line (Who `agent`), unless deferring it would block ready work (a decision row, Who `maintainer`), and a wording approval is settled by review (Who `agent`). A missing section is valid unless an index line sits under another heading.
- A design question is a Needs definition row whose Next step starts `Missing:`.
- The files are public: no private links, personal data or local paths.
- A Description is at most two sentences, with detail in the linked issue or decision record, or in the notes file when the row has neither. A Description may not promise more than its Done when checks. Split the rest into rows of their own, and name them. A Next step names a condition to check, not a snapshot. Each file keeps its `<!-- backlog-format: 4 -->` line.

Details and moving an old backlog in: [README.md](README.md).

Starting from nothing, or moving an existing backlog in: [HOW-TO-START.md](HOW-TO-START.md).

One person and one AI in a single sitting: the one-file [quick backlog](assets/quick-backlog.md), explained in HOW-TO-START.
