---
name: backlogs
description: Set up or keep a repository's in-repo backlog (three project-named Markdown files written only by a backlog step after merges, with Closes trailers in PRs). Use when asked to add a backlog to a repo, move a backlog into one, run the backlog step, or write a PR's Closes line. Not for Linear tickets or any other tracker.
license: MIT
---

Three files per repo, named for the project: `<project>-backlog.md` (open work), `<project>-archive.md` (closed work), `<project>-notes.md` (facts git can't show). Copy them from [assets/](assets/) and replace `<project>` and `<PREFIX>`.

- Only the maintainer's backlog-sync PRs (titled `chore(backlog):`) edit them, from fresh `main`, one open at a time. The rule belongs to the role, not the title. A feature PR or contributor PR never edits them. Our own PR ends its body with `Closes: <PREFIX>-12`, or `Closes: none`. An outside PR is never matched to a row while it is open: the maintainer adds `Closes: <PREFIX>-12` to the squash message at merge.
- After merge, move the row to the archive with the real PR and commit. IDs are permanent and never reused. The prefix is two or three capital letters.
- Position is the order, except that a Features table's order ranks Ready to build. Sections are status: In progress, Blocked, Ready to build, Needs definition.
- An optional `## Features` table (after `Next ID`, before In progress) lists which open rows serve each feature, in its Rows cell. Infrastructure, supply-chain safety, CI reliability, proofs and docs can all be features. Every open row should belong to one; an unlisted row is the exception. For each new or split row, add its ID to its feature's Rows, or leave it out on purpose. The maintainer reviews features; agents manage rows. A `chore(backlog):` PR that adds, changes, reorders or finishes a feature starts its body with a "Features for review" list, and a feature is archived only after the maintainer confirms its Done when held. The table's row order is the priority, set by the maintainer with each session, and Ready to build rows follow it apart from linked dependencies; reordering goes in the same list. A missing section is valid; the format stays 3.
- The files are public: no private links, personal data or local paths.
- A Description is at most two sentences, with detail in the linked issue or decision record, or in the notes file when the row has neither. A Next step names a condition to check, not a snapshot. Each file keeps its `<!-- backlog-format: 3 -->` line.

Details and moving an old backlog in: [README.md](README.md).

Starting from nothing, or moving an existing backlog in: [HOW-TO-START.md](HOW-TO-START.md).
