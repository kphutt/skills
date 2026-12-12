<!-- backlog-format: 4 -->
# <project> notes

What git can't show: facts, and dated decisions, that are not a how-to (those go in `AGENTS.md` or `CONTRIBUTING.md`). A design decision with long reasoning still gets its own decision record, and its line here links to it. Only the maintainer's backlog-sync PRs (titled `chore(backlog):`) edit this file.

- **One bold fact.** Then the reason, in one or two sentences.
- **A measured number is a dated past run.** Write "took 58 to 71 ms in those runs", with the version, the machine and the run count, never a fixed property of the code.

## Decisions

Optional: keep this section when a project decision is worth a dated line, and delete it otherwise. One line per choice, newest first. Every line starts with the date and its kind, and each kind has its own fields. A **decision** is settled by named evidence: the decision in one sentence, the data (a source and what it showed), the cost accepted, and when to revisit. A **dial** is a value expected to move: its kind (calibrate then fix, adaptive or scoped), the current value, where it lives (a config key or a line in a file), the signal that should move it, who or what adjusts it, and, for a calibrate-then-fix dial, what ends the watching (`Fixes when`). A **deferred** choice is not made yet: what reopens it (a trigger or a date) and what data to collect until then, written `<date>. Deferred: <what>. Reopens: <trigger or date>. Collect: <data>.`, the shape the check script reads when an On hold row names it. A choice with no evidence is a dial or a deferred choice, never a guess. The wording is [rule 5 of the reporting rules](https://github.com/kphutt/skills/blob/main/skills/ship-text/references/reporting-experiments.md). The data always names a source: a backlog never writes "judgment call" there.
