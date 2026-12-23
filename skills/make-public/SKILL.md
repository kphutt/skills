---
name: make-public
description: Take a git repository from private to public from standalone components, running the irreversible checks first (full-history secret scan, personal email, personal data, private paths, private tracker IDs, employer names, PR and issue text). Use when asked to make a repo public, prepare one for going public, or check whether one is ready. Never changes visibility itself, because the maintainer makes that call.
license: MIT
---

A repo going public exposes its whole history, so every scan covers all refs. Never change visibility. Report findings and stop.

1. Fetch the commits GitHub keeps for pull requests, which a normal clone leaves out: `git -C <path> fetch origin '+refs/pull/*/head:refs/remotes/pull/*'`. `<path>` is the repository to check, here and below.
2. Run `python scripts/public_readiness.py --repo <path>` (`--help` first). Add `--words FILE` (private terms, kept outside the repo), `--id-pattern REGEX` and `--github OWNER/REPO`. Exit 0 is clean, 1 a finding, 2 a check not run, which is never a pass. `(+N more)` means other commits hold the same text: list and read each one, as "History decision" in the playbook shows. Only the maintainer may accept a finding.
3. Run `gitleaks git --log-opts="--all --remerge-diff" <path>` with git 2.35 or newer. The script does not do this scan. "0 commits scanned" means it did not run, even with exit 0.
4. Also need: README, LICENSE, PR and issue text review, a read of the logs and artifacts of past workflow runs (or delete those runs), and a history decision. A personal email in commits can only be fixed before the switch. A rewrite fixes it on branches and tags but not in a pull request's commits: see "History decision" in the playbook. After any rewrite, repeat steps 1 to 3: the rewrite changed your local copies of those commits, not GitHub's, so a scan without a new fetch can wrongly say clean. No scan finds a commit that a force-push or a rewrite replaced, and GitHub can still show it to anyone who has its SHA, so report that limit with a clean result. Report too that the script does not read text added while resolving a merge conflict, or read that text as the top of the playbook shows.
5. Use [assets/make-public-backlog.md](assets/make-public-backlog.md) for the components as rows.

Playbook: [README.md](README.md).
