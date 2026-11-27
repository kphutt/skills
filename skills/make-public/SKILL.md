---
name: make-public
description: Take a git repository from private to public from standalone components, running the irreversible checks first (full-history secret scan, personal email, personal data, private paths, private tracker IDs, employer names, PR and issue text). Use when asked to make a repo public, prepare one for going public, or check whether one is ready. Never changes visibility itself: the maintainer makes that call.
license: MIT
---

A repo going public exposes its whole history, so every scan covers all refs. Never change visibility. Report findings and stop.

1. Run `python scripts/public_readiness.py --repo <path>` (`--help` first). Add `--words FILE` (private terms, kept outside the repo), `--id-pattern REGEX` and `--github OWNER/REPO`. Exit 0 is clean, 1 a finding, 2 a check not run, which is never a pass.
2. Run `gitleaks git --log-opts="--all" .`. The script does not do this scan.
3. Also need: a commit gate (first, so history stops collecting findings), README, LICENSE, PR and issue text review, and a history decision. A personal email in commits can only be fixed by a rewrite before the switch.
4. Use [assets/make-public-backlog.md](assets/make-public-backlog.md) for the components as rows.

Playbook: [README.md](README.md).
