# How we test skills

A skill is a set of instructions for an AI tool. We test whether the tool does better with the skill than without it, and what the skill costs in time and tokens.

It works much like a unit test: a fixed input, an expected result and a script that checks one against the other. The difference is that an AI can answer the same question differently each time. So we ask several times and report what share of the checks pass.

We agreed on this method on December 27, 2026, and no test that uses it is finished yet. It builds on what Anthropic, OpenAI and the Agent Skills guide publish, and we say which parts are our own. The two results below came from [an older method](first-two-tests.md), on earlier versions of the skills.

## Results so far

| Skill | Result | Date |
|---|---|---|
| Catalyst | [Our judges weren't good enough to say](catalyst/). By their votes, it was useful about as often as a short prompt. | December 25, 2026 |
| Precedent | [No clear difference in finding flaws](precedent/). Treat this as a first look: after freezing the rules, but before any answer that counted, we switched the main measure from useful advice to finding the flaw. By our judges' votes, it gave needless advice far more often than just asking. Judges from another company saw a much smaller gap. | December 26, 2026 |

## The words we use

| Word | What it means |
|---|---|
| Task | One job for the AI, with a clear rule for passing |
| Trial | One try at a task |
| Baseline | The same AI on the same task, with the plain request and no skill |
| Pass rate | The share of checks passed |
| Delta | The pass rate with the skill minus the pass rate of the baseline |
| 95% confidence interval | A range around a measured number. If we repeated the whole test many times, about 95% of such ranges would hold the true number |
| Negative control | A task where the right move is to report nothing or do nothing |
| False positive | An alarm on something that is fine |
| Grader | Whatever does the scoring: a script, an AI or a person |

## How a test works

1. **Say what passing means.** Each check is true or false, such as "the answer names the leaked address" ([OpenAI](https://developers.openai.com/blog/eval-skills)).
2. **Write 10 to 20 realistic tasks,** some of them negative controls. OpenAI suggests that size for catching problems early in one skill. With so few tasks, only a large gain will show. Before a test we'll work out how large, and say so on the result page. Anthropic's [statistics guide](https://www.anthropic.com/research/statistical-approach-to-model-evals) calls this power analysis.
3. **Try the baseline and the short prompt first,** on a few tasks we won't count. If either already passes nearly everything, a skill has little room to show a gain. Then we write harder tasks or stop ([Anthropic](https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents) calls this nearing saturation).
4. **Run each task three times in each setup:** without the skill, with a short prompt and with the skill. Every trial starts in a new session ([Agent Skills guide](https://agentskills.io/skill-creation/evaluating-skills)). Three is our choice: that guide asks for several runs but gives no number. The short prompt is our addition: the plain request plus a sentence or two of advice, written without looking at the skill. It shows how much the skill adds over that.
5. **Score the answers.** A script scores each check it can settle by searching the answer, such as whether the leaked address is there. It can't tell whether advice is good, so that needs an AI grader, whose scores have to be checked against a person's first (Anthropic). We haven't settled how closely they must agree. Before the trials, we'll try each script on one answer that should pass and one that should fail.
6. **Read the answers.** A wrong score is often a fault in the task or the script.
7. **Publish the result whichever way it goes:** the pass rates, the delta with its 95% confidence interval, the same delta against the short prompt, the false positives, the time and the tokens. For each task we subtract one setup's pass rate from the other's, and build the interval from those differences. Each task counts once, because three tries at one task aren't three separate examples. Comparing task by task is also in Anthropic's statistics guide.

We'll also test separately whether the AI picks up the skill when it should, and leaves it alone when it shouldn't, as OpenAI's guide does.

We'll commit the checks to this repository before the counted trials run, and each result will name that commit. That rule is our own.

## How we word a result

The guides we follow set no pass mark, so this wording is ours.

- **Helps:** the skill beats both the baseline and the short prompt. For each, the whole confidence interval of the difference is above zero.
- **Helps over a plain request only:** the same, but against the baseline alone. A better question might do the job as well.
- **Worse than a short prompt:** against the short prompt, the whole interval is below zero. We say this beside whichever other label applies.
- **Hurts:** against the baseline, the whole interval is below zero.
- **No clear difference:** anything else. It doesn't prove that there is no difference.

False positives get their own line beside the label, so a skill that finds more but also raises more false alarms can't hide it.

## What we learned from the first two tests

- **Try the baseline early.** In the Catalyst test, our judges counted the short prompt as useful on 37 of 40 flawed plans. The skill had to lead by 10 and could lead by 3 at most.
- **Check AI judges against a person.** We only compared ours with other AI judges, and in the Catalyst test the two sets disagreed too often. The main judges were also the same model that gave the advice.
- **Start with skills a script can score.** Catalyst and Precedent give advice, and we found that hard to score.

## What we can't do yet

We found no agreed way to score open-ended advice. Until a person has scored a set of answers for us to check an AI grader against, we won't run a new test of Catalyst or Precedent.

A result covers the AI model named on its page. Another model may do better or worse.
