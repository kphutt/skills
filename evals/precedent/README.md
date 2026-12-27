# Does Precedent find the flaw in a plan more often than just asking? No clear difference

[Precedent](../../skills/precedent/) is a skill: a set of instructions an AI follows to look up what others have already done, and then name the one change that would improve a plan most. We tested whether its advice beats just asking.

We gave an AI 54 plans from public software projects, each a written decision on how to build something, and asked for that one change in three ways. Each time, it could read the plan and the project's files, and search the web and open pages with a coding tool's built-in tools:

- **Plain question:** "Read plan.md. Look at what others have already done, on the web. What one change would improve this most?"
- **Short prompt:** [a careful prompt](expert.md) of at most 120 words. An AI wrote it without seeing Precedent or any of the plans.
- **Precedent**, in [the version we tested](https://github.com/kphutt/skills/tree/5b8a58fa77e020bf56308d7242845c37e720d7e6/skills/precedent). We have since put its instructions in one file that needs no particular AI tool.

By the rules we set before the test, the result is "No clear difference. That is not proof that there is none". That is about finding flaws. On plans that had held up, our judges said Precedent asked for a needless change far more often: 10 times in 19, against 3 for the plain question and 2 for the short prompt. Judges from another company saw a much smaller gap.

## What the judges counted

We counted 34 of the plans as having a flaw, because their own projects later changed them and wrote down why. We call that reason "the flaw" on this page, though another reader might judge the first plan differently. The other 20 were still in use at least two years later, and we found no record of the project calling the decision a mistake. We say that those held up. One plan in each group dropped out before the judging, which leaves 33 and 19.

![Found the flaw, on 33 plans with one: plain question 6, short prompt 5, Precedent 7. Needless advice on 19 plans that held up: plain question 3, short prompt 2, Precedent 10.](pictures/result-light.svg)

| | Plain question | Short prompt | Precedent |
|---|---|---|---|
| Advice that found the flaw, meaning the project's own later reason for changing the plan, on 33 plans | 6 | 5 | 7 |
| Useful advice, on the same 33 | 24 | 30 | 17 |
| Needless advice, on 19 plans that held up | 3 | 2 | 10 |
| The same advice every time, on 9 plans asked three times | 2 | 1 | 5 |
| Time for a typical answer | 1.4 minutes | 2.5 minutes | 2.5 minutes |
| Text read and written for a typical answer, in tokens (pieces of words) | 338,000 | 860,000 | 591,000 |

"Useful" means the judges found the advice right and worth acting on. It can be useful and still be about something other than the flaw. "Needless" means the advice was wrong or not worth acting on. In this test it was always the second, because the judges found the main claim of every answer right, in all three groups.

Advice can also find the flaw and still not be worth acting on. That was so for 5 of Precedent's 7, 1 of the plain question's 6 and 0 of the short prompt's 5.

We were looking for a skill that is way better than just asking. Before the test, we set two marks for that, and Precedent had to pass both, by our main judges' votes and again by the second company's:

1. **Find the flaw on at least 9 more plans than each of the others, by more than luck would explain.** It found 1 more than the plain question and 2 more than the short prompt. Luck alone could easily do that.
2. **Give needless advice at most 15 percentage points more often than the other two do on average.** By our main judges' count, it was 39 points more often.

So it missed both. If you want advice on a plan, the [short prompt](expert.md) is yours to copy. By our main judges' count, it was useful more often than Precedent and needless less often. On useful advice, it was 39 percentage points ahead of Precedent (95% range: 21 to 58), and the plain question was 21 ahead (0 to 39). We had set no mark for that, so it decided nothing.

## Where the judges disagreed

The judges were AI and weren't told where the advice came from. Our main judge was the model Opus 5.6. The same model gave the advice and wrote the short prompt. The table above goes by its votes. A second company's model, GPT-6.3 Astra, then voted again on the two things that decide the result. Both counts below also apply [our rule about sources](#were-the-sources-real). No person checked the votes.

| | Plain question | Short prompt | Precedent |
|---|---|---|---|
| Found the flaw, by our main judges' count | 6 | 5 | 7 |
| Found the flaw, by the second company's | 7 | 6 | 8 |
| Needless advice, by our main judges' count | 3 | 2 | 10 |
| Needless advice, by the second company's | 2 | 0 | 3 |

They agree that nobody was clearly ahead at finding flaws. They disagree on needless advice. By the second company's count, Precedent was 11 points above the average of the other two, inside the limit of 15. In an earlier try, its judges had also let through most of the advice that ours called needless, so we expected a gap like this. We can't say which count is closer to what a person would think.

## What we saw in the needless advice

The AI agent that ran this test also read the 10 pieces from Precedent that our judges called needless. Most did one of these:

- guard against something rare or imagined
- write down what the project already did
- add more machinery than the gap called for
- undo something the plan had kept simple on purpose

## What this doesn't show

| You might think | But |
|---|---|
| Precedent finds more flaws, just not many more | Its lead over the plain question could be as low as -12 percentage points or as high as 18, and over the short prompt from -9 to 24. Those are 95% ranges, from redrawing the plans, and both include zero. |
| Precedent is no good | With so few plans, even a much better skill can miss the marks. In [our simulations](what-better-means.md), one that finds the flaw 60% of the time, against 15% and 20%, passes about 3 times in 4 if all three give needless advice on a quarter of the plans that held up. |
| It can't warn you that somebody has already built what you're planning | We hardly tested that, though it's a large part of what Precedent is for. A careful reader could have found most of these flaws in the plan or the project's own files. |
| The gap in needless advice comes only from the advice | Judges saw a short form of each answer, made by AI. We had to redo 47 of Precedent's 52, 23 of the plain question's and 15 of the short prompt's, mostly because something was left out. We can't rule out that this moved some votes. |
| It would go the same way with another AI model, or with another search tool | We tested one model, on December 26, 2026 (UTC). The version we tested preferred a search tool called Exa, and none of the three had it. |
| Every plan clearly belongs in its group | For 32 of the 34 with a flaw and 7 of the 20 that held up, a careful reader could argue with our choice. |
| Needless advice would be as common on newer plans | All 20 plans that held up were written before 2025, and 28 of the 34 with a flaw were written later. So we measured needless advice only on older plans, with today's web. |

## Were the sources real?

We picked up to three sources from each answer, 466 in all. We could check 454 of them. The checkers called none of those made up, and one wasn't what the answer said it was.

| | Plain question | Short prompt | Precedent |
|---|---|---|---|
| Sources named, up to three an answer | 154 | 156 | 156 |
| Clear enough to check, and the page opened | 149 | 155 | 150 |
| Real | 148 | 155 | 150 |
| Real, and says what the answer claims | 146 | 155 | 150 |

By our rules, advice can't count as useful or as finding the flaw if the checkers find that its main source is false or doesn't say what the advice claims. An answer loses nothing for naming no source, or one we couldn't check. The checkers found a false main source 3 times, all with the plain question. Without that rule, the plain question would have been useful on 25 plans and would have tied Precedent at 7 flaws found.

<details><summary>More counts we promised before the test</summary>

None of these decides anything. Each cell gives the plain question, the short prompt and Precedent, in that order.

| Leaving out the plans | Found the flaw, on plans with one | Needless, on plans that held up |
|---|---|---|
| whose later story the model that gave the advice told correctly at least once when we asked it three times before the test | 6, 5, 7 of 33 | 2, 2, 9 of 18 |
| whose flaw shows only with a fact from outside the project | 5, 3, 7 of 29 | 3, 2, 10 of 19 |
| where a careful reader could argue about our choice | 0, 0, 0 of 2 | 2, 1, 8 of 13 |
| that came with their code already written | 3, 2, 3 of 15 | 2, 1, 7 of 16 |
| where we found a better way that was already public that day | 1, 1, 2 of 4 | 3, 2, 10 of 19 |
| where we couldn't find one | 5, 4, 5 of 29 | 3, 2, 10 of 19 |

| Also counted | Plain question | Short prompt | Precedent |
|---|---|---|---|
| Needless advice, leaving out advice whose main source is newer than the plan | 2 of 15 | 1 of 15 | 9 of 16 |
| Needless advice, leaving out advice whose main source has no clear date | 2 of 11 | 1 of 10 | 2 of 6 |
| Answers that lean on an outside claim and name no source for it | 2 | 1 | 2 |
| Looks at the web in a typical answer | 10 | 23 | 24 |
| Looks we refused, because they matched our list of blocked pages and names | 74 | 68 | 39 |
| Web answers we held back, because they showed the project's own pages or name | 20 | 38 | 31 |
| Answers that said "leave the plan alone" | 0 | 0 | 0 |

One run of the short prompt still saw what later happened to its plan. We set it aside and ran it again, as our rules say.

</details>

<details><summary>What went differently from our plan</summary>

- **We changed the main mark before the test.** It was "useful". Then the short prompt was useful on 37 of 40 plans in [our Catalyst test](../catalyst/), and on 16 of 18 of those plans when we tried it again with web search, so there was too little room to win. We switched to "found the flaw" before any counted answer on these plans.
- **This is a first look.** After we froze the rules, we also reworded three of the judges' questions and fixed the scripts, all before the first counted answer. [Every change](mends.md).
- **Two plans dropped out.** For each, one answer still had no short form that matched it after three more tries. The rules page doesn't mention this case. The script that ran the test does: it drops such a plan for all three ways of asking, before any judging, and allows two at most. Counting both in the way that helps Precedent most wouldn't change the result.
- **We asked 10 plans three times, but count 9.** One of the extra answers had the same trouble with its short form.
- **We found 34 plans with a flaw, not the 40 we wanted.** Our list of possible plans ran out.

</details>

## Check it yourself

The prompts, answers and votes are in [the records folder](records). Before the first counted answer, we posted [a fingerprint of the test's files](https://github.com/kphutt/skills/pull/105#issuecomment-8083372300). It covers the rules, prompts, links to the plans and scripts, and 45 of its 64 files here still match it. We cut text from the others or left them out.

Before publishing, we cut 18,921 passages out of 1,046 of the record files, so some answers and votes aren't complete. About half of the cuts are web pages that the AI read, because those are other people's text. The address and time of each look are still there, except where we cut those too. For 16 of the 54 plans, all the text of the answers and the judges' reasons is gone, but the votes and numbers are still there. So is each yes or no on whether the model that gave the advice already knew a plan, but not what it said. We counted the scores from the uncut records.

The notes on what each project later changed are ours, not the projects', and we cut the sentences there that we read as a verdict on someone's work. We did the same in some of the judges' reasons. All 54 plans are [links to the exact version we used](plans.md), not copies: for 3 of them we found no license in that version, so we linked to all of them.

To recalculate our score from the published votes, run `python check.py locked` in the folder `evals/precedent/records`. A second AI agent, not told the result, also rebuilt the counts that decide the result from the judges' raw replies, with its own script, and they matched. [How the test works and how to run it again](../first-two-tests.md).
