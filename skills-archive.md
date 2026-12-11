<!-- backlog-format: 4 -->
# skills archive

Closed work, newest first. Open work is in [skills-backlog.md](skills-backlog.md). Written only by the backlog step.

| # | Closed | Item | What wrapped up | Shipped in |
|---|---|---|---|---|
| <a id="sk-44"></a>SK-44 | 2026-12-11 | Add a Python mutation tool behind one committed command | `scripts/mutation/mutate.py` mutation-tests the lines a branch changed in one Python file with poodle 1.4.0, on Windows and on Linux. Its Decision and Dial lines are in the notes. | [#71](https://github.com/kphutt/skills/pull/71) ([67cac76](https://github.com/kphutt/skills/commit/67cac76276e3b5c719543ecf300aa27c2cc60061)) |
| <a id="sk-31"></a>SK-31 | 2026-12-11 | Make the repo public | The repo is public, and its page shows the README and this board. No PR carried it: the repository setting was read back on 2026-12-11, when `gh api repos/kphutt/skills` returned `"visibility": "public"`. | The repository setting, read back 2026-12-11 |
| <a id="sk-5"></a>SK-5 | 2026-12-10 | Package once, install anywhere | One kit installs with one command in two AI tools, and the README gives that command. The rest of the row's description stays open: the version in `metadata` is SK-16 and the format check on every push is SK-37. | [#63](https://github.com/kphutt/skills/pull/63) ([3aa23e9](https://github.com/kphutt/skills/commit/3aa23e9767e9f3e20130f6e0e9ad67f2f4891f7f)) |
| <a id="sk-3"></a>SK-3 | 2026-12-10 | Write the four specs the v0.1 plan needs before any build work | The four specs are in `docs/designs/`, and SK-15, SK-16, ST-3 and ST-4 now build from them. | [#60](https://github.com/kphutt/skills/pull/60) ([120cfda](https://github.com/kphutt/skills/commit/120cfdad1fb3364706a7c9ba9d64649eeec289c3)) |
| <a id="sk-42"></a>SK-42 | 2026-12-10 | Add the work-audit kit | `skills/work-audit/` audits finished work for what review missed, and the repo README lists it. Its PR had no row, so this sync added and archived one. | [#58](https://github.com/kphutt/skills/pull/58) ([adef467](https://github.com/kphutt/skills/commit/adef467417b93da532d8c6d3c52ed4e6a5be3856)) |
| <a id="sk-14"></a>SK-14 | 2026-11-29 | Run the backlog check in this repo's commit gate | `.pre-commit-config.yaml` runs `check_all_backlogs.py skills` on every commit. | [#4](https://github.com/kphutt/skills/pull/4) ([d2d6202](https://github.com/kphutt/skills/commit/d2d62027d6760417002fd717badd0106a2d4ae4a)) |
| <a id="sk-1"></a>SK-1 | 2026-11-28 | Start the backlog | The three backlog files exist, seeded with the open work from the old boards. | [#24](https://github.com/kphutt/skills/pull/24) ([f356d43](https://github.com/kphutt/skills/commit/f356d43dd60cd1f30dac34fa61dc32bf1fa235bf)) |
| <a id="sk-36"></a>SK-36 | 2026-11-28 | Write the repo README in the readme-format order | The repo has a README in the readme-format order, and its one command was run. | [#26](https://github.com/kphutt/skills/pull/26) ([9e14c12](https://github.com/kphutt/skills/commit/9e14c12c81064d1de2753bda77868a649086910d)) |
| <a id="sk-4"></a>SK-4 | 2026-11-28 | Move ship-text's skill files into this repo | Still open: moved to the [ship-text backlog](skills/ship-text/ship-text-backlog.md) as ST-1. | Moved by [#25](https://github.com/kphutt/skills/pull/25) |
| <a id="sk-6"></a>SK-6 | 2026-11-28 | Run ship-text's reviewers inside the user's own AI tool | Still open: moved to the [ship-text backlog](skills/ship-text/ship-text-backlog.md) as ST-2. | Moved by [#25](https://github.com/kphutt/skills/pull/25) |
| <a id="sk-9"></a>SK-9 | 2026-11-28 | Make the backlogs kit agree with itself on columns | Still open: moved to the [backlogs backlog](skills/backlogs/backlogs-backlog.md) as BL-1. | Moved by [#25](https://github.com/kphutt/skills/pull/25) |
| <a id="sk-10"></a>SK-10 | 2026-11-28 | Reword make-public's license text as advice to the reader | Still open: moved to the [make-public backlog](skills/make-public/make-public-backlog.md) as MP-1. | Moved by [#25](https://github.com/kphutt/skills/pull/25) |
| <a id="sk-11"></a>SK-11 | 2026-11-28 | Fold the fixes from make-public's first real run into the kit | Still open: moved to the [make-public backlog](skills/make-public/make-public-backlog.md) as MP-2. | Moved by [#25](https://github.com/kphutt/skills/pull/25) |
| <a id="sk-12"></a>SK-12 | 2026-11-28 | Use `<PREFIX>` for every example ID in the backlogs kit | Still open: moved to the [backlogs backlog](skills/backlogs/backlogs-backlog.md) as BL-2. | Moved by [#25](https://github.com/kphutt/skills/pull/25) |
| <a id="sk-13"></a>SK-13 | 2026-11-28 | Name no hosted tracker product in the backlogs skill's description | Still open: moved to the [backlogs backlog](skills/backlogs/backlogs-backlog.md) as BL-3. | Moved by [#25](https://github.com/kphutt/skills/pull/25) |
| <a id="sk-17"></a>SK-17 | 2026-11-28 | Report a skipped reviewer in the first line of ship-text's report | Still open: moved to the [ship-text backlog](skills/ship-text/ship-text-backlog.md) as ST-3. | Moved by [#25](https://github.com/kphutt/skills/pull/25) |
| <a id="sk-18"></a>SK-18 | 2026-11-28 | Treat every ship-text draft as public | Still open: moved to the [ship-text backlog](skills/ship-text/ship-text-backlog.md) as ST-4. | Moved by [#25](https://github.com/kphutt/skills/pull/25) |
| <a id="sk-19"></a>SK-19 | 2026-11-28 | Prove every fact in a ship-text draft | Still open: moved to the [ship-text backlog](skills/ship-text/ship-text-backlog.md) as ST-5. | Moved by [#25](https://github.com/kphutt/skills/pull/25) |
| <a id="sk-21"></a>SK-21 | 2026-11-28 | Keep ship-text's output short, with the context its reader needs | Still open: moved to the [ship-text backlog](skills/ship-text/ship-text-backlog.md) as ST-6. | Moved by [#25](https://github.com/kphutt/skills/pull/25) |
| <a id="sk-22"></a>SK-22 | 2026-11-28 | Review the edits ship-text makes after its last round | Still open: moved to the [ship-text backlog](skills/ship-text/ship-text-backlog.md) as ST-7. | Moved by [#25](https://github.com/kphutt/skills/pull/25) |
| <a id="sk-23"></a>SK-23 | 2026-11-28 | Set a length budget for each kind of text | Still open: moved to the [ship-text backlog](skills/ship-text/ship-text-backlog.md) as ST-8. | Moved by [#25](https://github.com/kphutt/skills/pull/25) |
| <a id="sk-24"></a>SK-24 | 2026-11-28 | Decide whether a code-blind reviewer's unchecked claims count as findings | Still open: moved to the [ship-text backlog](skills/ship-text/ship-text-backlog.md) as ST-9. | Moved by [#25](https://github.com/kphutt/skills/pull/25) |
| <a id="sk-25"></a>SK-25 | 2026-11-28 | Decide whether to merge ship-text's playbook rules into fewer | Still open: moved to the [ship-text backlog](skills/ship-text/ship-text-backlog.md) as ST-10. | Moved by [#25](https://github.com/kphutt/skills/pull/25) |
| <a id="sk-26"></a>SK-26 | 2026-11-28 | Score ship-text against its bars | Still open: moved to the [ship-text backlog](skills/ship-text/ship-text-backlog.md) as ST-11. | Moved by [#25](https://github.com/kphutt/skills/pull/25) |
| <a id="sk-28"></a>SK-28 | 2026-11-28 | Flag a stale backlog | Still open: moved to the [backlogs backlog](skills/backlogs/backlogs-backlog.md) as BL-4. | Moved by [#25](https://github.com/kphutt/skills/pull/25) |
| <a id="sk-30"></a>SK-30 | 2026-11-28 | Publish ship-text | Still open: moved to the [ship-text backlog](skills/ship-text/ship-text-backlog.md) as ST-12. | Moved by [#25](https://github.com/kphutt/skills/pull/25) |
| <a id="sk-32"></a>SK-32 | 2026-11-27 | Stop make-public's readiness script reporting a scrub it skipped as clean | A scrub that never ran now reports as not checked, exit 2, never as clean. | [#1](https://github.com/kphutt/skills/pull/1) ([f2b6b35](https://github.com/kphutt/skills/commit/f2b6b35f91cc08c68e051ba2c69405fc5f2f6902)) |
| <a id="sk-33"></a>SK-33 | 2026-11-26 | Build the second skill | Five kits came in from drafts: make-public, readme-format, backlogs, comments and release-notes. This also settled which skill comes second. | Commit [b95adfd](https://github.com/kphutt/skills/commit/b95adfd5c255bb1cc75d15cbbe0241632dcc4fa5) |
| <a id="sk-34"></a>SK-34 | 2026-11-26 | Name the repo and pick its license | The repo is named `skills`, and its `LICENSE` file is MIT. | Commit [b95adfd](https://github.com/kphutt/skills/commit/b95adfd5c255bb1cc75d15cbbe0241632dcc4fa5), and the repository page |

<!-- sample
Sample row (copy it for the first closed item; its anchor is the lowercase ID):

| <a id="sk-1"></a>SK-1 | YYYY-MM-DD | Move the backlog into the repository | One plain line on what changed. | [#NNN](https://github.com/kphutt/skills/pull/NNN) ([abc1234](https://github.com/kphutt/skills/commit/<full-hash>)) |

Work with no PR names where the change can be seen, for example "Repository settings,
read back on YYYY-MM-DD".
-->
