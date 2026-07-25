---
name: precedent
description: Run the Precedent method on an artifact (a plan, idea, or doc) — discover the ideal from real exemplars, cite the closest prior art, commit to the single best move to pull in (or honest silence). Stop reinventing without cargo-culting.
origin: personal
user-invocable: true
allowed-tools: [Read, Glob, Grep, WebSearch, WebFetch, Agent]
argument-hint: "<a plan/idea, a file path, or 'this' for the current context>"
---

Run the **Precedent method** on the artifact the user names and return the one best exemplar/pattern to
pull in — or an honest silence. This is the easy trigger; the method is the source of truth in
`prompts/precedent/method.md`. Precedent is the external dual of Catalyst: Catalyst imagines the ideal
top-down and finds the gap; Precedent discovers it from real, cited prior art and finds the gap.

## Steps

1. **Resolve the artifact** from `$ARGUMENTS`:
   - a **file path** → read it;
   - **pasted/quoted text** → use it as-is;
   - **"this" / "the plan" / empty** → use the artifact currently in focus (the active plan, the doc
     under discussion, the subject of the session). If genuinely ambiguous, ask which artifact —
     otherwise proceed.
2. **Load the method:** read `prompts/precedent/method.md` from this toolkit (the portable, agent-agnostic
   method — model-neutral).
3. **Dispatch an Opus agent** (`Agent`, `model: opus`) with `WebSearch` and `WebFetch` granted, and a
   prompt containing: the full method **plus the fully embedded artifact** (the real text, not a
   reference). Instruct it to:
   - follow the method's **output shape** exactly;
   - **use WebSearch / WebFetch to ground every exemplar in a real, cited source** — reason from the
     retrieved source, not from memory; an uncited "the industry standard is X" is a hallucination
     (this live-retrieval step is what Precedent needs and Catalyst does not);
   - **verify against the real code/state** if the artifact concerns a system (don't assume);
   - treat **honest silence as a valid answer** — do not manufacture an exemplar.
4. **Return the verdict** in the method's shape: the discovered ideal, the cited exemplar(s), the
   element-by-element gap, the single move to pull in (or honest silence), and the context-fit
   case-against + falsifiable check.

## Notes
- Improve the method in `prompts/precedent/method.md`, not here — the skill is a thin wrapper (same
  method-vs-wrapper split as Catalyst and Litmus).
- Default model is **Opus**, per the Agent model routing rule in `files/global-conventions.md`: a
  Precedent pass is one artifact in, one verdict out — **bounded and gate-checkable**, which that rule
  puts squarely at Opus. Fable is reserved for long-horizon *autonomous* runs that can't be
  decomposed into gate-checkable units; a single-artifact judgment isn't one, and defaulting there
  pays ~2x for no gain. Escalate to Fable only for an artifact genuinely too large to hold in one
  pass. The method itself is model-neutral, so any agent with live retrieval can run
  `prompts/precedent/method.md` directly.
