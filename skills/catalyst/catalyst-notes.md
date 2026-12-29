<!-- backlog-format: 4 -->
# catalyst notes

What git can't show: facts, and dated decisions, that are not a how-to (those go in `AGENTS.md` or `CONTRIBUTING.md`). A design decision with long reasoning still gets its own decision record, and its line here links to it. Only the maintainer's backlog-sync PRs (titled `chore(backlog):`) edit this file.

## Decisions

- 2026-12-27. Decision: Catalyst gets no script that checks its answers (CAT-1). The rule, set before the count: keep the script only if at least 3 answers had a mistake that could mislead the plan's author, and at least half of its flags were real mistakes. Data: it looked in the 60 Catalyst answers of the [first test](../../evals/catalyst/README.md) for files, line numbers and quotes that aren't in the plan or its project. It checked 306 file mentions, 79 line numbers and 226 quotes of five or more words, and raised 13 flags in 10 answers. Opus 5.6 read each flag, and no person did. None was a mistake that could mislead the author: 12 were false alarms, and one quote had a wrong word that didn't change its point. Held against the wrong project, ten of the answers raised 58 flags, so the script does raise flags when names and quotes don't match. What this doesn't show: whether the advice is good, whether a claim about the code is true, or whether a line number points to the right line. Quotes in the part that proposes the change were not checked, because new words belong there. The script isn't in this repo and the published answers have passages cut out, so nobody else can redo the count from here. Cost accepted: a wrong claim about the code still gets through. Revisit: when someone reports an answer that names a file or quotes words that don't exist.
- 2026-12-27. Decision: CAT-2 waits, and CAT-1 is no longer measured by our judges' votes. Data: in the first test the two sets of AI judges disagreed on 8 of 35 answers, over the limit of 7 set before the test. Cost accepted: we can't say yet whether showing the passed-over flaws helps. Revisit: when a person has scored enough answers to check an AI judge against.
- 2026-12-26. Decision: how CAT-2 is tested, set before any run. Plans: about 30 that their own project later reversed, with the reason written down, each flaw put in one sentence first, and no web access. Judge: a model from another company, yes or no for each line. Drop the idea if the passed-over lines find the flaw on fewer than 4 of 30 plans where the first pick missed it, or if the same lines match a different plan's flaw more than 1 time in 30. If it gets past that, run the current version on the same 30, and both on 10 plans that held up. Drop it if the first pick then finds the flaw on 3 or more fewer plans, or if more than half of the extra lines on good plans are wrong or not worth knowing. Data: the pass record below. The bars are our own starting points. Cost accepted: 30 plans can show only a big difference. Revisit: when the test has run.
- 2026-12-26. Decision: drop two of the three checks that CAT-1 listed, a second critic from another company's model and a panel of viewpoints. Data: the pass record below. A council of AI reviewers did no better than one in a study of grant proposals, and in a study of code review agents agreed with each other but not with maintainers. Cost accepted: neither study used software plans. Revisit: if a study of plans finds a gain.
- 2026-12-26. Decision: in [#212](https://github.com/kphutt/skills/pull/212), put the whole method in `SKILL.md`, not in a second file beside it. Data: pasting one file worked with Opus 5.6, GPT-6.3 Astra and Gemini 4 Neon, one try each, and the [Agent Skills format](https://agentskills.io/specification) has no rule for helper agents. Cost accepted: an AI that starts a helper loads the method twice. Revisit: if an AI is seen to skip part of the method.
- 2026-12-26. Decision: in [#212](https://github.com/kphutt/skills/pull/212), drop the setting that always picked one model. Data: the format has no field for a model, so only one tool read it. Cost accepted: on a small model the skill runs on that small model. Revisit: when a test compares models.
- 2026-12-26. Decision: in [#212](https://github.com/kphutt/skills/pull/212), "only read" is a sentence in the skill, where it was a limit set by the tool. Data: `allowed-tools` is marked experimental in the format, and its values were one tool's names. Cost accepted: an AI could ignore the sentence. In the three tries above, the plan was unchanged. Revisit: if an AI changes a file.

## Precedent passes

### Precedent pass 2026-12-26: catalyst

What the skill does: one agent reads a plan and commits to the single best change to it, or says that none is worth making.

Opened by the agent that ran the pass. The quotes and numbers below were checked again on the pages:
- FLAWS, planted errors in research papers (2025): https://arxiv.org/html/2511.21843v1
- A benchmark of tampered machine learning proposals (2026): https://arxiv.org/abs/2610.32114v1
- PROBE, bugs that maintainers later fixed (2026): https://arxiv.org/html/2610.35987v1
- AI reviews of grant proposals (2026): https://arxiv.org/html/2603.08281v2
- SoundnessBench, AI judges of research proposals (2026): https://arxiv.org/html/2605.30329v1
- SWR-Bench, AI code review (2025): https://arxiv.org/html/2509.01494v1
- CriticGPT, AI critique of code (2024): https://arxiv.org/html/2407.00215v1
- An evidence review of the premortem: https://corporate.jcx.au/premortem
- University of Maryland, how reviewers read requirements: https://www.cs.umd.edu/projects/SoftEng/ESEG/topics/rtfault2.html

Adopted: nothing yet. One idea is worth a test first.

To test:
- **Write down three candidate flaws, rank them, and show the two that lost.** Catalyst picks its one change out of sight, so a wrong pick is silent. In FLAWS, five models listed errors "ranked in order of significance". The planted error was their first pick on 5.2% to 9.0% of 713 papers, and among their first three on 12.6% to 19.2%. The tampered-proposals paper says that models "fail to assign decisive issues sufficient weight". Neither study used software plans, and three guesses always hit more often than one. So the test asks if the two extra lines name the flaw that the project later fixed, and if they add noise to good plans.

Declined:
- **A panel of viewpoints** (CAT-1). In the grant study, a council of AI reviewers performed "no better than baseline" (p = 0.83). That was one study of six proposals.
- **A second company's model as the critic** (CAT-1). PROBE found that agents "agree with each other but not with maintainers". This says nothing against using another company's model as a judge.
- **Tell it to be harsher.** In SoundnessBench, that cut weak proposals passed as sound from 74.0% to 19.9%. It also cut sound ones recognized from 91.8% to 36.1%.
- **Run it many times and merge the answers.** In SWR-Bench, ten runs found more than twice as many defects as one. It costs ten runs, and one answer must still be chosen.
- **A premortem** ("imagine that it failed"). The review calls the academic literature on it "thin".
- **A checklist.** In the Maryland study, it was "no more effective than ad hoc reading".

Left for a later pass: whether a script can check the advice, on which the pass found no evidence (CAT-1 has since tried it, and its 2026-12-27 Decision line is above), and whether asking for what a plan leaves out finds more flaws.
