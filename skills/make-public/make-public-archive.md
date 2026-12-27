<!-- backlog-format: 4 -->
# make-public archive

Closed work, newest first. Open work is in [make-public-backlog.md](make-public-backlog.md). Only the maintainer's backlog-sync PRs (titled `chore(backlog):`) edit this file. The Release column is optional: a repo that does not tag releases leaves it out.

| # | Closed | Item | What wrapped up | Shipped in |
|---|---|---|---|---|
| <a id="mp-11"></a>MP-11 | 2026-12-26 | Exit 2, not 1, when the readiness scan's input is broken | A script that calls the scan can tell "found something" (1) from "could not run" (2) for a bad pattern, a missing or unreadable folder, and a words file inside the repo. MP-15 holds the three cases left. | [#202](https://github.com/kphutt/skills/pull/202) ([14ffe26](https://github.com/kphutt/skills/commit/14ffe26745f0848a16db77c60fc2b50f0cd6bee3)) |
| <a id="mp-12"></a>MP-12 | 2026-12-24 | Scan commit and tag messages for secrets | The kit has a command that gives gitleaks every commit and tag message. It fails if git stops partway. | [#183](https://github.com/kphutt/skills/pull/183) ([67ef9d0](https://github.com/kphutt/skills/commit/67ef9d084067800ef3d888b491f959844d908413)) |
| <a id="mp-10"></a>MP-10 | 2026-12-24 | Find private text the scan and the gate still miss | The scan and the gate find a term that starts or ends with a mark, and home folders in capitals, with accents, with no slash at the end or after a compiler flag. The gaps left are listed in the second pull request. | [#179](https://github.com/kphutt/skills/pull/179) ([f733167](https://github.com/kphutt/skills/commit/f7331673bb6d558eb988aed0eadff61ad52fc4f4)), [#181](https://github.com/kphutt/skills/pull/181) ([f43d0a7](https://github.com/kphutt/skills/commit/f43d0a7304008283c923c7ad93a388e537fe9fc2)) |
| <a id="mp-9"></a>MP-9 | 2026-12-24 | Scan pull request commits and read run logs before going public | The kit fetches the commits GitHub keeps for each pull request before a scan, and says to read or delete old workflow runs. | [#178](https://github.com/kphutt/skills/pull/178) ([b3fe440](https://github.com/kphutt/skills/commit/b3fe4403d261cc9acd8ad0a45a8698c07456f6e9)) |
| <a id="mp-8"></a>MP-8 | 2026-12-24 | Make the readiness scan read pull request commits and review comments | With `--github`, the scan reads the comments on lines of code. If the clone lacks a pull request's last commit, it exits 2 and prints the fetch command. | [#173](https://github.com/kphutt/skills/pull/173) ([25cc1db](https://github.com/kphutt/skills/commit/25cc1dbbe1f6b193e75244c58a20f2063337ad78)), [#177](https://github.com/kphutt/skills/pull/177) ([e9e6431](https://github.com/kphutt/skills/commit/e9e64317ef8bb952861e6c97b807908a633f0c87)) |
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
