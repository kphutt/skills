<!-- backlog-format: 4 -->
# comments notes

What git can't show: facts, and dated decisions, that are not a how-to (those go in `AGENTS.md` or `CONTRIBUTING.md`). A design decision with long reasoning still gets its own decision record, and its line here links to it. Only the maintainer's backlog-sync PRs (titled `chore(backlog):`) edit this file.

## Decisions

- 2026-12-22. Decision: let required blocks follow the technical line. Data: `skills/release-notes/README.md` and `.github/pull_request_template.md`, which both ask for such a block. Cost accepted: a PR body can be longer than two lines. Revisit: the kit's next Precedent pass.

## Precedent passes

### Precedent pass 2026-12-22: comments

From [#114](https://github.com/kphutt/skills/pull/114).

What the kit does: rules and a template for review comments, issue replies and PR descriptions, for a maintainer or their agent.

Opened:
- Google, how to write code review comments: https://google.github.io/eng-practices/review/reviewer/comments.html
- Google, the standard of code review: https://google.github.io/eng-practices/review/reviewer/standard.html
- Google, writing good CL descriptions, up to its examples: https://google.github.io/eng-practices/review/developer/cl-descriptions.html
- Conventional Comments: https://conventionalcomments.org/
- "Characteristics of useful code reviews" (Bosu and others), the interviews: https://www.microsoft.com/en-us/research/wp-content/uploads/2016/02/bosu2015useful.pdf
- CHAOSS, time to first response: https://chaoss.community/kb/metric-time-to-first-response/

Adopted:
- **Blocks the repository's rules ask for in a PR do not count toward the technical line, and come after it unless the rule places them elsewhere.** This came from comparing the kit with this repo's own rules. Google's guide also puts background such as "bug numbers, benchmark results, and links to design documents" in the description.

Declined:
- **Severity labels** (Google, Conventional Comments). They tell an author which comments are optional. In this kit every ask blocks and the rest is dropped.
- **A `question:` label** (Conventional Comments). The kit's open question already names the test that settles it.
- **More praise.** The kit's opener already says something true about the change.
- **A longer description body** (Google). The kit keeps it short on purpose.

Left for a later pass:
- What to do when a contributor disagrees with an ask.
