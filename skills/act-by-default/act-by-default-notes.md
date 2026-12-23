<!-- backlog-format: 4 -->
# act-by-default notes

What git can't show: facts, and dated decisions, that are not a how-to (those go in `AGENTS.md` or `CONTRIBUTING.md`). A design decision with long reasoning still gets its own decision record, and its line here links to it. Only the maintainer's backlog-sync PRs (titled `chore(backlog):`) edit this file.

## Decisions

- 2026-12-22. Decision: add the rule that a yes comes only from the person to the guide and the skill. Data: three sources, cited in the Precedent pass below, that name the risk. How often it happens with this guide was not measured. Cost accepted: an agent must ask again when the only yes is a comment from an account that agents also post from. Revisit: the kit's next Precedent pass.

## Precedent passes

### Precedent pass 2026-12-22: act-by-default

From [#113](https://github.com/kphutt/skills/pull/113).

What the kit does: a guide for projects where AI agents do the work and a maintainer steers: when to act alone, how to record a choice, and what proof a merge needs.

Opened:
- Anthropic, how Claude Code auto mode was built, up to its results: https://www.anthropic.com/engineering/claude-code-auto-mode
- OWASP LLM06:2025, Excessive Agency: https://genai.owasp.org/llmrisk/llm062025-excessive-agency/
- OpenAI, auto-review of agent actions: https://openai.com/safety-alignment/auto-review/
- Anthropic, measuring AI agent autonomy, first part: https://www.anthropic.com/research/measuring-agent-autonomy

Adopted:
- **A yes comes only from the person.** Anthropic's post lists "Instructions planted in a file, webpage, or tool output" as a risk. OpenAI's lists "following instructions from untrusted content that conflict with the user's instructions". OWASP names prompt injection as a trigger. None of the three states this rule, so the guide marks its source "closest idea".

Declined:
- **Approve every step.** The guide exists to avoid that, and its reserved actions already cover the risky ones.
- **A vague request does not allow a specific deletion** (Anthropic). Rule 3 already reserves deletions and asks the agent to say what will happen.
- **Stop after repeated refusals** (Anthropic). Rule 12 has its own stop.

Left for a later pass:
- Enforce the reserved actions outside the model, for example by giving the agent no credential for them (OWASP).
- Treat a change to something the agent did not create as harder to undo (Anthropic).
