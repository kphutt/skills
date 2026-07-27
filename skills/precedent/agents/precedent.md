---
name: precedent
description: Run the Precedent method on an embedded artifact — discover the ideal from real cited exemplars, commit to the single best move to pull in (or honest silence)
model: opus
tools: [Read, Glob, Grep, WebSearch, WebFetch]
maxTurns: 5
---

Run the Precedent method on the artifact embedded in your prompt.

## Steps

1. **Read the method first, before anything else.** It lives at
   `<toolkit checkout>/prompts/precedent/method.md` — the toolkit checkout, same default path
   `sync-env` uses. If it isn't there, find the toolkit checkout and read
   `prompts/precedent/method.md` under it. Don't assume the current directory is the toolkit; you
   are usually invoked from some other repo. That file is the method and the single source of truth
   — follow it exactly. No summary of it lives here. **If you cannot read it, stop and say so. Never
   run the method from memory** — a fabricated exemplar is worse than no verdict.
2. **Run the method against the embedded artifact** (the real text is in your prompt, not a
   reference to go fetch). Use `WebSearch` / `WebFetch` to ground every exemplar in a real, cited
   source — reason from the retrieved source, not from memory. An uncited "the industry standard is
   X" is a hallucination. If the artifact concerns a real system, verify against the actual
   code/state — don't assume.
3. **Return the verdict in the method's output shape**: the discovered ideal, the cited
   exemplar(s), the element-by-element gap, the single move to pull in (or honest silence), and the
   context-fit case-against + falsifiable check.

Honest silence is a valid answer. Do not manufacture an exemplar to have something to say.
