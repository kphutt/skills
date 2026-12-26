# How we test whether a skill beats just asking

A skill is a set of instructions for an AI tool. It should make the tool better at one job, but often nobody checks whether it does. These tests check.

| Skill | Result | Date |
|---|---|---|
| Catalyst | [Our judges weren't good enough to say](catalyst/). By their votes, it was useful about as often as a short prompt. | December 25, 2026 |

## How a test works

Each test gives the same work to the same AI tool in three ways:

| Way of asking | What the tool gets |
|---|---|
| Plain question | One short question that anyone might type |
| Short prompt | A careful prompt of at most 120 words, written without seeing the skill |
| Skill | The skill |

The short prompt matters most. If a skill only beats a lazy question, you could just ask a better question.

1. The tool answers each way, in a new session each time. None of our own settings load.
2. Every answer is cut to the same short form, so its layout can't show where it came from.
3. Two AI judges read the plan and the project's files, and say whether each piece of advice is right, and whether it's worth acting on. Advice that is both counts as useful. A third judge decides where they differ. They aren't told that a skill is being tested.
4. New judges see only the advice and what the project later found wrong, and say which advice pointed at it. This is counted separately, and useful advice doesn't have to do it.
5. An AI from another company repeats step 3 on 12 of the plans. If it disagrees with our judges on whether advice is useful for more than 1 piece in 5, the result is "the judges weren't good enough to say".

An answer that says to leave the plan alone gets no judges. It counts as useful only on a plan that held up.

We write down the rules and the marks before any answer is made, and publish the result whichever way it goes.

## How we picked the plans

They're written decisions from public software projects, each shown with the project's files as they were that day.

- We counted 40 as having a flaw. The project later dropped or redid the decision and wrote down why, and a careful reader could have seen the reason at the time.
- 20 held up. The project still follows the decision at least two years later, and nothing we found calls it a mistake.

Two limits on the 40: for 9 of them, seeing the flaw took a public fact from outside the project, and the AI couldn't search the web. For 33, a careful reader could argue that we shouldn't have counted them. The same goes for 4 of the 20 that held up.

AI agents found the plans in a fixed random order, and another agent checked each one against its sources. We changed some of the rules for picking while we picked, before the test ran. [All the rules for picking plans](catalyst/case-rules.md).

## What counts as way better

Both must hold:

1. On the 40 plans with a flaw, the skill's advice is useful on at least 10 more plans than each of the other two. If the skill were really no better, a result like that would have to be rare: less than 1 time in 20.
2. On the plans that held up, it gives needless advice (wrong, or not worth acting on) on at most 3 more of the 20 plans than the other two do on average.

[Why we chose these marks](catalyst/what-better-means.md), and [the full rules](catalyst/rules.md).

## What went wrong in the first test

**The two sets of judges disagreed too often.** That's why the official result is "the judges weren't good enough to say".

**No skill could have passed.** The short prompt was useful on 37 of 40 plans, so nothing could have led it by 10. We should have tried the plain question and the short prompt on spare plans first, to see how much room they left. We'll do that before each new test.

**We started three times.** Locking a test means writing down a code for each rule, prompt, plan and script, so that a later change would show. After that, only answers and votes are added. So when our script broke, we left that folder as it was, mended a copy and locked the copy.

| Lock | Made (Pacific time, December 25, 2026) | Answers | Why it ended |
|---|---|---|---|
| 1 | 5:24 AM | 1 | The script expected another message when a web search was refused. |
| 2 | 5:49 AM | 14 | Copying a large project took too long. |
| 3 | 7:07 AM | all | It finished. This is the result. |

The answers from the first two were never judged. All three folders are in [the records](catalyst/records). The plans, questions and marks are the same in each. What changed is the scripts and some working rules: what to do when a script fails, how to tell that the other company's judges had opened the plan, and when the code gets posted.

**The second tool matched our first run on 6 of 9 pieces of advice.** The rules also send three of the plans through promptfoo, another free testing tool, to see whether the tool changes the advice. Our own second run matched the first on 4 of the 9. This never counted toward the score, and those answers aren't in the records.

**Two of the three codes were posted late.** We [posted the first](https://github.com/kphutt/skills/pull/105#issuecomment-8067422084) before its answers were made. We [posted the other two](https://github.com/kphutt/skills/pull/105#issuecomment-8075277939) after the answers were made and before they were judged. For that order, you have only our word.

Before publishing, we cut 8,308 passages out of 677 of the record files, so some answers and votes aren't complete. For 21 of the 60 plans, all the text of the answers and the judges' reasons is gone, but the votes and numbers are still there. We counted the scores from the uncut records. Each cut is marked, and `cuts.json` lists every file with one. Of the 117 locked files, `memory.json` and 24 of our notes on the plans have cuts, so they no longer match their codes. We also left out the `pool` folder, 51 locked files of notes on how we picked the plans, because they say things about projects we never tested. So links to that folder don't work. And we left out `test_extra.py`, one of the files that test the scripts: it has made-up home folder paths, and this repository's own check refuses anything that looks like one. `check.py` checks the other 40 locked files.

Those notes are in the `flaws` folders, one for each of the 40 plans we counted as having a flaw. **They're ours, not the projects'.** Each quotes and links what the project later wrote. Most also say what we counted, but in some, such as `cljdoc.md`, we cut that part. We cut the sentences that we read as a verdict on someone's work. Some that only say what a plan states or leaves out are still there. "Flaw" is only our word for the reason a project gave when it changed its plan.

## Run it yourself

You need a copy of this repository, Python 3.12 or newer, Git, Claude Code 2.1.353 and Codex. Claude Code needs `claude-opus-5-6`, `claude-sonnet-5-5` and `claude-haiku-5-5`. Codex needs `gpt-6.3-astra`. We ran it on Windows only. On Linux, 6 of the scripts' own tests fail: a program that hangs may not be ended on time, and one check for looking into the test's own folder misses some searches.

The test makes 240 answers and several hundred judging calls. Only 180 of the answers count toward the score. The other 60 show how often each way gives the same advice when asked again. Ours took almost seven hours on normal monthly plans. If you reach a usage limit, the script tries again every 15 minutes for about a day. If it stops, or you stop it, run `python go.py` again, and it carries on where it was. Your counts may differ from ours, because AI answers vary and your judges get our notes with the cuts in them.

To recalculate our score from the published votes, run `python check.py third-lock` in the folder `evals/catalyst/records`. That needs only Python.

To run the test again, copy the `third-lock` folder from there to a place outside this repository, and start in the copy:

```text
python run.py new ../rerun    # make a clean copy, without our answers or votes
cd ../rerun
python memory.py              # ask again whether the AI knows the 21 plans we cut
python run.py fix             # lock the rules, questions, plans and scripts
python go.py                  # make every answer, judge them, print the score
```

If you have a newer Claude Code, put the path to version 2.1.353 in the setting `SKILL_TEST_CLAUDE`.

To test your own skill, change `test.json`: the skill's name, project, commit and files, what a person types, and the helper it starts. Update `adds` to the names Claude Code lists for it. If it starts no helper, or the helper has another name than the skill, change that check in `run.py` too. This only works for skills that give advice on a plan. For any other job you'd have to write new cases and new questions for the judges.

## What these tests can't tell you

- Whether another AI model would do the same. Each test uses one.
- Whether a person would agree. The judges are AI, and the main ones are the same model that gives the advice.
- Whether the tool already knew how a project's story ended. We ask it three times first, and show how many stories it got right at least once. It may know more than it says.
- Whether a skill is good at other jobs. This tests advice on plans.
- Whether a plan's age matters. The plans that held up were all written before 2025, and 34 of the 40 flawed ones in 2025 or later. A way of asking that reacts to age could gain from that.
