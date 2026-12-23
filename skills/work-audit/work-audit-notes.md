<!-- backlog-format: 4 -->
# work-audit notes

What git can't show: facts, and dated decisions, that are not a how-to (those go in `AGENTS.md` or `CONTRIBUTING.md`). A design decision with long reasoning still gets its own decision record, and its line here links to it. Only the maintainer's backlog-sync PRs (titled `chore(backlog):`) edit this file.

## Decisions

- 2026-12-22. Decision: make effect a field and order findings by it. Data: GAO 8.116 and 8.127. That two audits order findings differently without it is reasoning, not measured. Cost accepted: one more clause in each finding. Revisit: the kit's next Precedent pass.

## Precedent passes

### Precedent pass 2026-12-22: work-audit

From [#116](https://github.com/kphutt/skills/pull/116).

What the kit does: a read-only way to audit work that already merged for what review missed, reported worst first.

Opened:
- GAO Government Auditing Standards 2024, the paragraphs on findings, read as an extract from a search service: https://www.gao.gov/assets/d24106786.pdf
- "Code Reviews Do Not Find Bugs" (Czerwonka and others): https://www.microsoft.com/en-us/research/wp-content/uploads/2015/05/PID3556473.pdf
- "Which bugs are missed in code reviews" (Khoshnoud and others), sections 1 to 7: https://arxiv.org/pdf/2205.09428
- "Expectations, outcomes, and challenges of modern code review" (Bacchelli and Bird), extracts only: https://cabird.com/pdfs/bacchelli2013eoc.pdf

Adopted:
- **Each finding states its effect.** GAO lists effect as one of four elements of a finding (8.116) and calls it "the outcome or consequence" (8.127).

Declined:
- **The cause of each finding** (GAO 8.126). GAO itself ties the elements to the audit's goal (8.128). This kit reports what is wrong, and causes would lengthen a report that aims to be short.
- **The rule broken, as its own field** (GAO 8.124). The kit already loads the repo's rules first and judges against them.
- **Rules on how much evidence is enough** (GAO). "Confirmed or plausible" and "Not checked" already do this.
- **A second code review or a build of the merged commit** (Khoshnoud). The kit audits claims and records, and limits what it reruns.

Left for a later pass:
- Whether a session should audit its own work. The kit says nothing on it, and the GAO chapter on independence was not read.
