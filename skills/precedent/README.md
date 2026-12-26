# precedent

Kind: agent

Runs the Precedent method on a plan, idea or doc: it finds real, cited examples of the same problem solved well, and commits to the single best idea to pull in from them, or says plainly that there is none.

- Needs: Claude Code, and web search. Copy this folder to `.claude/skills/` and `agents/precedent.md` to `.claude/agents/`, so the agent is listed as `precedent`. It uses the Exa search tools when they are set up under the server name `exa` or `claude_ai_Exa`.
- Adds: No files beyond the two copies above.
- Heads up: Running it can send parts of your artifact to outside search and fetch services, so do not point it at anything you would not want leaving your machine.
- Check: The reply cites the prior art it found and names one move with its reason, or says that no move clears the bar.
- When to use it: Before you build something new, to avoid reinventing what already exists without copying it blindly.

Status: works today in Claude Code, installed as described in Needs. Nothing here shows it finds more than simply asking an AI tool to look at what others have done: we [tested it on 54 plans](../../evals/precedent/README.md) and saw no clear difference in finding flaws. On 19 plans that had held up, our main judges counted a needless change 10 times, against 3 for a plain question. Another company's judges counted 3 against 2.

## Before and after

Input, a short plan pasted after `/precedent`:

```text
Plan: write our own retry logic for the upload client, with a fixed 1 second wait.
```

Output, from one real run on 2026-12-24 with Claude Opus 5.6, the first and only try. It is shortened: `[...]` marks each cut, and heading, bold and link marks are left out. The full answer links each source it names. Its claims about them have not been checked.

```text
The discovered ideal
[...] the wait between attempts is the small part of retry. The hard part is deciding whether to
retry at all. [...]

The exemplars
Primary: Google Cloud Storage retry strategy. This is the closest match because it covers a
production storage service and its upload clients. [...]

The gap
[...] The ownership and repeat-safety gaps matter most. Changing the 1-second wait alone would
leave both open.

The one move
Replace "write our own" with "configure the retry policy already in our upload stack." [...]

Context-fit case against, and the check
[...] If this is one internal script uploading a few files, synchronized retries are not a real
risk, and a fixed 1-second wait with a small limit may be fine. [...]
Don't import this move if it has no configurable retry policy and adding one would require a new
dependency for a low-volume, single-client uploader. [...]
```

## How it works

The skill in `SKILL.md` finds the artifact and hands it, in full, to the agent in `agents/precedent.md`. The agent searches for real examples, reads them, and judges the artifact against the closest ones. It uses the Exa search tools when they are set up under one of those two names, and the built-in web tools otherwise; when Exa was missing or failed, its last line says so. The skill then passes the agent's verdict back word for word.

For how it differs from [catalyst](../catalyst/README.md), see `../catalyst/docs/catalyst-vs-precedent.html`.

## Files

- `SKILL.md`: the command that finds the artifact and dispatches the agent.
- `agents/precedent.md`: the method.
