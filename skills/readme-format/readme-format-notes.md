<!-- backlog-format: 4 -->
# readme-format notes

What git can't show: facts, and dated decisions, that are not a how-to (those go in `AGENTS.md` or `CONTRIBUTING.md`). A design decision with long reasoning still gets its own decision record, and its line here links to it. Only the maintainer's backlog-sync PRs (titled `chore(backlog):`) edit this file.

## Decisions

- 2026-12-22. Decision: adopt "every link works" as the pass's one change. Data: the Standard Readme spec, line 13, "Must not contain broken links."; the kit had no rule on it. Cost accepted: an author opens each outside link before shipping. Revisit: the kit's next Precedent pass.

## Precedent passes

### Precedent pass 2026-12-22: readme-format

From [#107](https://github.com/kphutt/skills/pull/107).

What the kit does: it sets the order and rules of a project README, for a newcomer who needs to know what the project is, whether it is for them, and how to try it.

Opened:
- Standard Readme specification: https://github.com/RichardLitt/standard-readme/blob/main/spec.md
- Google style guide, READMEs: https://github.com/google/styleguide/blob/gh-pages/docguide/READMEs.md
- Art of README, first 14,000 characters, as archived on 2025-01-26 because the original repository no longer opens: https://web.archive.org/web/20250126104322/https://github.com/hackergrrl/art-of-readme
- "Categorizing the Content of GitHub README Files" (2018, 393 repositories), abstract and introduction: https://arxiv.org/abs/1802.06997
- The ripgrep README, first part: https://github.com/BurntSushi/ripgrep/blob/master/README.md

Adopted:
- **Every link works.** Standard Readme says a README "Must not contain broken links." The kit already asks for each command to be run, and said nothing about links.

Declined:
- **Separate Install, Usage, API and Maintainers sections** (Standard Readme). Quick start covers install and use, many projects have no API, and a Maintainers list puts personal names in public text.
- **License near the top when it is not permissive** (Art of README). Kept last, as Standard Readme has it. This is a judgment, not a measurement.
- **More on purpose and status.** The 2018 study found many READMEs lack both. The kit already asks for a purpose, and for status while a project is pre-1.0 or not yet usable.
- **A "why not to use it" section** (ripgrep). The kit's "Is this for you?" already says who it is not for.
- **Benchmark tables against other tools** (ripgrep). The kit rules out comparisons, a maintainer decision recorded in its Sources.
- **Linking to docs** (Google). The Documentation section already does it.

Left for a later pass: a brevity rule (Art of README). This repo's eight READMEs run from 48 to 316 lines, and nothing yet shows what length costs a reader.
