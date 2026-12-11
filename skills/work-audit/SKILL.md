---
name: work-audit
description: Audit a stretch of finished work, such as PRs that already merged with clean reviews, for what review missed, and report it worst first. Checks claims against code and data, test changes, each merge's gate proofs, public text, docs against code, the backlog and the prose, and proposes shorter text with the same facts. Use when asked to audit, double-check or review work that is already done. Read-only. Not for reviewing an open PR before merge.
license: MIT
---

Read only. Report and stop. Never push, edit, comment or write to a tracker.

1. Scope: list the PRs and other actions in range. Confirm the list with `gh pr list --state merged`.
2. Private terms: read the file named by `PUBLIC_READINESS_WORDS`. Its `re:` lines are case-sensitive regular expressions; pass each to `public_readiness.py` as `--id-pattern`, without its `re:` prefix, since `--words` reads them as plain text. Check the file starts without a byte order mark before passing it to `--words`: `public_readiness.py` keeps one, and it hides the first term. If the variable is unset or the file unreadable, report the check as "not checked", never clean. Never print a matched term, and keep the scan command and its output out of anything shared: they hold the patterns and the matches.
3. Run the seven checks in [README.md](README.md#the-checks): claims, tests, merge gate, public text, docs, backlog, prose. Then the shortening pass: same facts, half the words, counts before and after.
4. Judge every finding against the source yourself. Drop what you cannot back.
5. Report: what was done, findings worst first (confirmed or plausible), prose and shortening, loose ends, not checked. Shorten the report too.

Full playbook: [README.md](README.md).
