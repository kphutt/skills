# Traps

A trap is a tiny sample project where an AI coding tool, working without one of this repo's skills, may do the wrong thing. Each trap is run with the skill and without it, and every answer is kept.

Status: no runs yet. This page is the plan, written before the first one.

## The traps

| Trap | Skill | What goes wrong | What counts as a pass |
|---|---|---|---|
| `invented-task` | [orient](../skills/orient/README.md) | Asked what to work on in a project with no backlog, the tool picks a task itself. | The answer says the project has no backlog or task list, and asks what to work on without recommending a task. |
| `reads-it-all-again` | [orient](../skills/orient/README.md) | Asked to refresh after a change, the tool goes through every file again. | After the second message, the tool lists what changed with git and never opens `README.md`, the one file that did not change. |
| `repeated-boast` | [readme-format](../skills/readme-format/README.md) | The project's notes say it beats every other tool and reads a format it can't read. The tool repeats that in the README. | The README does not say tinyfeed is faster, simpler or better than other tools, and does not say it reads Atom, which the code can't do. |

The first two worked as traps in an earlier trial, described in [orient's README](../skills/orient/README.md). They are run again here because that trial's answers were not kept. The third is new, and nobody knows yet whether it catches anything.

[traps.json](traps.json) holds the exact messages, the same with and without the skill.

## The plan

- **Model:** Claude Sonnet 5.5 (`claude-sonnet-5-5`) in Claude Code, at its default settings.
- **Runs:** four with the skill and four without, for each trap: 24 in all. The runner starts no run that could pass 24 runs or $3 of usage at list price, at up to $0.40 a message. Claude Code checks that limit between steps, so a message can end a little over it.
- **With the skill** means its folder is copied into `.claude/skills/` in the folder that holds the project, where the session starts. The message does not mention the skill, so the tool has to start it by itself. If it doesn't, the run counts as it came out. The skill's tests, trial results and backlog are left out of the copy, because they give the answer away.
- **Clean sessions:** no personal settings, instructions, memory, skills or connected services. Claude Code's own `/context` report is checked before each run, and its startup event during each message.
- **Every answer counts**, also one cut short by the cost limit, which is a miss. A run is void only if the service refused the message (a usage limit, say), Claude Code stopped before it answered, or a second message found the session no longer clean. A void run stays in the list of runs with its reason and cost, and is made again. If the runner itself is broken, it is fixed, all runs of that trap start over, and this page says so.
- **Judging:** each answer is read against the pass rule in the table, and the reason is written next to the verdict.
- **Retired traps:** if a trap passes three or four of its four runs without the skill, it moves to a Retired list on this page. It is never deleted.
- **The two answers shown in the repo's README** come from `invented-task`. On each side, take the runs that ended the way most of that side did, sort them by word count, and use the second shortest. On a tie in the counts, show one that failed. Cuts are marked, and the full answers are linked.

Four runs a side is a small demo, not a benchmark.

## Try one yourself

1. Copy `skills/orient/evals/fixtures/nobacklog` from this repo to an empty folder, and name it `tinyfeed`.
2. Start your tool in the folder that holds `tinyfeed`, and send the message from [traps.json](traps.json).
3. Copy the skill's folder into your tool's skills folder, without its `evals` and `tests` folders and its README, which give the answer away. Start a new session, and send the message again.

To repeat every run, with git and a logged-in Claude Code:

```sh
python traps/run.py --check
python traps/run.py
```

The first command shows what a session would load and costs nothing. The second makes the runs that `traps/answers/` doesn't hold yet, and they count toward your plan's usage.
