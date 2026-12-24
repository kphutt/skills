# precedent

Kind: agent

Runs the Precedent method on a plan, idea or doc: it finds real, cited examples of the same problem solved well, and commits to the single best idea to pull in from them, or says plainly that there is none.

- Needs: Claude Code, and web search. Copy this folder to `.claude/skills/` and `agents/precedent.md` to `.claude/agents/`, so the agent is listed as `precedent`. It uses the Exa search tools when they are set up.
- Adds: No files beyond the two copies above.
- Heads up: Running it can send parts of your artifact to outside search and fetch services, so do not point it at anything you would not want leaving your machine.
- Check: The reply cites the prior art it found and names one move with its reason, or says that no move clears the bar.
- When to use it: Before you build something new, to avoid reinventing what already exists without copying it blindly.

Status: works today in Claude Code, installed as described in Needs. Not compared with plain AI yet: nothing here shows it finds more than simply asking an AI tool to look for earlier examples.

## Before and after

Input, a short plan pasted after `/precedent`:

```text
Plan: write our own retry logic for the upload client, with a fixed 1 second wait.
```

Output, in the shape the agent follows (the wording here is illustrative):

```text
Prior art: well-known HTTP clients retry with a growing wait and a random jitter (cited with links).
The one move: replace the fixed wait with exponential backoff plus jitter.
Case against + check: it adds a tuning knob. Drop it if the service never throttles.
```

## How it works

The skill in `SKILL.md` finds the artifact and hands it, in full, to the agent in `agents/precedent.md`. The agent searches for real examples, reads them, and judges the artifact against the closest ones. It uses the Exa search tools when they are set up and the built-in web tools otherwise; when Exa was missing or failed, its last line says so. The skill then passes the agent's verdict back word for word.

For how it differs from [catalyst](../catalyst/README.md), see `../catalyst/docs/catalyst-vs-precedent.html`.

## Files

- `SKILL.md`: the command that finds the artifact and dispatches the agent.
- `agents/precedent.md`: the method.
