# skills

Plain-text kits that guide AI tools in writing READMEs, release notes and review comments, in going public, and in auditing finished work.

Status: pre-1.0. Six kits are here, and none is measured yet. A seventh, ship-text, is still being moved in.

## What it is

When you ask an AI tool to write a README or run a backlog, you want it to follow the same rules every time. This repo holds those rules as small folders. Each folder has a `SKILL.md` (the short version an AI tool reads, in the open Agent Skills format) and a `README.md` (the full rules, for people).

## Skills

| Skill | Kind | What it does |
|---|---|---|
| [backlogs](skills/backlogs/README.md) | template | Tracks a repo's work in three Markdown files, with a script that checks them |
| [comments](skills/comments/README.md) | guide | Writes review comments, replies to contributors and PR descriptions where every claim is proven |
| [make-public](skills/make-public/README.md) | playbook | Takes a repo from private to public in standalone components, with a script that scans history for leaks |
| [readme-format](skills/readme-format/README.md) | template | Sets the order and rules for a project README |
| [release-notes](skills/release-notes/README.md) | guide | Writes release notes and CHANGELOG entries as one short line per change |
| [work-audit](skills/work-audit/README.md) | playbook | Audits finished work for what review missed, and proposes shorter text with the same facts |

## Quick start

1. Open the skill's `README.md` and read the rules.
2. To use it with an AI tool, give the tool the skill's folder, or copy the folder into the place your tool loads skills from. One-command install is not built yet.

To check this repo's own backlogs:

```sh
python skills/backlogs/scripts/check_all_backlogs.py skills
```

Expected output ends with `all clean` and the command exits 0.

## Known limits

- No skill has been measured against working without it yet. Treat each as a draft.
- There is no installer and no list of tested AI tools yet.
- ship-text, a review loop for public text, is not in the repo yet. Its [release plan](docs/plans/ship-text-v0.1-release.md) is.
- The work still to do is in [skills-backlog.md](skills-backlog.md).

## Contributing

Questions and requests are welcome as [issues](https://github.com/kphutt/skills/issues/new). An accepted issue becomes a row in the backlog. Pull requests are welcome too, and should end with a `Closes:` line, as described in [AGENTS.md](AGENTS.md).

## License

MIT, in [LICENSE](LICENSE).
