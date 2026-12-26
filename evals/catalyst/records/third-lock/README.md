# Does a skill beat plain AI?

A skill is a set of instructions you give an AI tool. It should make the tool better at one job. Often nobody checks whether it does.

This folder checks. It gives the same work to the same AI tool three ways, and has judges compare the answers without knowing which is which. A repeatable test like this is called an **eval**.

**Results so far: none.** Catalyst goes first, then Precedent. Whatever comes out gets posted, good or bad.

## The three ways

| Name | What the AI tool gets |
|---|---|
| Plain ask | One short question anyone might type |
| Expert ask | A strong prompt of at most 120 words, written by someone who hasn't seen the skill |
| Skill | The skill |

The expert ask matters most. A skill that only beats a lazy question could be swapped for a better question.

## What it's tested on

Each case is a real plan from a public project, with the project's files as they were that day.

- **40 plans had a flaw.** We know because the project later replaced the plan, or part of it, and wrote down why. Some took years, but 17 were replaced within a week.
- **20 plans were fine.** They're here to catch a skill that always finds something to change.

The AI tool and the first judges never see what happened later.

## What counts as way better

Both must hold:

1. **More useful.** On the flawed plans, the skill's advice is right and worth acting on at least 25 cases in 100 more often than *each* of the other two. Luck alone would do that less than 1 time in 20.
2. **No extra harm.** On the fine plans, it asks for a needless change at most 15 cases in 100 more often than the other two do on average.

A win means more useful advice on plans that were later changed. It doesn't prove that the skill finds the flaw the project found. We count that separately, and it decides nothing.

We set these marks before seeing any result. Why these numbers, and how often a strong skill would still miss them: [what-better-means.md](what-better-means.md).

## How the judging works

1. Every answer is cut to the same short form, so its layout can't give it away. Another model checks that nothing changed.
2. Two AI judges read the plan and the project, and vote on each piece of advice. A third settles it when they differ.
3. Only after that do judges learn what went wrong, and say who spotted it.
4. A model from another company judges 12 cases again. If it differs from our judges too often, the result is "the judges weren't good enough to say".

## Run it yourself

You need Python 3.12 or newer, Git, Claude Code 2.1.353 and Codex, both signed in. It makes 240 runs and several hundred judging calls, so a normal plan may hit its usage limit along the way. It then waits, and goes on when the limit is over. If you stop it, start it again: nothing is made twice.

```text
python run.py fix     lock the rules, prompts, cases and scripts
python go.py          make every run, judge the answers, print the score
```

After `fix`, a changed rule, prompt, case or main script stops every step. To rerun our test with new answers, type `python run.py new <folder>` first. It makes a copy with none of our answers or votes in it. Then type both lines there.

If you have a newer Claude Code, put the path to version 2.1.353 in the setting `SKILL_TEST_CLAUDE`.

**To test your own skill,** change `test.json`: the project, the commit, the skill's files, what a person types, and the names Claude Code lists for it. If the job isn't advice on a plan, it needs its own cases and its own judge's question.

## What it can't tell you

- It tests one model, with one scored run a side per case.
- The main judges are AI, from the same family as the model that answers.
- The model may already know how a famous project's story ended. We ask it first, count those cases, and show the score without them too.
- Picking cases takes judgment. 37 of the 60 were close calls: 33 of the 40 flawed plans and 4 of the fine ones. A fair reader could argue that those shouldn't be in here. Without them only 7 flawed plans are left, too few to judge by.
- "Leave it alone" counts as not useful on all 40 flawed plans, by rule. On a close call that may be unfair to a side that stays quiet, so we show how often each side said it.
- The flawed plans are mostly from 2025 and 2026, and the fine ones are all older. The fine ones are also shorter as a rule. So harm on fine work is measured only on older plans, and a side could gain by reacting to a plan's age. We show how often each side said "leave it alone" for each year group.
- It tests advice on plans, not every use of a skill.

The full rules are in [rules.md](rules.md), and how cases are picked is in [case-rules.md](case-rules.md).

## Every lock

Locking means writing down a code for every file, so anyone can check that nothing changed after the runs began. Our rule says nothing may change once a run exists. So each time our own script broke, we kept that folder whole, made a clean copy, mended the script and locked the copy.

| Lock | Made (Pacific time) | Runs finished | Why it ended |
|---|---|---|---|
| 1 | Dec 25, 2026, 5:24 AM | 1 | Claude Code logs a refused search as plain text. Our script expected something else, and crashed. |
| 2 | Dec 25, 2026, 5:49 AM | 14 | One project has 10,000 files. Copying it took longer than the tester allows, and our script stopped. |
| 3 | Dec 25, 2026, just after 7 AM | still going when this was locked | |

Nobody read the 15 answers from the first two locks. They weren't judged, and they don't count.

Before the third lock we tried the whole path on made-up cases, with a refused search, a refused file, a run that ran out of time and an empty answer. That turned up one more fault: on Windows, the other company's judge couldn't open the files it was asked to judge. It can now, and its reply counts only if its commands printed some of the plan. We also added a rule: a fault in our script costs one run, which is tried again, and never the whole test.

The marks, cases, prompts and judges' questions are the same in all three. What differs is those two rules in `rules.md`, and the scripts `run.py`, `judge.py`, `go.py` and `tool/clean.py` with their tests.

Only the first code was [posted before its runs](https://github.com/kphutt/skills/pull/105#issuecomment-8067422084). The later ones weren't.
