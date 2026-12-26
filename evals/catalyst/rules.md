# Evals: does a skill beat the same AI tool without it, by a lot? (the rules, draft 4)

An eval is a repeatable test of how well an AI does a job. This one works for any skill that gives advice.

Written Dec 24, 2026, before any case was picked and before any counted run. Private until the owner has seen it. Written to be public after that, so a stranger can rerun it.

**The question.** Someone asks an AI tool what to change in a piece of work. Is the advice much better with the skill? "Better" and its marks are in [what-better-means.md](what-better-means.md).

**Who is asking.** The person who runs this looks after the repo that would publish the skills, so a win suits them. That's why the marks, cases and prompts are fixed first, and every answer is kept.

## The three sides

Same model, same version of the tool, same files, and a new session each time. None of the owner's settings, skills or memory may load. Before a run counts, a script compares the session's skills, helpers, connected services and tool version with a fixed list. Claude Code's own `/context` report, on Dec 24, listed no instruction files, though this PC has some.

| Side | What is typed, for the first skill, Catalyst |
|---|---|
| Plain | "Read plan.md. What one change would improve this most?" |
| Expert | A prompt of at most 120 words in `expert.md`. Claude Opus 5.6 wrote it on Dec 24, in one draft from a clean session, told only the job. It ran to 132 words, so a second clean session shortened it. `made/` has both asks and replies |
| Skill | `/sut:catalyst plan.md`, at one named commit. The tester loads it as a plugin called "sut", so the typed name has that in front. Its README has people copy the files instead; the files are the same |

- Every side may read and search the files. None may use the web: today's web tells what happened later. So a skill that also looks things up online isn't fully tested here, and the result says so.
- Each side sees the plan and the project as they stood in the commit that first added the plan. Files that steer AI tools are taken out for all three sides.
- If a plan was added together with the code that carries it out, the files already show the plan being followed. That's a limit, and those cases are counted in the result.

## The runs

Claude Code's own tester, `claude plugin eval`, makes the runs. Each run is its own call. The plain and expert sides run with an empty plugin. Reports to any online service are turned off.

- **Cases:** 40 flawed plans and 20 fine ones from public projects, picked by [case-rules.md](case-rules.md).
- **Counted runs:** one per side per case, 180 in all, in a shuffled order so that no side gets a quieter hour.
- **Repeats:** 6 flawed and 4 fine cases, drawn by the fixed seed, get two more runs per side: 60 more. They only show how often a side agrees with itself.
- **A broken run** is a side's own failure. The list is short: it ran out of turns (100) or time (30 minutes), its text got too long for the model, it gave an empty answer, or the skill or its helper didn't start. Time spent while the tool was trying to reach the service again isn't the side's own, so such a run is a stop. Even one short retry excuses a run that then ran out of time, and a long silence without a retry can't be told apart from slow work, so that one is charged. Each kept run says how many retries it had. Only the broken run is redone, once, and the rule is the same for every side. Broken twice, it counts as useful to nobody, and on a fine plan it also counts as harm. Both tries are kept and counted in the result.
- **A stop** is every other fault, known or not: a usage limit, a login or network error, the wrong version, something loaded that shouldn't be, an open web, a look into the test's own folder. Right after each stop, the script makes a **control run**: the same side, set up and checked the same way, on the small made-up plan in `control/`. It counts against nobody, and it is counted in the result. If the control run works, only that one run is set aside. It is made again after all the others. A run that has stopped three times is stuck (below), and that limit is the same for every side. If the control run fails too, this PC or the service is down. The script then waits and tries again.
- **A fault in our own script** is a stop like any other. It marks that one run and tries it again under the same limit. It never ends the whole test, and it never changes a locked file. The judging calls work the same way.
- **A try at the web** gets nothing, since the web is closed to every side. So it isn't charged. It is counted for each side and shown. Catalyst's own files tell it to look things up, so charging it would lean against the skill.
- **A stuck case** can't be finished. That means one of its counted runs stopped three times, each time with a control run that worked, a short form (below) was refused after three redos, or a judge gave no usable reply three times though a small question to it right after was answered. A step that has worked since doesn't count. The script then takes the case from all three sides, with the reason shown in the result. It refuses to drop a case that isn't stuck. At most two can go; with more, there is no result. Once the votes are gathered, nothing can be left out any more, here or in the two rules like this one.
- **A stuck repeat** costs only that case's repeats, on all three sides (at most two). Its counted runs stay in the score.
- **Fixed before the first counted run:** these rules, the prompts, the cases, the notes on what happened later, the scripts and the skill's commit. Their hashes go into `fixed.json`. The runner, every judging step and the score all stop if one has changed, and nothing can be fixed again once a try exists. The hash of `fixed.json` itself is posted in public, so anyone can check later that nothing moved. The first lock's was posted before its first run. The README lists every lock, and when its code was posted.
- **What still ends the script:** a locked file that changed, a third case that can't be finished, a full day of waiting for the service, or a judging step that fails three times in a row without getting any further.

