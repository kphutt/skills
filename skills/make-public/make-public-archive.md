<!-- backlog-format: 4 -->
# make-public archive

Closed work, newest first. Open work is in [make-public-backlog.md](make-public-backlog.md). Only the maintainer's backlog-sync PRs (titled `chore(backlog):`) edit this file. The Release column is optional: a repo that does not tag releases leaves it out.

| # | Closed | Item | What wrapped up | Shipped in |
|---|---|---|---|---|
| <a id="mp-3"></a>MP-3 | 2026-12-23 | Read the private terms file the way the commit gate does | The readiness scan reads the terms file by the commit gate's rules, and a finding names the line of that file. | [#156](https://github.com/kphutt/skills/pull/156) ([efd4e69](https://github.com/kphutt/skills/commit/efd4e6908fda6091a18ae05b8da6b74a5368836b)) |
| <a id="mp-4"></a>MP-4 | 2026-12-23 | Never print a private term from the readiness scan | A finding shows where a private term is and which line of the terms file it matched, never the term. | [#156](https://github.com/kphutt/skills/pull/156) ([efd4e69](https://github.com/kphutt/skills/commit/efd4e6908fda6091a18ae05b8da6b74a5368836b)) |
| <a id="mp-6"></a>MP-6 | 2026-12-23 | Say which make-public components need GitHub | Nine components of the kit name GitHub in their `Needs:` line. | [#147](https://github.com/kphutt/skills/pull/147) ([3c7f127](https://github.com/kphutt/skills/commit/3c7f127b8be4b7c6117479d12cb0d6c256bc85c0)) |
| <a id="mp-5"></a>MP-5 | 2026-12-23 | Name the scan flag for an email address you chose to publish | The kit names the scan's `--allow-email` option for an address you chose to publish. | [#147](https://github.com/kphutt/skills/pull/147) ([3c7f127](https://github.com/kphutt/skills/commit/3c7f127b8be4b7c6117479d12cb0d6c256bc85c0)) |
| <a id="mp-1"></a>MP-1 | 2026-12-23 | Reword make-public's license text as advice to the reader | The kit tells the reader to pick a license and record why. It no longer says "the choice is still open". | [#146](https://github.com/kphutt/skills/pull/146) ([7ff7778](https://github.com/kphutt/skills/commit/7ff777855f95da1be007ef982cab521331b3d47c)) |

<!-- sample
Sample row (copy it for the first closed item; its anchor is the lowercase ID):

| <a id="mp-1"></a>MP-1 | YYYY-MM-DD | Item | One plain line on what changed. | [#NNN](https://github.com/kphutt/skills/pull/NNN) ([abc1234](https://github.com/kphutt/skills/commit/<full-hash>)) |

Work with no PR names where the change can be seen, for example "Repository settings,
read back on YYYY-MM-DD".
-->
