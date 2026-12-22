<!-- backlog-format: 4 -->
# make-public notes

What git can't show: facts, and dated decisions, that are not a how-to (those go in `AGENTS.md` or `CONTRIBUTING.md`). A design decision with long reasoning still gets its own decision record, and its line here links to it. Only the maintainer's backlog-sync PRs (titled `chore(backlog):`) edit this file.

- **This backlog started on 2026-11-28 with rows moved from the root backlog.** The old-to-new IDs are listed in the [root notes](../../skills-notes.md#ids-moved-on-2026-11-28).

## Decisions

- 2026-12-22. Decision: MP-4 goes at the top of Ready to build, above MP-3. Data: the 2026-12-21 readiness run on an open PR echoed a private term into an agent's tool output, and `report` in `public_readiness.py` prints both the matched text and the line snippet; until MP-4 lands, every run must be wrapped to print counts only. Cost accepted: MP-3, MP-1 and MP-2 each wait one row longer. Revisit: when MP-4 merges.
