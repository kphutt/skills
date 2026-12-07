<!-- backlog-format: 4 -->
# <project> notes

What git can't show: facts, and dated decisions, that are not a how-to (those go in `AGENTS.md` or `CONTRIBUTING.md`). A design decision with long reasoning still gets its own decision record, and its line here links to it. Only the maintainer's backlog-sync PRs (titled `chore(backlog):`) edit this file.

- **One bold fact.** Then the reason, in one or two sentences.
- **A measured number is a dated past run.** Write "took 58 to 71 ms in those runs", with the version, the machine and the run count, never a fixed property of the code.

## Decisions

Optional: keep this section when a project decision is worth a dated line, and delete it otherwise. One line per decision, newest first, with five fields: the date, the decision in one sentence, the data (a source and what it showed), the cost accepted, and when to revisit. The wording follows [rule 5 of the reporting rules](https://github.com/kphutt/skills/blob/main/skills/ship-text/references/reporting-experiments.md), except that the data always names a source: a backlog never writes "judgment call" there. A choice no data ranks yet goes here as a Dial line, `<date>. Dial: <what> = <value>. Moves on: <signal>.`, or a Deferred line, `<date>. Deferred: <what>. Reopens: <trigger or date>.`, never as a decision line.
