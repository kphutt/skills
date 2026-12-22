<!-- backlog-format: 4 -->
# backlogs archive

Closed work, newest first. Open work is in [backlogs-backlog.md](backlogs-backlog.md). Only the maintainer's backlog-sync PRs (titled `chore(backlog):`) edit this file. The Release column is optional: a repo that does not tag releases leaves it out.

| # | Closed | Item | What wrapped up | Shipped in |
|---|---|---|---|---|
| <a id="bl-48"></a>BL-48 | 2026-12-19 | Give each human gate one home, in the row that waits on it | A row with Who `maintainer` starts its Next step with `Ask: ` or `Missing: ` and the one thing the maintainer must do, any other row that waits on the maintainer names that row's ID, and an index line copies its row's ask. `check_backlog.py` prints a `check:` note for each break and never changes the exit code. Measured across 12 backlogs in 11 repos, 9 rows in 3 repos had a Who that disagreed with their text. | [#102](https://github.com/kphutt/skills/pull/102) ([882d6d2](https://github.com/kphutt/skills/commit/882d6d228b3f6973ddeae7a3e2ccb5c58b0abe29)) |
| <a id="bl-47"></a>BL-47 | 2026-12-19 | Make each repo record its own kit version | The template's rules block carries a source line naming the kit commit it was copied from, and `check_backlog.py` holds the sha256 of that block and of its own text and fails a copy that differs, unless the repo declares a Local edit. Measured across 12 backlogs in 11 repos, only 2 of 11 repos stated a kit commit and both were wrong. | [#100](https://github.com/kphutt/skills/pull/100) ([6ce1c80](https://github.com/kphutt/skills/commit/6ce1c806a99579ad68d7486b1ac56a225b701df3)) |
| <a id="bl-45"></a>BL-45 | 2026-12-11 | Run the copyable backlog-check tests fast enough for a commit hook | `test_check_backlog.py` calls the script in process and, copied alone, takes 6.1 s for its 784 tests, against 51.3 s before on the same machine. A mutation run takes 12.8 s per mutant per worker, against 63 s before, and kills the same 41 of 43 mutants on the lines it was compared on. | [#81](https://github.com/kphutt/skills/pull/81) ([4ddf072](https://github.com/kphutt/skills/commit/4ddf072f372d2b7a78ec60646fa653793b2b478d)) |
| <a id="bl-44"></a>BL-44 | 2026-12-11 | Split the backlog check's tests into a copyable script-only file and a kit-layout file | `test_check_backlog.py` needs only `check_backlog.py` beside it and passes copied alone (784 tests); the 17 tests that read kit or sibling-skill files moved to `test_kit_layout.py`, whose copy test runs the check on every push. A repo that copies the tests asked for it; this sync added and archived the row. | [#77](https://github.com/kphutt/skills/pull/77) ([4f116b9](https://github.com/kphutt/skills/commit/4f116b94aeb6864345f9001424e0dff6bc7e7f8c)) |
| <a id="bl-15"></a>BL-15 | 2026-12-10 | Make a cold reader able to start the top row, and check what a script can see | HOW-TO-START has a resume test, and `check_backlog.py` fails a top In progress row with no PR or no condition in its Next step, and a top Ready to build row with no PR, path or link. A follow-up fix, [#67](https://github.com/kphutt/skills/pull/67) ([7a2a16e](https://github.com/kphutt/skills/commit/7a2a16eecf5d63dfab6f7f26f5096ee834b7444f)), stopped a prose slash such as "and/or" from counting as a path. | [#65](https://github.com/kphutt/skills/pull/65) ([1fb2878](https://github.com/kphutt/skills/commit/1fb2878b5d2519cc84b2b6ea790ba23c9d34d5db)) |
| <a id="bl-2"></a>BL-2 | 2026-11-28 | Use `<PREFIX>` for every example ID in the backlogs kit | HOW-TO-START's example now uses `<PREFIX>`, and a test project name is now a neutral one. | [#27](https://github.com/kphutt/skills/pull/27) ([ec4473e](https://github.com/kphutt/skills/commit/ec4473e13f3fd1ab969871527f25da3a93dff9de)) |

<!-- sample
Sample row (copy it for the first closed item; its anchor is the lowercase ID):

| <a id="bl-1"></a>BL-1 | YYYY-MM-DD | Item | One plain line on what changed. | [#NNN](https://github.com/kphutt/skills/pull/NNN) ([abc1234](https://github.com/kphutt/skills/commit/<full-hash>)) |

Work with no PR names where the change can be seen, for example "Repository settings,
read back on YYYY-MM-DD".
-->
