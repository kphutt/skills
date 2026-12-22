# precedent

Kind: agent

Runs the Precedent method on a plan, idea or doc: it finds real, cited examples of the same problem solved well, and commits to the single best idea to pull in from them, or says plainly that there is none.

- Needs: Claude Code, with the `precedent` agent installed beside the skill, and web search. It uses the Exa search tools when they are set up.
- Adds: No files.
- Check: The reply cites the prior art it found and names one move with its reason, or says that no move clears the bar.
- When to use it: Before you build something new, to avoid reinventing what already exists without copying it blindly.

## How it works

The skill in `SKILL.md` finds the artifact and hands it, in full, to the agent in `agents/precedent.md`. The agent searches for real examples, reads them, and judges the artifact against the closest ones. It uses the Exa search tools when they are set up and the built-in web tools otherwise; when Exa was missing or failed, its last line says so. The skill then passes the agent's verdict back word for word.

For how it differs from [catalyst](../catalyst/README.md), see `../catalyst/docs/catalyst-vs-precedent.html`.

## Files

- `SKILL.md`: the command that finds the artifact and dispatches the agent.
- `agents/precedent.md`: the method.
