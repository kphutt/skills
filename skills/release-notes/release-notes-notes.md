<!-- backlog-format: 4 -->
# release-notes notes

What git can't show: facts, and dated decisions, that are not a how-to (those go in `AGENTS.md` or `CONTRIBUTING.md`). A design decision with long reasoning still gets its own decision record, and its line here links to it. Only the maintainer's backlog-sync PRs (titled `chore(backlog):`) edit this file.

- **The release-notes plan and check scripts are not in this repo yet.** They live in the operator's private toolkit and move in with RN-1.

## Decisions

- 2026-12-22. Decision: widen the upgrade note. Data: the counts from Wu's study in the Precedent pass below. Cost accepted: an upgrade note in more releases. Revisit: the kit's next Precedent pass.
- 2026-12-08. Decision: upgrade the release-notes standard in this repo in five small PRs (move the checks here, optional feature key, three shape checks, a heading-drift check, an advisory for "unchanged" sentences). Data: one real draft release passed 12 of 13 checks with six shape problems uncaught; the operator asked for the fix to live in the public standard. Cost accepted: evidence is one release, so each check ships with a fixture from it and must pass the two prior releases. Revisit: after the next two releases of the adopting tool.

## Precedent passes

### Precedent pass 2026-12-22: release-notes

From [#115](https://github.com/kphutt/skills/pull/115).

What the kit does: writing and checking release notes and changelog entries, one line per change, for a maintainer shipping a tool.

Opened:
- Keep a Changelog 1.1.0: https://keepachangelog.com/en/1.1.0/
- Common Changelog, sections 1 to 4.1: https://common-changelog.org/
- "Demystifying Software Release Note Issues on GitHub" (Wu and others), sections 4.1 to 4.2.2: https://arxiv.org/abs/2203.15592
- GitHub Docs, autolinked references: https://docs.github.com/en/get-started/writing-on-github/working-with-advanced-formatting/autolinked-references-and-urls
- uv changelog, first 30 lines: https://github.com/astral-sh/uv/blob/main/CHANGELOG.md
- gdmutant changelog, its upgrade sections: https://github.com/kphutt/gdmutant/blob/main/CHANGELOG.md

Adopted:
- **An upgrade note covers a run that stops working, and says what the reader does.** In Wu's study, 31 issues were about breaking changes missing from release notes (12.35%), and 11 asked for migration or usage instructions. Two of gdmutant's upgrade sections already say what to do, such as "run it with `--jobs 1`".

Declined:
- **An Unreleased section** (Keep a Changelog). The kit records each change when it merges.
- **Imperative mood** (Common Changelog). The kit follows the format the repo already uses.
- **A bold Breaking prefix, listed first** (Common Changelog). The upgrade note already sits above the changes.

Left for a later pass:
- GitHub does not turn `(#379)` into a link inside a file. RN-3 is about to settle that format, so it is decided there.
