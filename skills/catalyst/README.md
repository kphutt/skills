# catalyst

Kind: agent

Runs the Catalyst method on a plan, idea or doc: it pictures the ideal version, measures the gap to it, and commits to the single best move, or says plainly that there is none.

- Needs: Claude Code, with the `catalyst` agent installed beside the skill.
- Adds: No files.
- Check: The reply names one move with its reason, or says that no move clears the bar.
- When to use it: Before you build from a plan or ship a doc, to make it better without making it worse.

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
