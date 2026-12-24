<!-- backlog-format: 4 -->
# ship-text archive

Closed work, newest first. Open work is in [ship-text-backlog.md](ship-text-backlog.md). Only the maintainer's backlog-sync PRs (titled `chore(backlog):`) edit this file. The Release column is optional: a repo that does not tag releases leaves it out.

| # | Closed | Item | What wrapped up | Shipped in |
|---|---|---|---|---|
| <a id="st-12"></a>ST-12 | 2026-12-23 | Publish ship-text | The kit is public, and a fresh project can copy it. On 2026-12-24 the README's one copy command put it in a new project, and its lint ran there and exited 0. | [#174](https://github.com/kphutt/skills/pull/174) ([0f7359f](https://github.com/kphutt/skills/commit/0f7359f93263d6c191ebb656f5dfafdc7a0deb53)) |
| <a id="st-7"></a>ST-7 | 2026-12-23 | Review the edits ship-text makes after its last round | The report now says when the final text changed after the last round: `The final text changed after round N. Nobody reviewed that change.` | [#174](https://github.com/kphutt/skills/pull/174) ([0f7359f](https://github.com/kphutt/skills/commit/0f7359f93263d6c191ebb656f5dfafdc7a0deb53)) |
| <a id="st-1"></a>ST-1 | 2026-12-23 | Move ship-text's skill files into this repo | `SKILL.md`, the round script, the lint, the Vale style and their tests are in `skills/ship-text/`, and nothing in them points at a private path. | [#174](https://github.com/kphutt/skills/pull/174) ([0f7359f](https://github.com/kphutt/skills/commit/0f7359f93263d6c191ebb656f5dfafdc7a0deb53)) |

<!-- sample
Sample row (copy it for the first closed item; its anchor is the lowercase ID):

| <a id="st-1"></a>ST-1 | YYYY-MM-DD | Item | One plain line on what changed. | [#NNN](https://github.com/kphutt/skills/pull/NNN) ([abc1234](https://github.com/kphutt/skills/commit/<full-hash>)) |

Work with no PR names where the change can be seen, for example "Repository settings,
read back on YYYY-MM-DD".
-->
