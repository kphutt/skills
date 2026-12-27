---
name: make-public
description: Take a git repository from private to public from standalone components, running the irreversible checks first (full-history secret scan, personal email, personal data, private paths, private tracker IDs, employer names, PR and issue text). Use when asked to make a repo public, prepare one for going public, or check whether one is ready. Never changes visibility itself, because the maintainer makes that call.
license: MIT
---

A repo going public exposes its whole history, and the scans read only part of it (the README's first section says what). Never call the repo ready on a clean scan alone: say that a person must look at the rest. Never change visibility. Report findings and stop.

1. Fetch the commits GitHub keeps for pull requests, which a normal clone lacks: `git -C <path> fetch origin "+refs/pull/*/head:refs/remotes/origin/pull/*"`.
2. Run `python scripts/public_readiness.py --repo <path>` (`--help` first). If `python` is not found, try `python3`. Add `--words FILE` (private terms, kept outside the repo), `--id-prefix PREFIX` for each private tracker prefix (`ABC` for `ABC-12`) and `--github OWNER/REPO`. Add `--allow-email ADDRESS` only for an address the maintainer chose to publish, and `--allow-path PATH` only for a path finding that is not private. Exit 0 is clean, 1 a finding, 2 a check not run, which is never a pass.
3. In `<path>`, run `git fsck`, which must exit 0 (the README says what to do about an old malformed header), then both commands in the README's Full-history secret scan: one reads files, the other commit and tag messages, except that of a tag that only another tag points to. The script does neither.
4. Also need: README, LICENSE, PR and issue text review, and a history decision. A personal email in commits can only be fixed by a rewrite before the switch, and a rewrite does not reach the commits GitHub keeps for pull requests. After a rewrite, repeat steps 1 to 3.
5. Past workflow runs go public with their logs and artifacts. Say that a person must read them or delete the runs.
6. Use [assets/make-public-backlog.md](assets/make-public-backlog.md) for the components as rows. Keep the going-public rows outside the repo, since the switch publishes old versions too.

Playbook: [README.md](README.md).
