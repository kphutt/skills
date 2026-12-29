<!-- backlog-format: 4 -->
# precedent archive

Closed work, newest first. Open work is in [precedent-backlog.md](precedent-backlog.md). Only the maintainer's backlog-sync PRs (titled `chore(backlog):`) edit this file. The Release column is optional: a repo that does not tag releases leaves it out.

| # | Closed | Item | What wrapped up | Shipped in |
|---|---|---|---|---|
| <a id="pre-2"></a>PRE-2 | 2026-12-28 | Test a separate check on whether Precedent's advice is worth acting on | Dropped before any run. The test needs a judge that can tell needless advice from useful advice, and two sets of AI judges gave very different counts of it: 10 of 19 plans and 3 of 19. The idea stays in the notes. | [#229](https://github.com/kphutt/skills/pull/229) ([47d9cce](https://github.com/kphutt/skills/commit/47d9ccefae19bafaf041ae086bbc13afec7ffdb7)) |
| <a id="pre-1"></a>PRE-1 | 2026-12-27 | Make Precedent search more than once, and open a page, before it says it found nothing better | Precedent must run at least 3 searches and open at least 3 pages before it may say "nothing better", and it lists them. If it can't, the answer says so. | [#218](https://github.com/kphutt/skills/pull/218) ([ae32c26](https://github.com/kphutt/skills/commit/ae32c264a5580c836891a51c6a808197d5237fa2)) |
