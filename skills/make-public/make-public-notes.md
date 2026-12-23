<!-- backlog-format: 4 -->
# make-public notes

What git can't show: facts, and dated decisions, that are not a how-to (those go in `AGENTS.md` or `CONTRIBUTING.md`). A design decision with long reasoning still gets its own decision record, and its line here links to it. Only the maintainer's backlog-sync PRs (titled `chore(backlog):`) edit this file.

- **This backlog started on 2026-11-28 with rows moved from the root backlog.** The old-to-new IDs are listed in the [root notes](../../skills-notes.md#ids-moved-on-2026-11-28).

## Decisions

- 2026-12-23. Decision: stop at three PRs for the pull request scan text, and fix the script first (MP-8, then MP-9). Data: [#112](https://github.com/kphutt/skills/pull/112), [#119](https://github.com/kphutt/skills/pull/119) and [#122](https://github.com/kphutt/skills/pull/122) each used all three review rounds, and the last one still found places the scans miss. Cost accepted: until MP-9 merges, the kit does not tell a reader to fetch pull request commits or read run logs. Revisit: when MP-8 merges.
- 2026-12-22. Decision: MP-4 goes at the top of Ready to build, above MP-3. Data: a readiness run on 2026-12-21 echoed a private term into an agent's tool output, and `report` in `public_readiness.py` prints both the matched text and the line snippet; until MP-4 lands, every run must be wrapped to print counts only. Cost accepted: MP-3, MP-1 and MP-2 each wait one row longer. Revisit: when MP-4 merges.
