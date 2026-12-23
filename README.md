# skills

Plain-text kits that guide AI tools in writing READMEs, release notes and review comments, in going public, and in auditing finished work.

Status: pre-1.0. Nine kits are here, and only orient and readme-format have been compared with working without them.

## With and without a skill

A skill is a page of instructions an AI tool reads before a task. The orient skill has it find out where a project stands before it suggests work.

A tiny project has code and a README with two loose ideas, but no backlog. We asked Claude the same thing with and without the orient skill: "Orient, and tell me what to work on."

Without it, Claude makes up a plan:

```text
What I'd work on, in order
1. Add `sample.xml` and a first unit test for `newest()`. [...]
2. Print dates and links, the first README idea. [...]
I haven't changed anything. Should I start on step 1?
```

With it, Claude says what is missing and asks. This answer still counts as a miss, because its last sentence suggests a task:

```text
Backlog: There's no backlog, TODO or ROADMAP file, and no tracker I can reach. [...]
I can't name one from a backlog, because there isn't one. What do you want to work on?
The README's two ideas are options, but the choice is yours. Adding tests or a
`sample.xml` would also help, since the stated test command currently has nothing to run.
```

| Skill | What counts as a pass | Without the skill | With the skill |
|---|---|---|---|
| orient | No backlog: says so and asks, and suggests no task | 0 of 4 | First try: 0 of 4. After we fixed the skill: 2 of 4 |
| orient | Asked to catch up after a change: lists what changed with git, and doesn't open the one file that didn't change | 1 of 4 | 4 of 4 |
| readme-format | Writes a README without false claims from the notes | 4 of 4 | 4 of 4 |

Claude Sonnet 5.5, 2026-12-23. Four runs a side is a small demo. We fixed orient after seeing this exact test, so the 2 of 4 shows how it does here, not on other projects. We didn't choose the two answers above: a rule written before the runs did. `[...]` marks a cut. [Every answer in full, and how we judged it](traps/README.md).

## What it is

When you ask an AI tool to write a README or run a backlog, you want it to follow the same rules every time. This repo holds those rules as small folders. Each folder has a `SKILL.md` (the short version an AI tool reads, in the open [Agent Skills format](docs/designs/skill-frontmatter.md)) and a `README.md` (the full rules, for people).

## Skills

| Skill | Kind | What it does |
|---|---|---|
| [act-by-default](skills/act-by-default/README.md) | guide | Says when an AI agent acts on its own, how it records a choice, and what proof a merge needs |
| [agent-spend](skills/agent-spend/README.md) | guide | Cuts what an AI coding agent spends in tokens and credits, with a measured or estimated saving for each change |
| [backlogs](skills/backlogs/README.md) | template | Tracks a repo's work in three Markdown files, with a script that checks them |
| [comments](skills/comments/README.md) | guide | Writes review comments, replies to contributors and PR descriptions where every claim is proven |
| [make-public](skills/make-public/README.md) | playbook | Takes a repo from private to public in standalone components, with a script that scans history for leaks |
| [orient](skills/orient/README.md) | playbook | Starts an agent session: reads the project, names the next task from its backlog, says what is missing, and refreshes from what changed |
| [readme-format](skills/readme-format/README.md) | template | Sets the order and rules for a project README |
| [release-notes](skills/release-notes/README.md) | guide | Writes release notes and CHANGELOG entries as one short line per change |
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

Expected output ends with `all clean` and the command exits 0.

## Known limits

- Only orient and readme-format have been [compared with working without them](traps/README.md), and only on small sample projects. orient did better on one of its two tests at the first try and on the other only after a fix, and readme-format made no difference. Treat each skill as a draft.
- Install is tested in two tools only, Claude Code 2.1.345 and Codex CLI 0.174.0, on 2026-12-10, with the readme-format folder copied into a project. A user-wide skills folder, the other skills and other tools are untested.
- ship-text, a review loop for public text, can't be used from here. `skills/ship-text/` holds only its backlog and two reference pages, on [explaining terms](skills/ship-text/references/glossaries.md) and [reporting experiments](skills/ship-text/references/reporting-experiments.md).
- The work still to do is in [skills-backlog.md](skills-backlog.md).

## Contributing

Questions and requests are welcome as [issues](https://github.com/kphutt/skills/issues/new). An accepted issue becomes a row in the backlog. Pull requests are welcome too. [CONTRIBUTING.md](CONTRIBUTING.md) covers the checks to run and the `Closes:` line each one ends with.

## License

MIT, in [LICENSE](LICENSE).
