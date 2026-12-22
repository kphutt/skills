---
# Copyright (c) 2026 Karsten Huttelmaier. See this repository's LICENSE.md for terms.
# SPDX-License-Identifier: LicenseRef-PolyForm-Internal-Use-1.0.0
name: precedent
content-id: dfcbf37c-09f4-4292-987b-df6198f56599
description: Run the Precedent method on an artifact (a plan, idea, or doc) — discover the ideal from real exemplars, cite the closest prior art, commit to the single best move to pull in (or honest silence). Stop reinventing without cargo-culting.
user-invocable: true
allowed-tools: [Read, Glob, Grep, Agent]
argument-hint: "<a plan/idea, a file path, or 'this' for the current context>"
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
2. **Dispatch**: `Agent(subagent_type="kphutt:precedent", model: opus, prompt: <the
   resolved artifact, embedded in full>)`. The plugin-qualified `subagent_type` is deliberate — see
   Notes.
3. **Relay the returned verdict** to the user verbatim. Do not summarize or reformat it.

## Notes
- This is a thin dispatch wrapper; the agent does the work. Improve the method in
  `agents/precedent.md`, not here.
- **This skill's own invocation name is `precedent` (this frontmatter's `name:` field), and Claude
  Code namespaces a plugin's skills by the plugin they ship in.** This skill ships in the `kphutt`
  plugin, so it resolves as `/kphutt:precedent`: the author's name up front, then the tool.
- **`subagent_type` is plugin-qualified (`kphutt:precedent`), not bare (`precedent`).** Agents are
  namespaced by the plugin they ship in the same way skills are. Using the bare name risks
  resolving to a different `precedent` agent installed from somewhere else on the same machine.
- **Model: Opus is stated both here and in `agents/precedent.md`'s frontmatter, deliberately.**
  Resolution order for a dispatched subagent is: per-invocation `model` param (this dispatch) →
  agent frontmatter → main conversation's model. The per-invocation param outranks the frontmatter,
  so stating it here isn't redundant — it's belt-and-suspenders so an edit to only one side can't
  silently reintroduce model inheritance.
- **Why Opus:** a Precedent pass does live external research and then makes one bounded, cited
  judgment call — not mechanical search or transcript parsing. That's worth the capable tier; it
  isn't worth escalating further to a top-tier model, which is reserved for long-horizon autonomous
  runs that can't be decomposed into a single bounded judgment call like this one.
