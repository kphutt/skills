<!-- backlog-format: 4 -->
# release-notes notes

What git can't show: facts, and dated decisions, that are not a how-to (those go in `AGENTS.md` or `CONTRIBUTING.md`). A design decision with long reasoning still gets its own decision record, and its line here links to it. Only the maintainer's backlog-sync PRs (titled `chore(backlog):`) edit this file.

- **The release-notes plan and check scripts are not in this repo yet.** They live in the operator's private toolkit and move in with RN-1.

## Decisions

- 2026-12-08. Decision: upgrade the release-notes standard in this repo in five small PRs (move the checks here, optional feature key, three shape checks, a heading-drift check, an advisory for "unchanged" sentences). Data: one real draft release passed 12 of 13 checks with six shape problems uncaught; the operator asked for the fix to live in the public standard. Cost accepted: evidence is one release, so each check ships with a fixture from it and must pass the two prior releases. Revisit: after the next two releases of the adopting tool.
