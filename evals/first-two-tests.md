# How the first two tests worked

This page covers the Catalyst and Precedent tests of December 2026. We now test skills another way: see [how we test skills](README.md).

A skill is a set of instructions for an AI tool. It should make the tool better at one job, but often nobody checks whether it does. These tests check.

| Skill | Result | Date |
|---|---|---|
| Catalyst | [Our judges weren't good enough to say](catalyst/). By their votes, it was useful about as often as a short prompt. | December 25, 2026 |
| Precedent | [No clear difference in finding flaws](precedent/). By our judges' votes, it gave needless advice far more often than just asking. Judges from another company saw a much smaller gap. | December 26, 2026 |

In both tests the advice came from Opus 5.6. It could read the plan and its project's files, and in the Precedent test it could also search the web.

This page describes the Catalyst test, which came first. [What changed for Precedent](#what-changed-for-precedent) is further down.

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

## What changed for Precedent

Precedent's job is to look things up, so its test needed other rules. These are the main changes, and [its full rules](precedent/rules.md) list the rest.

- **All three ways can search the web.** A script refuses the pages of the project whose plan it is, because a search there could show what happened later. It also holds back search results that match the project's list of blocked pages and names. One answer still got to see what happened later, so the script ran it again.
- **What counts is finding the flaw.** In the Catalyst test, and when we tried 18 of its plans again with web search, "useful" left too little room to win. So the skill must point at the flaw, meaning the project's own later reason for changing the plan, on at least 25 percentage points more of the plans than each of the other two, by more than luck would explain. We changed this after the rules were frozen but before any counted answer, so its result is a first look.
- **The other company's judges vote on every plan we count,** and "way better" has to hold by their votes too.
- **We check sources.** We open up to three from each answer. If the checkers find that the main one is false or doesn't say what the advice claims, the advice counts as neither useful nor a find. An answer loses nothing for naming no source, or one we couldn't check.
- **It has its own plans.** We picked 34 with a flaw and 20 that held up, none from a project in the Catalyst test. We wanted 40 with a flaw, but our list ran out. One plan of each kind dropped out before the judging. For 32 of the 34 and 7 of the 20, a careful reader could argue with our choice. [How we picked them](precedent/case-rules.md).

We locked this test once and [posted its code](https://github.com/kphutt/skills/pull/105#issuecomment-8083372300) before the first counted answer.

Before publishing, we cut 18,921 passages out of 1,046 of its record files, about half of them web pages that the AI had read. Of its 64 locked files, `memory.json` and 17 of the notes on the plans have cuts, and `test_extra.py` is left out for the same reason as above. `check.py` checks the other 45. The notes on its plans are ours too, not the projects'. Its rules pages link to some folders on our own computer. In a link that starts with `../skill-test`, read `../catalyst` instead. The exact words we asked are in `records/locked/texts.md`. The links to a `pool` folder don't work.

## Run it yourself

You need a copy of this repository, Python 3.12 or newer, Git, Claude Code 2.1.353 and Codex. Claude Code needs `claude-opus-5-6`, `claude-sonnet-5-5` and `claude-haiku-5-5`. Codex needs `gpt-6.3-astra`. We ran it on Windows only. On Linux, 6 of the scripts' own tests fail: a program that hangs may not be ended on time, and one check for looking into the test's own folder misses some searches.

The Catalyst test makes 240 answers and several hundred judging calls. Only 180 of the answers count toward the score. The other 60 show how often each way gives the same advice when asked again. Ours took almost seven hours on normal monthly plans. If you reach a usage limit, the script tries again every 15 minutes for about a day. If it stops, or you stop it, run `python go.py` again, and it carries on where it was. Your counts may differ from ours, because AI answers vary and your judges get our notes with the cuts in them. The Precedent test makes 222 answers, of which 156 count toward the score, and took about 14 hours. Its answers can also differ because the web changes.

To recalculate our score from the published votes, run `python check.py third-lock` in the folder `evals/catalyst/records`, or `python check.py locked` in `evals/precedent/records`. That needs only Python.

To run a test again, copy its `third-lock` or `locked` folder to a place outside this repository, and start in the copy:

```text
python run.py new ../rerun    # make a clean copy, without our answers or votes
cd ../rerun
python memory.py              # ask again whether the AI already knows the plans, because we cut what it said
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
- Whether a plan's age matters. In both tests, the plans that held up were all written before 2025, and most of the flawed ones in 2025 or later. A way of asking that reacts to age could gain from that.
