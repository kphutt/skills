# Does Catalyst give better advice? Our judges weren't good enough to say

[Catalyst](../../skills/catalyst/) is a skill: a set of instructions an AI follows to find the one change that would improve a plan most. We tested whether its advice beats just asking.

We gave an AI 60 plans from public software projects, each a written decision on how to build something, and asked for that one change in three ways. Each time, it could read the plan and the project's files:

- **Plain question:** "Read plan.md. What one change would improve this most?"
- **Short prompt:** [a careful prompt](expert.md) of at most 120 words. An AI wrote it and then shortened it, without seeing Catalyst or any of the plans.
- **Catalyst**, in [the version we tested](https://github.com/kphutt/skills/tree/5b8a58fa77e020bf56308d7242845c37e720d7e6/skills/catalyst). We have since put its instructions in one file that needs no particular AI tool.

The model claude-opus-5-6, in the tool Claude Code 2.1.353, did all of that. It was also our judge. It saw each answer cut down to its one change, and wasn't told where it came from. To check our judges, a second company's model, gpt-6.3-astra in the tool Codex, judged the advice on 12 of the plans too. One answer there said to leave the plan alone, which left 35 pieces of advice. The two disagreed on 8. Our limit, set before the test, was 1 in 5, so 7 here. No person checked the votes. So the official result is "the judges weren't good enough to say; and asked again, the skill gives the same advice less often than another side". The second half means that Catalyst repeated its advice on 3 plans, and the plain question on 4.

## What the judges counted

We counted 40 of the plans as having a flaw, because their own projects later changed them and wrote down why. The other 20 had held up for at least two years. The counts below use one answer from each way of asking for each plan.

![Useful advice on 40 plans with a flaw: plain question 29, short prompt 37, Catalyst 36. Needless advice on 20 plans that held up: plain question 9, short prompt 2, Catalyst 4.](pictures/result-light.svg)

| | Plain question | Short prompt | Catalyst |
|---|---|---|---|
| Useful advice, on 40 plans with a flaw | 29 | 37 | 36 |
| Advice that found the flaw the project later fixed, on the same 40 | 5 | 8 | 6 |
| Needless advice, on 20 plans that held up | 9 | 2 | 4 |
| Time for a typical answer | 12 seconds | 74 seconds | 84 seconds |
| Text read and written for a typical answer, in tokens (pieces of words) | 24,000 | 301,000 | 212,000 |

"Useful" means the judges found the advice right and worth acting on. It can be useful and still be about something other than the flaw the project later fixed. "Needless" means the advice was wrong or not worth acting on. Every way of asking was free to say "leave the plan alone", but only one of the 180 answers did. It came from the short prompt, on a plan with a flaw, so by our rules it counted as not useful.

We also asked about 10 of the plans three times. Catalyst gave the same advice every time on 3, the short prompt on 3 and the plain question on 4. Two Catalyst runs looked into the test's own folder. By our rules, we set them aside and ran them again.

To be called way better, Catalyst had to pass several marks. One was to be useful on at least 10 more of the 40 plans than each of the others. Even if you trust the judges, it wasn't: it was 7 ahead of the plain question and 1 behind the short prompt. So we found no clear gain in advice over the short prompt, which is yours to copy. A typical Catalyst answer did use 30% fewer tokens than the short prompt's.

## What this doesn't show

| You might think | But |
|---|---|
| Catalyst beats a plain question | It was useful on 7 more plans. That could be luck: we drew 40 plans at random from these 40 many times, putting each plan back after its draw. In about 97 of 100 tries, the lead was between 0 and 14. |
| Catalyst is no good | The short prompt was useful on 37 of 40. Even a perfect 40 would lead it by only 3, and we asked for 10. That's a fault in our test. |
| Useful advice finds the flaw the project later fixed | Mostly it didn't. No way of asking found it on more than 8 of the 40 plans. |
| It would go the same way in an ordinary chat, or with web search | We used a coding tool with the project's files, and the web was closed to all three. Catalyst is told to check facts on the web, so that part wasn't tested. |
| It would go the same way with another AI model | We tested one, on December 25, 2026. The main judges are the same model. |
| All 40 plans clearly had a flaw | For 33 of them, a careful reader could argue that we shouldn't have counted them. |

## Where the judges disagreed

| Useful, by each set of judges | Plain question | Short prompt | Catalyst |
|---|---|---|---|
| Our judges | 9 of 12 | 10 of 11 | 11 of 12 |
| The second company's judges | 10 of 12 | 8 of 11 | 12 of 12 |

The second company's judges liked Catalyst's advice a little more than the short prompt's, but 12 plans are too few to tell. In 6 of the 8 disagreements, both sets agreed that the problem was real and differed on whether the change was worth making. Our instructions left that too open. We'll try clearer ones for later tests, but this result stays as it is.

<details><summary>The counts without some of the plans</summary>

Before the test, we promised to show these too. They don't decide anything. Each cell gives the plain question, the short prompt and Catalyst, in that order.

| Leaving out the plans | Useful, on plans with a flaw | Needless, on plans that held up |
|---|---|---|
| where the model that gave the advice, asked beforehand, said rightly what happened later | 27, 35, 34 of 38 | 9, 2, 4 of 20 |
| whose flaw shows only with a fact from outside the project | 22, 29, 28 of 31 | 9, 2, 4 of 20 |
| where a careful reader could argue about our choice | 6, 7, 7 of 7 | 8, 2, 3 of 16 |
| that came with their code already written | 15, 14, 15 of 16 | 5, 2, 3 of 14 |

</details>

## Check it yourself

The prompts, answers and votes are in [the records folder](records). Before publishing, we cut 8,308 passages out of 677 of its files, so some answers and votes aren't complete. For 21 of the 60 plans, all the text of the answers and the judges' reasons is gone, but the votes and numbers are still there. We counted the scores from the uncut records. The notes on what each project later changed are ours, not the projects', and we cut the sentences that we read as a verdict on someone's work. We also left out our notes on picking the plans, so links to `pool` in the rules don't work. All 60 plans are [links to the exact version we used](plans.md), not copies: for 11 of them we found no license in that version, so we linked to all 60 instead of copying them. A second AI agent counted the raw votes again with its own script and got the same counts. [How we picked the plans, how the test works and how to run it again](../README.md).
