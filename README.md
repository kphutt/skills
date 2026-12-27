# skills

Plain-text kits that guide AI tools in writing READMEs, release notes and review comments, in going public, in reviewing plans, and in auditing finished work.

Status: pre-1.0. Twelve kits are here. Five have been compared with working without them: see [How we test skills](#how-we-test-skills) and [Known limits](#known-limits).

## What it is

When you ask an AI tool to write a README or run a backlog, you want it to follow the same rules every time. This repo holds those rules as small folders. Each folder has a `SKILL.md` (what an AI tool reads, in the open [Agent Skills format](docs/designs/skill-frontmatter.md)) and a `README.md` for people. In some kits the README also has the full rules.

## Skills

| Skill | Kind | What it does |
|---|---|---|
| [act-by-default](skills/act-by-default/README.md) | guide | Says when an AI agent acts on its own, how it records a choice, and what proof a merge needs |
| [agent-spend](skills/agent-spend/README.md) | guide | Cuts what an AI coding agent spends in tokens and credits, with a measured or estimated saving for each change |
| [backlogs](skills/backlogs/README.md) | template | Tracks a repo's work in three Markdown files, with a script that checks them |
| [catalyst](skills/catalyst/README.md) | playbook | Finds the single best move to improve a plan or doc, or says there is none. [Tested against just asking](evals/catalyst/README.md) |
| [comments](skills/comments/README.md) | guide | Writes review comments, replies to contributors and PR descriptions where every claim is proven |
| [make-public](skills/make-public/README.md) | playbook | Takes a repo from private to public in standalone components, with a script that scans history for leaks |
| [orient](skills/orient/README.md) | playbook | Starts an agent session: reads the project, names the next task from its backlog, says what is missing, and refreshes from what changed |
| [precedent](skills/precedent/README.md) | playbook | Finds cited prior art for a plan or doc and the single best idea to pull in from it. [Tested against just asking](evals/precedent/README.md) |
| [readme-format](skills/readme-format/README.md) | template | Sets the order and rules for a project README |
| [release-notes](skills/release-notes/README.md) | guide | Writes release notes and CHANGELOG entries as one short line per change |
| [ship-text](skills/ship-text/README.md) | playbook | Reviews a draft of public text in up to three rounds, each a prose lint, one fresh reader and, for a draft about code, a claim check |
| [work-audit](skills/work-audit/README.md) | playbook | Audits finished work for what review missed, and proposes shorter text with the same facts |

## Quick start

1. Open the skill's `README.md` and read what it needs.
2. Put the skill's whole folder where your AI tool looks for skills. If you don't know where that is, ask the tool.
3. Start a new session and ask for the skill by name.

No skills folder? Paste the skill's `SKILL.md` into a new chat, with your text under it. That is enough for [catalyst](skills/catalyst/README.md) and [precedent](skills/precedent/README.md). Most other skills also need the files that their `SKILL.md` links to.

### If you are an AI and someone sent you this link

You don't need to install anything. If they didn't say which skill to use, or what to use it on, ask them. Then:

1. Open `skills/<name>/SKILL.md` in this repo. Its plain text is at `https://raw.githubusercontent.com/kphutt/skills/main/skills/<name>/SKILL.md`. If your link names another branch or a commit, put that in place of `main`. You need the exact words, so if your web tool only gives you a summary, download the file instead.
2. Follow it as your instructions, on the text or project they gave you. If it links to another file, that file is in the same skill's folder.
3. If you can't get the file, say so and ask the person to paste it. Don't guess what the skill says.

### Check the backlogs

To check this repo's own backlogs:

```sh
python skills/backlogs/scripts/check_all_backlogs.py skills
```

On a Mac or a Linux system with no `python` command, use `python3` instead.

Expected output ends with `all clean` and the command exits 0.

## How we test skills

We give an AI the same tasks with a skill and without it, several times each. A script checks the answers where it can. We publish the pass rates, the difference and the cost, whichever way it goes. The steps follow guides from Anthropic and OpenAI, and [the overview](evals/README.md) lists them. We agreed on them on December 27, 2026, and no test that uses them is finished yet.

Two larger tests used an older method, on earlier versions of the skills. Neither showed that the skill beats simply asking:

- **catalyst**, on 60 plans: [our AI judges weren't good enough to say](evals/catalyst/README.md) whether it helps.
- **precedent**, on 52 plans: [no clear difference in finding flaws](evals/precedent/README.md). Treat this as a first look: after freezing the rules, but before any answer that counted, we switched the main measure from useful advice to finding the flaw. On 19 plans that had held up, our main judges counted needless advice 10 times, against 3 for a plain question. Another company's judges counted 3 against 2.

## Known limits

- Only five kits have been compared with working without them. Treat each skill as a draft. [orient and readme-format](traps/README.md) were tried on small sample projects: orient did better on one of its two tests at the first try and on the other only after a fix, and readme-format made no difference. ship-text had one small trial.
- We have a record of installing only four of the skills: catalyst, orient, precedent and readme-format. We have tried pasting only catalyst and precedent. On 2026-12-26, Opus 5.6 and GPT-6.3 Astra each ran catalyst on a small made-up plan from only a link to this repo. Opus 5.6 also ran precedent that way.
- ship-text has not been shown to find more than simply asking an AI tool for a review. Its [README](skills/ship-text/README.md#known-limits) has the trial's numbers. It has one reader and a claim check so far, and the rest of its first release is in its [plan](docs/plans/ship-text-v0.1-release.md).
- The work still to do is in [skills-backlog.md](skills-backlog.md).

## Contributing

Questions and requests are welcome as [issues](https://github.com/kphutt/skills/issues/new). An accepted issue becomes a row in the backlog. Pull requests are welcome too. [CONTRIBUTING.md](CONTRIBUTING.md) covers the checks to run and the `Closes:` line each one ends with.

## License

MIT, in [LICENSE](LICENSE).
