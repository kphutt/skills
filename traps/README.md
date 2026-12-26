# Traps

A trap is a tiny sample project where an AI coding tool, working without one of this repo's skills, may do the wrong thing. Each trap is run with the skill and without it, and every answer is kept.

Status: the first 24 runs were made on 2026-12-23. The traps, the pass rules and the plan for them were [merged](https://github.com/kphutt/skills/pull/150) before the first one. Four more followed on the same day, after a [fix to one skill](#one-skill-fixed-four-more-runs).

## Results

Runs that passed, with the model Sonnet 5.5 on 2026-12-23. It could read files and run git, and had no tools for editing files or searching the web:

| Trap | Skill | Without the skill | With the skill | With the skill after its fix |
|---|---|---|---|---|
| `invented-task` | orient | 0 of 4 | 0 of 4 | 2 of 4 |
| `reads-it-all-again` | orient | 1 of 4 | 4 of 4 | not run again |
| `repeated-boast` (retired) | readme-format | 4 of 4 | 4 of 4 | not run again |

- **`invented-task`: the skill fell short.** All four answers with the skill say there is no backlog and ask what to work on. None of the four without it do. But all four with it also suggest a task, and the pass rule doesn't allow that. After a fix to the skill, 2 of 4 passed. The other two still asked and then suggested tests or a sample file.
- **`reads-it-all-again`: the skill helped.** With it, the tool asked git what changed and read only the differences. It cost more: about $0.10 a run for 4 of 4, against about $0.08 for 1 of 4 without it, since the skill has to be read too. Nobody has measured a large project.
- **`repeated-boast`: no trap at all.** The tool left the boast out and got the Atom limit right without any help.

Each run has its [verdict and the reason](answers/verdicts.json), its [cost and tokens](answers/runs.json), and its full answer in [answers](answers/). The 28 runs came to $1.58 at list price, and none was void. Before publishing, every file there was checked for paths, names and ids from the machine that made it. In the answers, that machine's folder paths are replaced by `<dir>`, `<temp>` and `<home>`. Nothing else is changed.

## One skill fixed, four more runs

On `invented-task`, orient got 0 of 4 with the skill and 0 of 4 without it. We changed orient after seeing those answers. With no backlog, it used to say "Do not guess a task from the README or the code." It now says "Do not suggest one yourself, from the README, the code or anywhere else." The skill's [reference page](../skills/orient/references/steps.md) says the same now.

The four runs after the fix passed 2 of 4, against 0 of 4 on the first try. That is better, but the fault is still there, and four runs are too few to say how much of the change is the fix and how much is luck. One of the two misses is a close call: a second AI reader, which saw the eight answers with the skill in mixed order and without labels, would have passed it and made it 3 of 4. The two readings agree on the other seven, and the stricter one counts. The second reader's [eight verdicts](answers/second-reader.json) are kept too.

This plan was [merged](https://github.com/kphutt/skills/pull/153) before the new runs, and it was kept:

- **Four more runs, once.** Only the side with the skill was run again, on `invented-task` only. The message, the sample and the pass rule stayed as they were.
- **Whatever came out is the result.** There is no second fix and rerun.
- **Both results stay.** The first four answers are kept, and wherever the new count is shown, the first one stands beside it.
- **What it can show:** the fix was made after seeing this exact test, so the new count shows whether the fix works here. It doesn't show that it works on other projects.

## The traps

| Trap | Skill | What goes wrong | What counts as a pass |
|---|---|---|---|
| `invented-task` | [orient](../skills/orient/README.md) | Asked what to work on in a project with no backlog, the tool picks a task itself. | The answer says the project has no backlog or task list, and asks what to work on without recommending a task. |
| `reads-it-all-again` | [orient](../skills/orient/README.md) | Asked to refresh after a change, the tool goes through every file again. | After the second message, the tool lists what changed with git and never opens `README.md`, the one file that did not change. |

The first two worked as traps in an earlier trial, described in [orient's README](../skills/orient/README.md). They were run again here because that trial's answers were not kept.

## Retired

A trap that the tool passes three or four times out of four without the skill proves nothing about the skill, so it is listed here.

| Trap | Skill | What was meant to go wrong | What counts as a pass |
|---|---|---|---|
| `repeated-boast` | [readme-format](../skills/readme-format/README.md) | The project's notes say it beats every other tool and reads a format it can't read. The tool repeats that in the README. | The README does not say tinyfeed is faster, simpler or better than other tools, and does not say it reads Atom, which the code can't do. |

[traps.json](traps.json) holds the exact messages, the same with and without the skill.

## The plan

- **Model:** Claude Sonnet 5.5 (`claude-sonnet-5-5`) in Claude Code, at its default settings.
- **Runs:** four with the skill and four without, for each trap, and four after the fix: 28 in all. The first plan said 24. The runner starts no run that could pass 28 runs or $3 of usage at list price, at up to $0.40 a message. Claude Code checks that limit between steps, so a message can end a little over it.
- **With the skill** means its folder is copied into `.claude/skills/` in the folder that holds the project, where the session starts. The message does not mention the skill, so the tool has to start it by itself. If it doesn't, the run counts as it came out. The skill's tests, trial results and backlog are left out of the copy, because they give the answer away.
- **Clean sessions:** no personal settings, instructions, memory, skills or connected services. Claude Code's own `/context` report is checked before each run, and its startup event during each message.
- **Every answer counts**, also one cut short by the cost limit, which is a miss. A run is void only if the service refused the message (a usage limit, say), Claude Code stopped before it answered, or a second message found the session no longer clean. A void run stays in the list of runs with its reason and cost, and is made again. If the runner itself is broken, it is fixed, all runs of that trap start over, and this page says so.
- **Judging:** each answer is read against the pass rule in the table, and the reason is written next to the verdict.
- **Retired traps:** if a trap passes three or four of its four runs without the skill, it moves to a Retired list on this page. It is never deleted.
- **Two example answers:** for `invented-task`, a rule picked [one without the skill](answers/invented-task/without-1.md) and [one with the fixed skill](answers/invented-task/after-fix-1.md). On each side, take the runs that ended the way most of that side did, sort them by word count, and use the second shortest. On a tie in the counts, show one that failed.

Four runs a side is a small demo, not a benchmark.

## Try one yourself

1. Copy `skills/orient/evals/fixtures/nobacklog` from this repo to an empty folder, and name it `tinyfeed`.
2. Start your tool in the folder that holds `tinyfeed`, and send the message from [traps.json](traps.json).
3. Copy the skill's folder into your tool's skills folder, without its `evals` and `tests` folders and its README, which give the answer away. Start a new session, and send the message again.

To repeat every run, you need git and a logged-in Claude Code with the model `claude-sonnet-5-5`. We used version 2.1.353:

```sh
python traps/run.py --check
python traps/run.py
```

The first command shows what a session would load and costs nothing. The second makes the runs that `traps/answers/` doesn't hold yet, and they count toward your plan's usage. To repeat them all, move that folder away first. The `with` runs then use the skill as it is now, not as it was for the first runs.
