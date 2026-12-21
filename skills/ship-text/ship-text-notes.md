<!-- backlog-format: 4 -->
# ship-text notes

What git can't show: facts, and dated decisions, that are not a how-to (those go in `AGENTS.md` or `CONTRIBUTING.md`). A design decision with long reasoning still gets its own decision record, and its line here links to it. Only the maintainer's backlog-sync PRs (titled `chore(backlog):`) edit this file.

- **ship-text's own files are not in this repo yet.** Its skill file, its round script and its lint styles move in with ST-1. Until then, its plan and its design brief are here, but its code is not.
- **ship-text's test set and playbook, as last recorded.** The old ship-text board of 2026-11-10 recorded 41 fix cases, 16 keep cases and 53 playbook rules; not re-counted, since those files are not in this repo. The test set stays out of this repo until each case is rewritten (v0.1 plan, step 7).
- **ship-text's review loop was finished before this repo.** The old board's Done list dated it 2026-11-09: each round runs a prose lint and then AI reviewers with fixed questions, stops after three rounds, and logs every decision.
- **This backlog started on 2026-11-28 with rows moved from the root backlog.** The old-to-new IDs are listed in the [root notes](../../skills-notes.md#ids-moved-on-2026-11-28).

## Decisions

- 2026-12-10. Decision: ST-3 and ST-4 move to Ready to build below ST-2. Data: their specs merged in #60 (`docs/designs/ship-text-skipped-reviewer.md` and `ship-text-always-public.md`); both change ship-text's own files, which ST-1 moves into this repo, so neither can start before ST-1. Cost accepted: they wait behind ST-2's comparison run although they do not depend on it. Revisit: when ST-1 merges.
- 2026-12-07. Decision: the long-doc method (ST-13) belongs in ship-text's backlog, as a Needs definition row that waits for a pilot, and no skill text is written yet. Data: ship-text is the repo's review loop for public text and already holds the proof-step and length rows (ST-5, ST-6, ST-8); readme-format fixes one README's section order and says nothing about rewriting a long page; the method's last technique cut a glossary in purnell-maneuver PRs #49 (+97/-142) and #118, both merged. Cost accepted: the row sits in Needs definition until the pilot reports, so no skill gets the method for now. Revisit: when the pilot's result (techniques that held, fact-list diff, word counts, cold-reader paraphrase, and how the page scored on flow, readability and less duplication) is in.