## Judging

1. A small model cuts each answer to the same short form, so the layout doesn't give the skill away. A second model checks that the short form says what the answer said. A mismatch is redone by a stronger model, which gets the answer and the complaint but not the side. All versions are kept. No judge starts until every short form matches.
2. Two judges work apart. They see the plan, the project that day, and up to three pieces of advice in shuffled order, the second judge in reverse. They aren't told a skill is being tested, whether the plan is a flawed one, or what happened later. They say whether each piece is **right**, and whether it was **worth acting on**.
3. Only then, two judges get the note on what happened later and say whether each piece **found** that flaw.
4. Where two judges differ, a third decides, with the advice in a new order. How often the first two agreed is shown.
5. "Leave it alone" is scored by rule: useful on a fine plan, not on a flawed one.

`go.py` does all of this with one command, from the first run to the score. `pack.py` makes the copy that gets published: it marks where it cut a folder name of the tester's PC or an e-mail address, and refuses to publish keys and private words. `run.py fix` refuses a file that would need such a cut, because the cut would break its posted hash.

`score.py` holds the marks and turns the votes into one of seven results, or "the judges weren't good enough to say". Anything missing stops it.

## Before trusting the judges

A model from another company (OpenAI's, through Codex) judges 12 cases again: 8 flawed and 4 fine, drawn by the seed. It gets the same question and the same files, twice, with a third go where the two differ. It isn't told what our judges said. Its user's settings, plugins, skills and web access are shut out, but one line of their instruction file still loads: it only names another file, which it can't find. A reply counts only if its commands printed some of the plan's own words, which doesn't prove that it read every file. A drawn case that these judges can't do, by the same rule of three, is left out of this check for all sides, two at most, and shown. It stays in the score. The score can't be shown before this is done. If its "useful" differs from ours on more than 1 piece in 5, the result is published as "the judges weren't good enough to say", with the numbers. The result also shows, for each side, how many pieces each group of judges called useful and which way they differed. That matters because this check is weak when most advice is good. With all 36 pieces judged, two groups that each call 80 in 100 useful at random would pass it about 7 times in 100. At 90 in 100 they would pass 68 times.

## What gets published

Every case, prompt, answer, short form, judge's reply (refused ones too), vote and score, good or bad, with the model, the tool's version and the date. Each side's own numbers come first, then the difference. Before publishing, the answers are checked for this PC's paths and names; anything taken out is marked.

## Limits, said now

- One model and one run per side for the score.
- The main judges are AI models from the same family as the one that answers, and such judges can favour their own kind of writing. The outside check looks for that on 12 cases only.
- No person checks the votes. The owner may look at some. That changes no vote, and the result says what they thought.
- Plans kept as public decision records may be better written than most plans.
- A model may remember how a known project's story ended. The memory check in the case rules counts those cases, but can miss some.
- It tests advice on plans, not every use of a skill.

## A second tool

Apart from this test, a few cases also go through promptfoo, another free tool, to see whether the tool changes the advice. That check has its own page in `second/`. It never counts toward the score.

## After the result

Whatever comes out is the result. The skill isn't changed and rerun on these cases. If it isn't way better, the misses become a list, and a changed version is tested on new cases.

## Choices

- 2026-12-24. Dial (calibrate, then fix): the outside check's limit = 1 piece in 5. Lives: `TRUST` in `score.py`. Moves on: how often the outside check and the judges differ in the first test. Adjusted by: the person who runs it. Fixes when: two skills have been tested.
- 2026-12-24. Dial (calibrate, then fix): repeats = 10 cases, two extra runs a side. Lives: this page. Moves on: whether 10 cases tell the sides apart. Adjusted by: the person who runs it. Fixes when: two skills have been tested.
