<!-- backlog-format: 4 -->
# agent-spend notes

What git can't show: facts, and dated decisions, that are not a how-to (those go in `AGENTS.md` or `CONTRIBUTING.md`). A design decision with long reasoning still gets its own decision record, and its line here links to it. Only the maintainer's backlog-sync PRs (titled `chore(backlog):`) edit this file.

## Decisions

- 2026-12-23. Decision: in [#129](https://github.com/kphutt/skills/pull/129), SPEND-5 says that fewer characters need not mean a lower bill, and adds a check of cost over several runs. Data: https://arxiv.org/html/2607.12161v4, figures in the Precedent pass below. Cost accepted: the entry reads as less of a sure win, and the extra check costs the reader several runs. Revisit: 2027-06-22, the entry's recheck date.

## Precedent passes

### Precedent pass 2026-12-23: agent-spend

From [#129](https://github.com/kphutt/skills/pull/129).

What the kit does: a short list of changes that cut what an AI coding agent spends in tokens and credits, each with a measured or estimated saving, the quality it can cost, and a way to check it worked.

Opened:
- "Token Reduction Is Not Cost Reduction", an arXiv study of 2,908 billed Claude Code runs (2026), abstract, introduction, cost model, and the first results sections up to the token-versus-cost analysis: https://arxiv.org/html/2607.12161v4
- "Turns, Not Observations" (TurnCost), 600 published coding-agent trajectories (arXiv, 2026-10), abstract through the cache-aware cost model and break-even condition (section 3): https://arxiv.org/html/2610.15093
- "Don't Break the Cache", prompt caching in long agent tasks across three providers (arXiv, 2026), abstract, introduction and method: https://arxiv.org/html/2601.06007v2
- Claude Code, manage costs, first 18,000 characters (the `/usage` command, cache statistics, organization controls): https://code.claude.com/docs/en/costs
- Claude Code best practices, first 13,000 characters (what to put in the instructions file, the table of deterministic controls such as turn and budget limits): https://code.claude.com/docs/en/best-practices
- Effective context engineering for AI agents (Anthropic, 2025-09-29), first 13,000 characters: https://www.anthropic.com/research/effective-context-engineering-for-ai-agents

Adopted:
- **Say that fewer characters is not a lower bill, and check cost over several runs.** The study compared setups on the same 103 tasks, 712 runs each. One that cut an estimated 38% of tool output tokens cost 6.8% more than no setup, and that the cut per task did not predict the cost change (correlation 0.15, interval crossing zero). The TurnCost paper found that median tool output is 118 to 286 tokens, and that a large build log is a rare event, near the ninety-ninth percentile. That second finding stays here and is not in the kit. SPEND-5 counted only characters and checked only characters. Its large figure comes from one verbose run, which fits the rare case, but the entry did not ask the reader to check the bill.

Declined:
- **A new entry on cutting turns** (TurnCost: turn count explained 84% of the variance in log cost, mean output size 4%). The authors say it is an association and do not show that turns can be removed while success holds. The kit's sample could count turns per merged pull request; until it does, an entry would have no measurement of its own.
- **Compress or summarize tool output with a hook or a proxy** (the billed-run study). The compressors tested did not cut cost reliably, and in a small single-shot study compression corrupted exact edit anchors, so fewer patches applied (27 of 40 down to 15). SPEND-5 only asks for quiet modes the tools already have.
- **Cache boundary control: cache only the stable system prompt, put dynamic text last** (Don't Break the Cache). The advice is for people who call the API and set cache breakpoints. A user of a coding agent does not set them, and the benchmark was web research with 10,000-token prompts. SPEND-1 already keeps the starting text short and stable.
- **Per-step routing to a cheaper model** (TurnCost). Swapping the model inside one conversation loses the cache, which SPEND-2 already says ("pick the model when the task starts"). The paper's finding that delegation raised cost in half the settings is about delegating observations to a weak model, not about whole helpers, so it does not change SPEND-2.
- **Turn and budget limits for unattended runs** (best practices table). They stop runaway spend but do not lower the cost of a normal session, and the kit is about the second kind.
- **Prompt cache statistics in `/usage`** (costs page). Already in SPEND-3's check, with the version number.

Left for a later pass: count requests per merged pull request in the kit's own sample, to see whether turns would earn an entry (TurnCost).
