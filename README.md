# skills

Plain-text kits that guide AI tools in writing READMEs, release notes and review comments, in going public, in reviewing plans, and in auditing finished work.

Status: pre-1.0. Twelve kits are here. Five have been compared with working without them, and [Known limits](#known-limits) says how that went.

## What it is

When you ask an AI tool to write a README or run a backlog, you want it to follow the same rules every time. This repo holds those rules as small folders. Each folder has a `SKILL.md` (the short version an AI tool reads, in the open [Agent Skills format](docs/designs/skill-frontmatter.md)) and a `README.md` (the full rules, for people).

## Skills

| Skill | Kind | What it does |
|---|---|---|
| [act-by-default](skills/act-by-default/README.md) | guide | Says when an AI agent acts on its own, how it records a choice, and what proof a merge needs |
| [agent-spend](skills/agent-spend/README.md) | guide | Cuts what an AI coding agent spends in tokens and credits, with a measured or estimated saving for each change |
| [backlogs](skills/backlogs/README.md) | template | Tracks a repo's work in three Markdown files, with a script that checks them |
| [catalyst](skills/catalyst/README.md) | agent | Finds the single best move to improve a plan or doc, or says there is none. [Tested against just asking](evals/catalyst/README.md) |
| [comments](skills/comments/README.md) | guide | Writes review comments, replies to contributors and PR descriptions where every claim is proven |
| [make-public](skills/make-public/README.md) | playbook | Takes a repo from private to public in standalone components, with a script that scans history for leaks |
| [orient](skills/orient/README.md) | playbook | Starts an agent session: reads the project, names the next task from its backlog, says what is missing, and refreshes from what changed |
| [precedent](skills/precedent/README.md) | agent | Finds cited prior art for a plan or doc and the single best idea to pull in from it. [Tested against just asking](evals/precedent/README.md) |
| [readme-format](skills/readme-format/README.md) | template | Sets the order and rules for a project README |
| [release-notes](skills/release-notes/README.md) | guide | Writes release notes and CHANGELOG entries as one short line per change |
| [ship-text](skills/ship-text/README.md) | playbook | Reviews a draft of public text in up to three rounds, each a prose lint, one fresh reader and, for a draft about code, a claim check |
| [work-audit](skills/work-audit/README.md) | playbook | Audits finished work for what review missed, and proposes shorter text with the same facts |

## Quick start

1. Open the skill's `README.md` and read the rules.
2. To use it with an AI tool, copy the skill's folder into your project's skills folder. Run one of these from your project's root, with this repo cloned next to it at `../skills`:

```sh
# Claude Code
mkdir -p .claude/skills && cp -r ../skills/skills/readme-format .claude/skills/
# Codex CLI
mkdir -p .agents/skills && cp -r ../skills/skills/readme-format .agents/skills/
```

Start a new session in your project. Asked which skills it has, the tool lists `readme-format`. Swap in the folder name of any other skill in the table above the same way.

To check this repo's own backlogs:

```sh
python skills/backlogs/scripts/check_all_backlogs.py skills
```

On a Mac or a Linux system with no `python` command, use `python3` instead.

Expected output ends with `all clean` and the command exits 0.

## Known limits

- Only five kits have been compared with working without them. Treat each skill as a draft. [orient and readme-format](traps/README.md) were tried on small sample projects: orient did better on one of its two tests at the first try and on the other only after a fix, and readme-format made no difference. ship-text had one small trial.
- catalyst was [tested on 60 plans](evals/catalyst/README.md), but the judges weren't good enough to say whether it helps.
- precedent was [tested on 54 plans](evals/precedent/README.md): there was no clear difference in finding flaws, and on 19 plans that had held up, our main judges counted needless advice 10 times, against 3 for a plain question. Another company's judges counted 3 against 2.
- Install is tested in two tools only, Claude Code 2.1.345 and Codex CLI 0.174.0, on 2026-12-10, with the readme-format folder copied into a project. A user-wide skills folder, the other skills and other tools are untested.
- Nothing here shows that catalyst or precedent finds more than simply asking an AI tool to improve your plan.
- catalyst and precedent need two copies: the skill folder into `.claude/skills/` and the agent file in its `agents/` folder into `.claude/agents/`. The Quick start above copies only the skill folder. Both dispatch by the bare agent names, tested in Claude Code 2.1.355 only.
- ship-text has not been shown to find more than simply asking an AI tool for a review. Its [README](skills/ship-text/README.md#known-limits) has the trial's numbers. It has one reader and a claim check so far, and the rest of its first release is in its [plan](docs/plans/ship-text-v0.1-release.md).
- The work still to do is in [skills-backlog.md](skills-backlog.md).

## Contributing

Questions and requests are welcome as [issues](https://github.com/kphutt/skills/issues/new). An accepted issue becomes a row in the backlog. Pull requests are welcome too. [CONTRIBUTING.md](CONTRIBUTING.md) covers the checks to run and the `Closes:` line each one ends with.

## License

MIT, in [LICENSE](LICENSE).
