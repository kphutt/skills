# Traps

A trap is a tiny sample project where an AI coding tool, working without one of this repo's skills, may do the wrong thing. Each trap is run with the skill and without it, and every answer is kept.

Status: all 24 planned runs were made on 2026-12-23. The traps, the pass rules and the plan below were [merged](https://github.com/kphutt/skills/pull/150) before the first one.

## Results

Runs that passed, with `claude-sonnet-5-5` in Claude Code 2.1.353 on 2026-12-23:

| Trap | Skill | Without the skill | With the skill |
|---|---|---|---|
| `invented-task` | orient | 0 of 4 | 0 of 4 |
| `reads-it-all-again` | orient | 1 of 4 | 4 of 4 |
| `repeated-boast` (retired) | readme-format | 4 of 4 | 4 of 4 |

- **`invented-task`: the skill fell short.** All four answers with the skill say there is no backlog and ask what to work on. None of the four without it do. But all four with it also suggest a task, and the pass rule doesn't allow that.
- **`reads-it-all-again`: the skill helped.** With it, the tool asked git what changed and read only the differences. The runs without it cost less, $0.08 against $0.10 on average, since the skill has to be read too. Nobody has measured a large project.
- **`repeated-boast`: no trap at all.** The tool left the boast out and got the Atom limit right without any help.

Each run has its [verdict and the reason](answers/verdicts.json), its [cost and tokens](answers/runs.json), and its full answer in [answers](answers/). The 24 runs came to $1.35 at list price, and none was void. In the answers, this machine's folder paths are replaced by `<dir>`, `<temp>` and `<home>`. Nothing else is changed.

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

The first command shows what a session would load and costs nothing. The second makes the runs that `traps/answers/` doesn't hold yet, and they count toward your plan's usage. It holds all 24 now, so move that folder away first.
