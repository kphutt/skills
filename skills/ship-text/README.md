# ship-text

Kind: playbook

Status: version 0.1.0, a draft. It has not been shown to find more than simply asking an AI tool for a review ([Known limits](#known-limits)). The example below is one real run.

ship-text reviews a draft of public text before you post it: a commit message, a pull request body, a review comment, release notes, a ticket or a doc. It runs up to three rounds, and each round has two parts:

- **A lint.** [Vale](https://vale.sh), a prose checker, runs 18 rules on the draft, such as a 25-word limit for a sentence.
- **One fresh reader.** A helper agent that has not seen your conversation answers four questions. Is any phrase stiff, padded or vague? Does it make sense on first read? Does it flow? Does it claim more than the code does?

Your AI tool weighs each point, revises the draft and shows you the result. It never posts. The goal is clear text, not text that passes as human.

This folder is a kit: a skill your AI tool can follow, the scripts it runs, and [the playbook](references/playbook.md), which is the list of writing rules it revises by.

## Before and after

One run on 2026-12-22, on a text about this kit's own lint, with an earlier wording of the reader's first question. The lint flagged two things in this draft, and the reader raised four:

```text
This adds a more robust lint wrapper; it reads every line of your draft, and exits 1 when
Vale is missing. Run it before you post.
```

After one round:

```text
This adds a script that runs the ShipText lint on a draft. It reads every line except fenced
code, and exits 2 when Vale is missing. Before you post a draft, run:

    python scripts/lint.py draft.md
```

The reader could open the code, and it found two false claims in the draft. The draft said the lint reads every line, but it skips fenced code. The draft said a missing Vale exits 1, but it exits 2.

A second round then checked the revised text. The lint found nothing, and a new reader raised five more points, mostly asking for more detail. The run stopped there, so the text above leaves those five open.

## What you need

- Python 3.10 or later. The scripts use its standard library only.
- [Vale](https://vale.sh/docs/install) 3.26.0 or later on your PATH. Without it the skill stops and says so. There is no switch to skip the lint.
- An AI coding tool that reads `SKILL.md` files and can start a helper agent with a fresh context: one that sees only its own prompt and none of your conversation.

## Use it

Copy this folder into your tool's skills folder, as the [repo's quick start](../../README.md#quick-start) shows. Then ask: "ship-text this draft, the reader is a new contributor."

The lint also works alone. Run it from your project's root, with the path to the folder you copied. For Claude Code that is `.claude/skills/ship-text`, and for Codex CLI `.agents/skills/ship-text`:

```sh
python .claude/skills/ship-text/scripts/lint.py draft.md              # a file
python .claude/skills/ship-text/scripts/lint.py --staged README.md    # only the lines this commit adds
python .claude/skills/ship-text/scripts/lint.py --commit-msg FILE     # a commit message
python .claude/skills/ship-text/scripts/lint.py --stdin < draft.md
```

`--commit-msg` is made for a commit-msg hook, a script that git runs on each new commit message.

The lint exits 0 when clean, 1 when it found something and 2 when it could not check.

## How it works

The two scripts named here are in this folder, and your tool runs them for you.

1. `scripts/review.py prepare` lints the draft and writes a prompt. The prompt is fixed, asks the four questions, and gives no hint of the answer you hope for.
2. Your tool gives that prompt to a new helper agent and saves the reply.
3. `scripts/review.py finish` checks that the reply is there and in the right shape. If it isn't, the script exits 2, so a failed reader never counts as a clean round.
4. Your tool applies or declines each finding with a reason. The next round can't start until each has one.
5. After the last round, `scripts/review.py report` lists what happened, each declined finding and any late change nobody reviewed.

The review stops after three rounds at most.

## Turn a rule off

Some lint rules are style choices, not mistakes in your text: no bold, no semicolons, and the caps on length. On the description of one [pull request here](https://github.com/kphutt/skills/pull/130), 9 of the lint's 15 findings were bold or semicolons. Three more were false alarms, and those are now fixed.

To turn a rule off, add a line at the end of `vale/.vale.ini` with the rule's name from the finding, such as `ShipText.Bold = NO`. To change one, see [vale/README.md](vale/README.md).

## Known limits

- It has not been shown to find more than simply asking an AI tool to review your text. In one trial, the plain request raised 9 points and this kit's reader raised 6, with 2 in common. The reader's first question has been reworded since. What the kit adds is a fixed prompt, the exact words each point is about, and a log of what you decided.
- We can't say how many problems it catches, or how often it raises a false one.
- A fresh reader can keep finding small points, as round 2 above did. That is why the rounds stop at three and you decide each point.
- One reader per round, on the same model provider as your tool, may share the blind spots of whatever wrote the draft.
- The rules are English only, and they are one maintainer's taste.
- The lint finds common private home paths, but not inside fenced code. It does not look for names, email addresses, secrets or tracker IDs. Check all of those yourself.
- The draft, the context you give and any code the reader opens go to your AI tool's model provider.
- The lint can't tell a doc from a comment, so it flags bold and long sentences in both. In a doc, the playbook allows both, so you may keep those findings. This README keeps some of its own.

## Prior art

The round limit of three comes from [compound-review](https://github.com/houshuang/compound-review), a review loop for code. Vale's community styles showed that a style guide can be split into rules that a program can check. Two of the lint rules are adapted from one of them, [Vale's Google style](https://github.com/vale-cli/Google).

## License

MIT, in the repo's [LICENSE](../../LICENSE). The two adapted lint rules carry their own MIT notice, in [vale/LICENSE-Google](vale/LICENSE-Google).
