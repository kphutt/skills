# Reporting experiments

Rules for text that reports measured results, runs or experiments. Apply them to a doc, a PR body or a release note that states a measured number or an outcome of a run. Skip them for ordinary docs that report nothing measured.

1. **Write a result as N of M, with its setup.**
   - Name what was run: the model, the task and the condition, including where it ran. Add the commit, the date, and how a run was counted. Claim nothing wider than that setup.
   - Applies when: the text states a number, a rate or an outcome from a run.
   - Skip when: the text only says how to run something.
   - This matches the backlogs kit's [notes template](../../backlogs/assets/project-notes.md): a measured number is a dated past run.

2. **Every research or results doc has a "Not shown" paragraph.** It states the limits of what the doc shows.
   - Applies when: the doc is a research write-up or a results report.
   - Skip when: the doc is a how-to, a README or a reference with no results in it.

3. **Name any staged, scripted or artificial part of a setup up front.** Say so before a reader finds it.
   - Applies when: the setup used canned input, a scripted step, a stand-in or a seeded fixture.
   - Skip when: every part of the setup ran as it would for a real user.

4. **Count every run that started.** Keep negative results and dropped runs, each with its reason.
   - Applies when: the text reports more than one run.
   - Skip when: the text reports a single run and nothing was dropped.

5. **Write a decision as one line with five fields, the kind word after the date.** The line starts with the date and the kind word `Decision:`. The fields are the date, the decision, the data, the cost accepted, and when to revisit. The data is a source and what it showed. With no data to name, do not write a decision: record a dial (its kind, the current value, where it lives, the signal that moves it, who or what adjusts it, and for a calibrate-then-fix dial what ends the watching) or a deferred choice (what reopens it, and what data to collect until then).
   - Applies when: the text records a choice: a decision, a dial or a deferred choice.
   - Skip when: the text records no choice.
