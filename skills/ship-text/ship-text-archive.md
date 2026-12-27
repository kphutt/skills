<!-- backlog-format: 4 -->
# ship-text archive

Closed work, newest first. Open work is in [ship-text-backlog.md](ship-text-backlog.md). Only the maintainer's backlog-sync PRs (titled `chore(backlog):`) edit this file. The Release column is optional: a repo that does not tag releases leaves it out.

| # | Closed | Item | What wrapped up | Shipped in |
|---|---|---|---|---|
| <a id="st-15"></a>ST-15 | 2026-12-26 | Audit ship-text against the rule that a kit works for anyone | All 41 files were read, and the audit is in the notes. Three gaps were fixed at once, such as a command that a Mac doesn't have, and the rest are in ST-14 and ST-19. | [#204](https://github.com/kphutt/skills/pull/204) ([52eced8](https://github.com/kphutt/skills/commit/52eced8667a3e6df8aab5fe1a573cf890b21b383)) |
| <a id="st-18"></a>ST-18 | 2026-12-26 | Run the claim check on this repo's own skill pages | Two helpers called 95 statements on twelve pages false. We checked each one, and the 53 that were false are corrected. | [#203](https://github.com/kphutt/skills/pull/203) ([a5e3ee6](https://github.com/kphutt/skills/commit/a5e3ee67110dd2bfe0a062c0bbfe74934f283c20)) |
| <a id="st-4"></a>ST-4 | 2026-12-26 | Flag the user's own private names in a draft | A round stops before the lint when the draft holds a name from your private list. It gives the line, never the name. | [#199](https://github.com/kphutt/skills/pull/199) ([a838fcd](https://github.com/kphutt/skills/commit/a838fcd0b79321da2233c5b641e025c77f555361)) |
| <a id="st-17"></a>ST-17 | 2026-12-24 | Count ship-text's three rounds for each draft | A new run folder next to the old one no longer gives the same draft three more rounds. | [#188](https://github.com/kphutt/skills/pull/188) ([0e80286](https://github.com/kphutt/skills/commit/0e80286b189bb084c823011cbc28799917db2055)) |
| <a id="st-3"></a>ST-3 | 2026-12-24 | Report a skipped reviewer in the first line of ship-text's report | When a reader gave no usable answer, the first line of the summary and of the report says so and names the reader. | [#184](https://github.com/kphutt/skills/pull/184) ([fc29015](https://github.com/kphutt/skills/commit/fc29015c7af0003126ef8fe23bfa69c24fe810ff)) |
| <a id="st-12"></a>ST-12 | 2026-12-23 | Publish ship-text | The kit is public, and a fresh project can copy it. On 2026-12-24 the README's one copy command put it in a new project, and its lint ran there and exited 0. | [#174](https://github.com/kphutt/skills/pull/174) ([0f7359f](https://github.com/kphutt/skills/commit/0f7359f93263d6c191ebb656f5dfafdc7a0deb53)) |
| <a id="st-7"></a>ST-7 | 2026-12-23 | Review the edits ship-text makes after its last round | The report now says when the final text changed after the last round: `The final text changed after round N. Nobody reviewed that change.` | [#174](https://github.com/kphutt/skills/pull/174) ([0f7359f](https://github.com/kphutt/skills/commit/0f7359f93263d6c191ebb656f5dfafdc7a0deb53)) |
| <a id="st-1"></a>ST-1 | 2026-12-23 | Move ship-text's skill files into this repo | `SKILL.md`, the round script, the lint, the Vale style and their tests are in `skills/ship-text/`, and nothing in them points at a private path. | [#174](https://github.com/kphutt/skills/pull/174) ([0f7359f](https://github.com/kphutt/skills/commit/0f7359f93263d6c191ebb656f5dfafdc7a0deb53)) |

<!-- sample
Sample row (copy it for the first closed item; its anchor is the lowercase ID):

| <a id="st-1"></a>ST-1 | YYYY-MM-DD | Item | One plain line on what changed. | [#NNN](https://github.com/kphutt/skills/pull/NNN) ([abc1234](https://github.com/kphutt/skills/commit/<full-hash>)) |

Work with no PR names where the change can be seen, for example "Repository settings,
read back on YYYY-MM-DD".
-->
