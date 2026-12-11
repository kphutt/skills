<!-- backlog-format: 4 -->
# skills notes

What git can't show: facts, and dated decisions, that are not a how-to (those go in `AGENTS.md` or `CONTRIBUTING.md`). A design decision with long reasoning still gets its own decision record, and its line here links to it. Only the maintainer's backlog-sync PRs (titled `chore(backlog):`) edit this file.

- **Each skill with open work keeps its own backlog in its folder.** Its three files are `skills/<name>/<name>-backlog.md`, `-archive.md` and `-notes.md`, with the skill's own prefix. A skill with no work yet has no backlog files. This file's backlog holds only work for the whole repo.
- **A moved row leaves a stub in this archive.** The check needs every ID up to the highest to be in this backlog or this archive, so each row moved to a skill's backlog is archived here with a pointer to its new ID. Its work is still open.

## Decisions

- 2026-12-10. Decision: SK-44 goes at the top of Ready to build, above SK-16. Data: #67 merged without the mutation proof the closed-loop merge gate asks for, because the repo has no Python mutation tool or written rule for a hand pass. Cost accepted: SK-16 and SK-15 each wait one row longer. Revisit: when SK-44 merges.
- 2026-12-10. Decision: SK-16 and SK-15 go at the top of Ready to build, SK-16 first. Data: their specs merged in #60; both are steps of the v0.1 plan, the first release this board links; SK-15's Done when needs ship-text's files, which ST-1 has not moved yet, and SK-16's needs nothing. Cost accepted: SK-7 to SK-41 each wait two rows longer. Revisit: when ST-1 merges or the v0.1 plan changes.

## Prefix registry

Every backlog in the repo, with its prefix. A prefix is used by one project only. `python skills/backlogs/scripts/check_all_backlogs.py skills` checks this table against the backlog files in the tree, then checks each backlog.

| Project | Prefix | Backlog |
|---|---|---|
| skills | SK | [skills-backlog.md](skills-backlog.md) |
| ship-text | ST | [skills/ship-text/ship-text-backlog.md](skills/ship-text/ship-text-backlog.md) |
| backlogs | BL | [skills/backlogs/backlogs-backlog.md](skills/backlogs/backlogs-backlog.md) |
| make-public | MP | [skills/make-public/make-public-backlog.md](skills/make-public/make-public-backlog.md) |
| release-notes | RN | [skills/release-notes/release-notes-backlog.md](skills/release-notes/release-notes-backlog.md) |

## SKILL.md front matter evidence

Gathered 2026-11-28 for SK-37. It lists what each file uses today, nothing more.

- **What each current file uses.** All five `SKILL.md` files open with the same three fields, in the same order, and no others:

  | File | `name` | `description` | `license` |
  |---|---|---|---|
  | `skills/backlogs/SKILL.md` | line 2 | line 3 | line 4, `MIT` |
  | `skills/comments/SKILL.md` | line 2 | line 3 | line 4, `MIT` |
  | `skills/make-public/SKILL.md` | line 2 | line 3 | line 4, `MIT` |
  | `skills/readme-format/SKILL.md` | line 2 | line 3 | line 4, `MIT` |
  | `skills/release-notes/SKILL.md` | line 2 | line 3 | line 4, `MIT` |

- **Where they differ.** Only in the description text, whose length runs from 254 to 404 characters. No file has `metadata`, so no skill states a version in front matter, although [the v0.1 plan](docs/plans/ship-text-v0.1-release.md) puts the version there. ship-text has no `SKILL.md` in this repo yet (ST-1 in its backlog).
- **The outside format.** [README.md](README.md) line 9 says each `SKILL.md` is "in the open Agent Skills format". This repo has not yet checked that format's fields against its own source; SK-37 starts with that.

## Backlog templates

Files named like a backlog that are templates a kit ships, not boards.

| Template |
|---|
| [skills/backlogs/assets/project-backlog.md](skills/backlogs/assets/project-backlog.md) |
| [skills/backlogs/assets/quick-backlog.md](skills/backlogs/assets/quick-backlog.md) |
| [skills/make-public/assets/make-public-backlog.md](skills/make-public/assets/make-public-backlog.md) |

## IDs moved on 2026-11-28

Rows that moved from this backlog to a skill's backlog, whole, with a new ID. Each old ID is archived here as a stub that points to the new one.

| Old ID | New ID | Backlog |
|---|---|---|
| SK-4 | ST-1 | ship-text |
| SK-6 | ST-2 | ship-text |
| SK-9 | BL-1 | backlogs |
| SK-10 | MP-1 | make-public |
| SK-11 | MP-2 | make-public |
| SK-12 | BL-2 | backlogs |
| SK-13 | BL-3 | backlogs |
| SK-17 | ST-3 | ship-text |
| SK-18 | ST-4 | ship-text |
| SK-19 | ST-5 | ship-text |
| SK-21 | ST-6 | ship-text |
| SK-22 | ST-7 | ship-text |
| SK-23 | ST-8 | ship-text |
| SK-24 | ST-9 | ship-text |
| SK-25 | ST-10 | ship-text |
| SK-26 | ST-11 | ship-text |
| SK-28 | BL-4 | backlogs |
| SK-30 | ST-12 | ship-text |
