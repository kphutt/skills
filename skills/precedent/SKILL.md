---
name: precedent
description: Run the Precedent method on an artifact (a plan, idea, or doc) — discover the ideal from real exemplars, cite the closest prior art, commit to the single best move to pull in (or honest silence). Stop reinventing without cargo-culting.
user-invocable: true
allowed-tools: [Read, Glob, Grep, Agent]
argument-hint: "<a plan/idea, a file path, or 'this' for the current context>"
license: MIT
metadata:
  version: "0.1.0"
---

Delegate to the precedent subagent and relay its verdict. This skill only resolves the artifact and
dispatches — the method itself lives inside `agents/precedent.md` and runs there.

## Steps

1. **Resolve the artifact** from `$ARGUMENTS`:
   - a **file path** → read it;
   - **pasted/quoted text** → use it as-is;
   - **"this" / "the plan" / empty** → use the artifact currently in focus (the active plan, the
     doc under discussion, the subject of the session). If genuinely ambiguous, ask which artifact
     — otherwise proceed.
2. **Dispatch**: `Agent(subagent_type="precedent", model: opus, prompt: <the
   resolved artifact, embedded in full>)`.
3. **Relay the returned verdict** to the user verbatim. Do not summarize or reformat it.

## Notes
- This is a thin dispatch wrapper; the agent does the work. Improve the method in
  `agents/precedent.md`, not here.
- **Install.** Copy this folder into `.claude/skills/` and copy `agents/precedent.md` into
  `.claude/agents/`, as the README says. Claude Code loads the agent from `.claude/agents/`, not
  from inside the skill folder, and lists it by its bare name `precedent`.
- **`subagent_type` is the bare name (`precedent`).** The namespaced form `kphutt:precedent` only
  exists when the kit comes from a plugin; installed from this repo it fails with "Agent type not
  found". A different `precedent` agent installed elsewhere on the same machine could answer to the
  same name, so keep one copy.
- **Model: Opus is stated both here and in `agents/precedent.md`'s frontmatter, deliberately.**
  Resolution order for a dispatched subagent is: per-invocation `model` param (this dispatch) →
  agent frontmatter → main conversation's model. The per-invocation param outranks the frontmatter,
  so stating it here isn't redundant — it's belt-and-suspenders so an edit to only one side can't
  silently reintroduce model inheritance.
- **Why Opus:** a Precedent pass does live external research and then makes one bounded, cited
  judgment call — not mechanical search or transcript parsing. That's worth the capable tier; it
  isn't worth escalating further to a top-tier model, which is reserved for long-horizon autonomous
  runs that can't be decomposed into a single bounded judgment call like this one.
