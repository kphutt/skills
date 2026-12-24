# catalyst

Kind: agent

Runs the Catalyst method on a plan, idea or doc: it pictures the ideal version, measures the gap to it, and commits to the single best move, or says plainly that there is none.

- Needs: Claude Code. Copy this folder to `.claude/skills/` and `agents/catalyst.md` to `.claude/agents/`, so the agent is listed as `catalyst`.
- Heads up: it uses web search and fetch to check the outside sources your artifact cites. Running it can send parts of your artifact to outside search and fetch services, so do not point it at anything you would not want leaving your machine.
- Adds: No files beyond the two copies above.
- Check: The reply names one move with its reason, or says that no move clears the bar.
- When to use it: Before you build from a plan or ship a doc, to make it better without making it worse.

Status: works today in Claude Code, installed as described in Needs. Not compared with plain AI yet: nothing here shows it finds more than simply asking an AI tool to improve your plan.

## Before and after

Input, a short plan pasted after `/catalyst`:

```text
Plan: add a settings page with 14 options so users can tune everything. Ship in one release.
```

Output, in the shape the agent follows (the wording here is illustrative):

```text
The ideal: a user changes the one thing they came for in under a minute.
The gap: "14 options" and "tune everything" put no option ahead of the others.
Verdict: framing. The substance is right, the scope is not.
The one move: ship the three options users ask for most, and drop the rest.
Case against + check: three may miss a need. Drop the move if support tickets name an option left out.
```

## How it works

The skill in `SKILL.md` finds the artifact and hands it, in full, to the agent in `agents/catalyst.md`. The method lives in the agent:

1. Backcast the ideal: describe what the artifact would be if it fully met its own goal.
2. Measure the gap between the artifact and that ideal.
3. Pick the single move that closes the most gap without making anything worse.
4. Commit to that move, or to honest silence when no move is worth making.

The skill then passes the agent's verdict back word for word.

## Files

- `SKILL.md`: the command that finds the artifact and dispatches the agent.
- `agents/catalyst.md`: the method.
- `docs/catalyst-vs-precedent.html`: a page that compares Catalyst with [precedent](../precedent/README.md).
- `design/`: the design history, from the first concept and research to the first version of the prompt. It is kept as a record, not as instructions.
