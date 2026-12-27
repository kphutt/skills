# agent-spend

Kind: guide

Status: version 0.1.0. Five entries, each with a measured or estimated saving. The measurements come from one repository: one long session and its helpers for SPEND-1 to SPEND-3, and its test suite for SPEND-5, so treat the shares as an example and take your own.

How to cut what an AI coding agent spends in tokens and credits, while keeping the checks that catch mistakes. It reads as a backlog: take the entries in order, apply one, check it worked, then take the next. It needs no special tooling. The data and the example commands come from one AI coding tool, named under [The sample](#the-sample). Any agent that reports its token use will do.

## Before and after

SPEND-5 on a real command. Before, in verbose mode, the command prints one line for each of 1,071 passing tests, 134,835 characters in all:

```text
python -m pytest -v skills
skills/backlogs/scripts/test_check_all_backlogs.py::test_clean_repo_passes PASSED [  0%]
(one line like this for each other test)
============ 1071 passed, 14 subtests passed in 109.12s (0:01:49) =============
```

After, in quiet mode, the same result takes 1,318 characters:

```text
python -m pytest -q skills
(more lines like the next one)
........................................................................ [ 87%]
(the rest of the dots)
1071 passed, 14 subtests passed in 89.21s (0:01:29)
```

Both name a failing test and show its error. Quiet mode shortens a long comparison of the two values, unless the `CI` variable is set, so rerun that one test with `-vv` when you need all of it. The default mode, with neither flag, prints 2,087 characters. On a Mac or a Linux system with no `python` command, use `python3` instead.

## The sample

One Claude Code session that worked on this repository from 2026-12-11 to 2026-12-22, and the 39 helper agents it started: 2,561 requests to the model. The token counts are the ones the agent logs with each reply. The costs are those counts times the [list price](https://platform.claude.com/docs/en/build-with-claude/prompt-caching) on 2026-12-22, about $179 in all, and are not a bill.

| Where the money went | Cost | Share |
|---|---|---|
| Writing text to the cache | $79.78 | 44% |
| Reading text from the cache | $65.67 | 37% |
| The model's replies | $34.02 | 19% |

The cache is why the first two rows exist. A model has no memory between requests, so the agent resends the whole conversation every time. The provider keeps a copy of the start of it for a while (the cache) and charges far less to read that copy than to process the text again. Reading costs a twentieth of the normal input price on the models in this sample. Writing the copy costs 1.25 times that price if it is kept for 5 minutes, and 2 times if it is kept for an hour.

## How to read an entry

| Field | Meaning |
|---|---|
| Saving | `Measured:` a number, its unit, `n=` the sample size, and how it was counted. Or `Estimated:` a number worked out from a stated basis, with what would measure it. |
| Source | Where the data comes from. |
| Applies when, Does not apply when | The conditions, and how to adapt the entry outside them. |
| Quality it can cost | What you may lose by applying it, and how to keep it. |
| Measured on, Recheck by | When the figures were read, and when to read them again. Tools and prices change, and some entries will stop being true. |

The order is by the most each entry could have saved in the sample, largest first. The entries overlap: the $11.65 in SPEND-1 and the $24.45 in SPEND-3 count some of the same rewriting, so do not add them up. SPEND-4 and SPEND-5 have no such figure and come last.

## SPEND-1: Cut the text every request carries

- **Change:** Shorten what loads at the start of every session: the instructions file, tool and skill lists, and anything a start-up hook adds.
- **Why:** That text is resent with every request, in the main session and in most helpers, whether the task needs it or not. Some helpers start without the instructions file, such as Claude Code's Explore and Plan.
- **Saving:** Measured: the text of each session's first request cost $53.64 over the session, 30% of the sample's cost, n=2,561 requests: $35.10 to read it from the cache, $6.89 to write it the first time and $11.65 to write it again after the cache expired. That is the ceiling, since some of the text is needed. The first request held 92,598 tokens in the main session and a median of 69,115 in the helpers (n=39), the task's own prompt included. Counted by taking that many tokens from the front of every later request, priced as the log says they were billed. Text written after the conversation was compacted is left out, because the log does not show how much of it was starting text. Cutting 10,000 tokens would have saved about $4.40 in reads alone.
- **Source:** The sample above. The vendor gives the same advice: keep the instructions file under 200 lines and move task-specific parts into skills, which load only when used. https://code.claude.com/docs/en/costs
- **How to apply:**
  1. Start a fresh session and look at what fills it (`/context` in Claude Code). Write the total down.
  2. Turn off tool servers, plugins and skills you do not use on this project.
  3. In the instructions file, keep what nearly every task needs: build and test commands, hard rules, where things live.
  4. Move the rest into files the agent opens when needed, and leave one specific line for each, such as "before a release, read RELEASE.md".
- **How to check it worked:** The total from step 1 is smaller in a new session.
- **Applies when:** The starting text holds detail most tasks do not use. Many helpers or long sessions make it matter more.
- **Does not apply when:** The starting text is already short, or every task needs it. If only some helpers need it, cut it for the others: start them with fewer tools and a shorter brief.
- **Quality it can cost:** An agent may not open a file it should have, and miss a rule. Keep any rule that is costly to break in the text that always loads.
- **Measured on:** 2026-12-22.
- **Recheck by:** 2027-03-22.

## SPEND-2: Give well-scoped work to a cheaper model

- **Change:** Run helpers that search, make mechanical edits or read logs on a cheaper model. Keep the stronger one for hard reasoning.
- **Why:** Price per token differs by model, and many steps do not need the most capable one.
- **Saving:** Estimated: up to $26.70, 15% of the sample's cost, from this basis: the helpers' requests to Opus 5.5 cost $53.47, and Sonnet 5.5 costs half as much per token ($2 in and $10 out per million, against $4 and $20). It assumes every one of those helpers could have used Sonnet 5.5 with the same number of tokens, which is not so: some did reviews and design. To measure it, run the same kind of task both ways and compare the cost per finished task, retries included.
- **Source:** The sample above and the [price table](https://platform.claude.com/docs/en/build-with-claude/prompt-caching). The vendor also suggests a cheaper model for lighter, well-scoped tasks: https://code.claude.com/docs/en/costs
- **How to apply:**
  1. Sort your usual steps into mechanical (search, rename, format, summarize a file) and judgment (design, a subtle bug, a security review).
  2. Set the cheaper model for helpers that do the mechanical ones.
  3. Pick the model when the task starts. A switch in the middle empties the cache (SPEND-3).
- **How to check it worked:** Compare cost per model in the usage report, and count retries and reopened tasks. If retries rise for one kind of step, move it back.
- **Applies when:** The step is narrow, and a wrong result is easy to see.
- **Does not apply when:** A miss is costly, as in a schema change, a security review or an action that cannot be undone. Keep the stronger model for that decision, and give the cheaper one only the search that feeds it.
- **Quality it can cost:** More misses. A test or a reviewer has to check the output, whichever model wrote it.
- **Measured on:** 2026-12-22.
- **Recheck by:** 2027-03-22.

## SPEND-3: Do not come back to a large conversation after the cache has expired

- **Change:** Before a wait longer than the cache lasts, finish the piece of work and write down the result. Pick it up in a fresh, small conversation.
- **Why:** Once the cached copy expires, the next request pays to write the whole conversation again.
- **Saving:** Measured: rewriting conversations the cache had held cost $24.45 more than reading them would have, 14% of the sample's cost, n=34 rewrites. 32 of the 34 followed a pause of more than 5 minutes. 25 were in helpers, almost all waiting between 5 minutes and an hour, and the median rewrite was about 150,000 tokens. Only one came with a change of model. Counted as each request that read less than half of the previous request's tokens from the cache while staying at least 70% as large. This is also a ceiling: a fresh conversation has to load its own starting text.
- **Source:** The sample above. By default, the main conversation's cache in Claude Code lasts an hour on a subscription within its included usage and 5 minutes otherwise, and most helpers get 5 minutes. Settings can change both: https://code.claude.com/docs/en/prompt-caching
- **How to apply:**
  1. Do not let a helper sit waiting for a slow job. Have it start the job, report and end. Start a new helper with the result.
  2. Before you leave a long session for longer than its cache lasts, save the state in a file. Come back to a cleared session that reads that file.
  3. Change the model, the effort level and the tool servers between tasks, since a change in the middle can empty the cache too. The vendor's page above lists which changes do.
- **How to check it worked:** Claude Code v2.1.251 or later shows the main conversation's cache misses in `/usage`. For other agents, look for requests with a high cache-write count and a low cache-read count.
- **Applies when:** The conversation is large, and the wait is longer than the cache lasts.
- **Does not apply when:** The conversation is small, or its detail is hard to write down, such as a long debugging trail. One rewrite is then the better price.
- **Keeping the cache for an hour instead:** worth it only with many pauses. For the helpers in this sample it would have saved less than $1 of the $34 their writes cost, because it avoids most rewrites but makes every write dearer.
- **Quality it can cost:** A fresh conversation knows only what was written down. Note the open questions and what was ruled out, as well as the result.
- **Measured on:** 2026-12-22.
- **Recheck by:** 2027-03-22.

## SPEND-4: Clear the conversation between unrelated tasks

- **Change:** Start a fresh conversation when the next task does not need the last one.
- **Why:** Text from a finished task is resent with every later request, and can point the agent at the wrong files.
- **Saving:** Estimated: $1 for every 100 requests that carry 50,000 leftover tokens, from the Opus 5.5 cache-read price of $0.20 per million. The 50,000 is an example. To measure your own, read the context size when a task ends and count the requests that follow.
- **Source:** The [price table](https://platform.claude.com/docs/en/build-with-claude/prompt-caching), and the vendor's page, which advises clearing between tasks: https://code.claude.com/docs/en/costs
- **How to apply:**
  1. When a task ends, write what the next one needs to a file: the state, the open items, the next step.
  2. Clear the conversation (`/clear` in Claude Code), and start the next task from that file.
- **How to check it worked:** The context size at the start of a task is close to the total from SPEND-1.
- **Applies when:** The next task is unrelated, or only loosely related.
- **Does not apply when:** The next step builds on details that are hard to write down. Carry on, or compact the conversation and say what to keep.
- **Quality it can cost:** The agent forgets what it learned. Name the files that matter in the note.
- **Measured on:** 2026-12-22.
- **Recheck by:** 2027-03-22.

## SPEND-5: Keep script and test output quiet

- **Change:** Run checks in their quiet mode, and make your own scripts print only errors and surprises.
- **Why:** What a command prints joins the conversation and is resent from then on. Claude Code keeps very long output out: past about 30,000 characters from a command that succeeds, the agent gets a short preview and a file to read.
- **Saving:** Measured: 37% fewer characters than the default (2,087 down to 1,318) and 99% fewer than verbose mode (134,835), n=1 test suite, one run in each mode. Counted in characters, not tokens. If your agent already runs tests in the default mode, the saving is small. If it uses `-v`, it is large, unless the agent keeps output that long out of the conversation. Fewer characters need not mean a lower bill: in a study of Claude Code on 103 tasks, a setup that cut an estimated 38% of the tool output tokens cost 6.8% more than the same tasks without it (712 runs each way). That setup compressed the output. Quiet flags were not tested.
- **Source:** This repository's test suite, run with `python -m pytest skills`, once as is, once with `-v` and once with `-q`. The study: https://arxiv.org/html/2607.12161v4
- **How to apply:**
  1. Put the quiet command in the agent's instructions (`pytest -q`, `cargo test -q`). With npm, pass the test runner's own quiet option after `--`, such as `npm test -- --test-reporter=dot` for Node's built-in runner when the script is plain `node --test` (after a file name, Node ignores the option); `npm test --silent` hides only npm's own lines.
  2. In your own scripts, print one result line on success, and every error in full.
  3. Turn a warning that repeats per item into a count and a pointer: `12 files skipped, see skipped.txt`.
  4. Write a status line as information, such as `12 checked, 0 failed`, so the agent does not take it for a task.
- **How to check it worked:** Compare the character counts of both modes. Then break one test on purpose, and see that the quiet run still names it and shows the error. For the bill itself, compare the cost of the same kind of task over several runs before and after.
- **Applies when:** The agent reads the output, and most of it reports success.
- **Does not apply when:** You are chasing a hang or a flaky test and need the order of events. Use verbose mode for that run, or send the full log to a file.
- **Quality it can cost:** Quiet mode may cut a long failure message short, so the agent needs a second run for that test. A test that silently stopped running is easier to miss. Keep the count in the summary line and compare it with the last run.
- **Measured on:** 2026-12-22 for the verbose count, 2026-12-24 for the other two.
- **Recheck by:** 2027-06-22.

## Tried, and not backed by the data

**Smaller pull requests.** They may be easier to review, but this repository's data does not show that they take fewer review rounds. Of its 88 pull requests merged up to and including #59 on 2026-12-22, 49 had automated reviews, which stop at three rounds. 11 of the 34 under 150 changed lines reached the third round (32%), and 7 of the 15 larger ones (47%). A gap that size is likely by chance alone with so few pull requests (Fisher's exact test, p=0.36). Tokens spent per merged pull request, over a larger sample, would settle it.

**Testing the tests before a pull request opens.** Mutation testing breaks the code on purpose to see whether a test notices. Doing it early should avoid late review rounds, but nothing here counts how often that happens.

## Sources

Read on 2026-12-22:

- Claude Code, manage costs: https://code.claude.com/docs/en/costs
- Claude Code, prompt caching: https://code.claude.com/docs/en/prompt-caching
- Claude Platform, prompt caching and its price table: https://platform.claude.com/docs/en/build-with-claude/prompt-caching
- The sample described above, and this repository's merged pull requests and tests.

Read on 2026-12-23:

- Weinberger and Hozez, "Token Reduction Is Not Cost Reduction", 2026, the abstract, introduction, cost model and first results sections: https://arxiv.org/html/2607.12161v4
