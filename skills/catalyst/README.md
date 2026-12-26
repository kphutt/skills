# catalyst

Kind: agent

Runs the Catalyst method on a plan, idea or doc: it pictures the ideal version, measures the gap to it, and commits to the single best move, or says plainly that there is none.

- Needs: Claude Code. Copy this folder to `.claude/skills/` and `agents/catalyst.md` to `.claude/agents/`, so the agent is listed as `catalyst`.
- Heads up: it uses web search and fetch to check what your artifact claims and the outside sources it cites. Running it can send parts of your artifact to outside search and fetch services, so do not point it at anything you would not want leaving your machine.
- Adds: No files beyond the two copies above.
- Check: The reply names one move with its reason, or says that no move clears the bar.
- When to use it: Before you build from a plan or ship a doc, to make it better without making it worse.

Status: works today in Claude Code, installed as described in Needs. Nothing here shows it finds more than simply asking an AI tool to improve your plan: we [tested it on 60 plans](../../evals/catalyst/README.md), and our judges weren't good enough to say.

## Before and after

Input, a short plan pasted after `/catalyst`:

```text
Plan: add a settings page with 14 options so users can tune everything. Ship in one release.
```

Output, from one real run on 2026-12-24 with Claude Opus 5.6, the first and only try. It is shortened: `[...]` marks each cut, and heading, bold and link marks are left out.

```text
The ideal
[...] Each option exists because reasonable users need *different* values. If one value suits
nearly everyone, it is a default, not a setting. [...]

The gap
The plan commits to a quantity without a reason for any item in it. [...]

Verdict: structural
Rewording or phasing the plan would not fix it. [...]

The one move
Replace the fixed count with an admission rule, and cut every option that fails it. [...]
"Users like ___ need this set to ___, while users like ___ need it set to ___, and we know
because ___." [...]

Case against, and the falsifiable check
It could cut real needs. Demand may be undocumented, especially in a new product [...]
If 12 or more pass with real evidence, drop this move [...]
```

## How it works

The skill in `SKILL.md` finds the artifact and hands it, in full, to the agent in `agents/catalyst.md`. The method lives in the agent:

1. Backcast the ideal: describe what the artifact would be if it fully met its own goal.
2. Measure the gap between the artifact and that ideal.
3. Ask whether each gap is structural or only a matter of framing.
4. Commit to the single move that closes the most gap without making anything worse, or to honest silence when no move is worth making.

The skill then passes the agent's verdict back word for word.

## Files

- `SKILL.md`: the command that finds the artifact and dispatches the agent.
- `agents/catalyst.md`: the method.
- `docs/catalyst-vs-precedent.html`: a page that compares Catalyst with [precedent](../precedent/README.md).
- `design/`: the design history, with the concept and research, the first version of the prompt, and a later brief for revising it. It is kept as a record, not as instructions.
