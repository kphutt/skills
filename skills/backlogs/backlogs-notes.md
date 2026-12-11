<!-- backlog-format: 4 -->
# backlogs notes

What git can't show: facts, and dated decisions, that are not a how-to (those go in `AGENTS.md` or `CONTRIBUTING.md`). A design decision with long reasoning still gets its own decision record, and its line here links to it. Only the maintainer's backlog-sync PRs (titled `chore(backlog):`) edit this file.

- **This backlog started on 2026-11-28 with rows moved from the root backlog.** The old-to-new IDs are listed in the [root notes](../../skills-notes.md#ids-moved-on-2026-11-28).

## Decisions

- 2026-12-10. Decision: BL-15 and BL-16 go at the top of Ready to build, and BL-17 to BL-26 go below BL-14 in this order: BL-20, BL-17, BL-18, BL-21, BL-22, BL-23, BL-25, BL-26, BL-19, BL-24. Data: resume tests on 2026-12-10 of two moved repos and of this repo failed on the gaps BL-15 names, though the check script passed both moved backlogs; BL-16's gap let SK-5 close with part of its description unchecked. In the second move's friction triage, BL-20's sample Done when cannot pass in a copied backlog, BL-17 and BL-18 left the mover to invent a rule, and the rest are wording fixes; BL-19 and BL-24 go last because each rests on merge behaviour no one has tested, so each starts with a probe. Cost accepted: BL-1 to BL-14 each wait two rows longer, and BL-9 and BL-10, from the first move's resume test, stay below newer rows. Revisit: when BL-15 merges, or at the next move of a repo onto the standard.
- 2026-12-10. Decision: BL-9 to BL-14 go below BL-8 in this order: BL-9 and BL-10 first, then BL-11, BL-12, BL-13 and BL-14. Data: a cold-read check of explorables' move onto the standard (2026-12-10). Its resume test failed on two gaps, a row for work in another repo and a Ready order with no reason, which BL-9 and BL-10 answer. Its friction log confirmed four more gaps against `main`: no first-sync anchor (BL-11) leaves the backlog step with nothing to start from; the others slow a move but do not stop it. Cost accepted: BL-1 to BL-8 keep their places, though none came from a real move. Revisit: at the next move of a repo onto the standard.
