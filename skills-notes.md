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

## SKILL.md front matter evidence

Gathered 2026-11-28 for SK-37.

- **What each current file uses.** All five `SKILL.md` files open with the same three fields, in the same order, and nothing else:

  | File | `name` | `description` | `license` |
  |---|---|---|---|
  | `skills/backlogs/SKILL.md` | line 2 | line 3 (333 characters) | line 4, `MIT` |
  | `skills/comments/SKILL.md` | line 2 | line 3 (335) | line 4, `MIT` |
  | `skills/make-public/SKILL.md` | line 2 | line 3 (417) | line 4, `MIT` |
  | `skills/readme-format/SKILL.md` | line 2 | line 3 (267) | line 4, `MIT` |
  | `skills/release-notes/SKILL.md` | line 2 | line 3 (343) | line 4, `MIT` |

- **Where they differ.** Only in the description text and its length. No file has `compatibility`, `metadata` or `allowed-tools`, so no skill states a version yet, although [the v0.1 plan](docs/plans/ship-text-v0.1-release.md) puts the version in `metadata`. ship-text has no `SKILL.md` in this repo yet (ST-1 in its backlog).
- **The outside format.** [README.md](README.md) line 9 says each `SKILL.md` is "in the open Agent Skills format". Its specification page, https://agentskills.io/specification, read on 2026-11-28, lists `name` and `description` as required, and `license`, `compatibility`, `metadata` and `allowed-tools` as optional. It limits `name` to 64 characters (lowercase letters, digits and single hyphens, matching the folder name) and `description` to 1024. This repo's standard may be stricter than that format, never looser.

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
