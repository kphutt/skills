---
name: catalyst
description: Run the Catalyst method on an artifact (a plan, idea, or doc) — backcast the ideal, measure the gap, commit to the single best move (or honest silence). Better without worse.
origin: personal
user-invocable: true
allowed-tools: [Read, Glob, Grep, Agent]
argument-hint: "<a plan/idea, a file path, or 'this' for the current context>"
---

Run the **Catalyst method** on the artifact the user names and return the one best move to improve it —
or an honest silence. This is the easy trigger; the method is the source of truth in
`prompts/catalyst/method.md`.

## Steps

1. **Resolve the artifact** from `$ARGUMENTS`:
   - a **file path** → read it;
   - **pasted/quoted text** → use it as-is;
   - **"this" / "the plan" / empty** → use the artifact currently in focus (the active plan, the doc
     under discussion, the subject of the session). If genuinely ambiguous, ask which artifact —
     otherwise proceed.
2. **Load the method:** read `prompts/catalyst/method.md` from this toolkit (the portable, agent-agnostic
   method — model-neutral).
3. **Dispatch an Opus agent** (`Agent`, `model: opus`)
   with a prompt containing: the full method **plus the fully embedded artifact** (the real text, not a
   reference). Instruct it to:
   - follow the method's **output shape** exactly;
   - **verify against the real code/state** if the artifact concerns a system (don't assume);
   - treat **honest silence as a valid answer** — do not manufacture a move.
4. **Return the verdict** in the method's shape: the ideal, the grounded gap, structural-vs-framing, the
   single move (or honest silence), and the case-against + falsifiable check.

## Notes
- Improve the method in `prompts/catalyst/method.md`, not here — the skill is a thin wrapper (same
  method-vs-wrapper split as Litmus).
- Default model is **Opus**, per the Agent model routing rule in `files/global-conventions.md`: a
  Catalyst pass is one artifact in, one verdict out — **bounded and gate-checkable**, which that rule
  puts squarely at Opus. Fable is reserved for long-horizon *autonomous* runs that can't be
  decomposed into gate-checkable units; a single-artifact judgment isn't one, and defaulting there
  paid ~2x for no gain. Escalate to Fable only for an artifact genuinely too large to hold in one
  pass. The method itself is model-neutral, so any agent can run `prompts/catalyst/method.md`
  directly.
