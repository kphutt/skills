<!-- backlog-format: 3 -->
# skills notes

What git can't show: facts that are neither a decision (those go in `docs/decisions/`) nor a how-to (those go in `AGENTS.md` or `CONTRIBUTING.md`). Written only by the backlog step.

- **Each skill with open work keeps its own backlog in its folder.** Its three files are `skills/<name>/<name>-backlog.md`, `-archive.md` and `-notes.md`, with the skill's own prefix. A skill with no open work has no backlog files. This file's backlog holds only work for the whole repo.
- **A moved row leaves a stub in this archive.** The check needs every ID up to the highest to be in this backlog or this archive, so each row moved to a skill's backlog is archived here with a pointer to its new ID. Its work is still open.

## Prefix registry

Every backlog in the repo, with its prefix. A prefix is used by one project only. `python skills/backlogs/scripts/check_all_backlogs.py skills` checks this table against the backlog files in the tree, then checks each backlog.

| Project | Prefix | Backlog |
|---|---|---|
| skills | SK | [skills-backlog.md](skills-backlog.md) |
| ship-text | ST | [skills/ship-text/ship-text-backlog.md](skills/ship-text/ship-text-backlog.md) |
| backlogs | BL | [skills/backlogs/backlogs-backlog.md](skills/backlogs/backlogs-backlog.md) |
| make-public | MP | [skills/make-public/make-public-backlog.md](skills/make-public/make-public-backlog.md) |

## Backlog templates

Files named like a backlog that are templates a kit ships, not boards.

| Template |
|---|
| [skills/backlogs/assets/project-backlog.md](skills/backlogs/assets/project-backlog.md) |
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
