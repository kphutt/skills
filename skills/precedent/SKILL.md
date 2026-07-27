---
name: precedent
description: Run the Precedent method on an artifact (a plan, idea, or doc) — discover the ideal from real exemplars, cite the closest prior art, commit to the single best move to pull in (or honest silence). Stop reinventing without cargo-culting.
origin: personal
user-invocable: true
allowed-tools: [Read, Glob, Grep, WebSearch, WebFetch, Agent]
argument-hint: "<a plan/idea, a file path, or 'this' for the current context>"
---

Delegate to the precedent subagent and relay its verdict. The method itself lives in
`prompts/precedent/method.md` and runs inside the agent — this skill only resolves the artifact and
dispatches. Precedent is the external dual of Catalyst: Catalyst imagines the ideal top-down;
Precedent discovers it from real, cited prior art.

## Steps

1. **Resolve the artifact** from `$ARGUMENTS`:
   - a **file path** → read it;
   - **pasted/quoted text** → use it as-is;
   - **"this" / "the plan" / empty** → use the artifact currently in focus (the active plan, the doc
     under discussion, the subject of the session). If genuinely ambiguous, ask which artifact —
     otherwise proceed.
2. **Dispatch**: `Agent(subagent_type="precedent", model: opus, prompt: <the resolved artifact,
   embedded in full>)`.
3. **Relay the returned verdict** to the user verbatim. Do not summarize or reformat it.

## Notes
- The method lives in `prompts/precedent/method.md`, not here — improve it there. This skill is a
  thin dispatch wrapper; the agent does the work (same method-vs-wrapper split as Catalyst and
  Litmus).
- **Model: Opus is stated both here and in `agents/precedent.md`'s frontmatter, deliberately.**
  Resolution order for a dispatched subagent is: `CLAUDE_CODE_SUBAGENT_MODEL` env var →
  per-invocation `model` param (this dispatch) → agent frontmatter → main conversation's model. The
  per-invocation param outranks the frontmatter, so stating it here isn't redundant — it's
  belt-and-suspenders so an edit to only one side can't silently reintroduce model inheritance.
- **Why Opus**: a Precedent pass is one artifact in, one verdict out — bounded and gate-checkable,
  which the Agent model routing rule in `files/global-conventions.md` puts squarely at Opus. Fable
  is reserved for long-horizon autonomous runs that can't be decomposed into gate-checkable units; a
  single-artifact judgment isn't one, and defaulting there pays ~2x for no gain.
