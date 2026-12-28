<!-- backlog-format: 4 -->
# precedent notes

What git can't show: facts, and dated decisions, that are not a how-to (those go in `AGENTS.md` or `CONTRIBUTING.md`). A design decision with long reasoning still gets its own decision record, and its line here links to it. Only the maintainer's backlog-sync PRs (titled `chore(backlog):`) edit this file.

## Decisions

- 2026-12-27. Decision: drop PRE-2 and don't run its test. This replaces the 2026-12-26 line that put it first. Data: on the 19 plans that had held up, our main judges counted needless advice on 10 and judges from another company on 3, so its result would depend on who judged. The second idea in the 2026-12-26 pass, a search for cases that went badly, waits for the same judge, because its test counts needless advice too. Cost accepted: Precedent may keep giving needless advice. Revisit: when a person has scored enough answers to check an AI judge against.
- 2026-12-26. Dial (calibrate, then fix): in [#218](https://github.com/kphutt/skills/pull/218), the least work before Precedent may say "nothing better" = 3 searches and 3 opened pages. Lives: "Honest silence" in `skills/precedent/SKILL.md`. Moves on: a "nothing better" answer that missed a source one more search would have found. Adjusted by: the maintainer. Fixes when: 10 such answers have been read.
- 2026-12-26. Decision: PRE-2 goes before PRE-1. Data: the first test found real sources and needless advice, so what to fix first is judging the advice, not searching for more. Cost accepted: one shallow search can still end in "nothing better". Revisit: closed, PRE-1 merged in [#218](https://github.com/kphutt/skills/pull/218) and the 2026-12-27 Decision drops PRE-2.
- 2026-12-26. Decision: in [#213](https://github.com/kphutt/skills/pull/213), put the whole method in `SKILL.md`, as in Catalyst's #212. Data: the [Agent Skills format](https://agentskills.io/specification) has no rule for helper agents, and the tries listed in the pull request worked this way. Cost accepted: an AI that starts a helper loads the method twice. Revisit: if an AI is seen to skip part of the method.
- 2026-12-26. Decision: in [#213](https://github.com/kphutt/skills/pull/213), name no search tool, and say "start with the one made for research". Data: the old text listed six tool names that exist under two server names only. Cost accepted: an AI with a better search tool may not pick it. Revisit: if a try shows that.
- 2026-12-26. Decision: in [#213](https://github.com/kphutt/skills/pull/213), drop three settings only one tool read: the fixed model, the list of allowed tools and the limit of 30 turns. Data: the format has no field for a model or for turns, and marks `allowed-tools` experimental. Cost accepted: "only read" is now a sentence that nothing enforces, and a run has no limit on its length. Revisit: if an AI changes a file or doesn't stop.

## Precedent passes

### Precedent pass 2026-12-26: precedent

What the skill does: it looks for real cases close to a plan, works out what good looks like from them, and gives the one best move to pull in, or says there is none.

What the first test showed: on 33 flawed plans its advice was useful on 17, against 30 for a good short prompt. On 19 plans that held up it gave needless advice on 10, against 2. Those are our main judges' counts. Judges from another company counted only 3 needless pieces, against 0, so the size of that gap is not settled. It never said "leave the plan alone". Its sources were real, so the weak part is judging what is worth doing, not finding things.

Opened by the agent that ran the pass. The numbers below were checked again on the pages. Findings are put in our own words unless in quotation marks:

- Coding agents asked to fix code that was already fixed, 2026: told to check first and to leave the code alone if the bug was gone, two models rightly held back in 80.5% and 88.5% of cases, up from 65.0% and 60.5%. Telling them only to reproduce the bug did not help. On half-fixed code that still needed work, the same prompt left edits in only 18.7% and 6.4% of cases. The authors say: "Prompt engineering thus trades one failure mode for another". Code fixes, not plans. https://arxiv.org/html/2605.07769
- A company's code review tool, 2025: a second model that keeps or drops each comment raised precision (the share of comments that were right) from 57.03% to 65.59%. Recall (the share of real problems caught) fell from 45.50% to 39.77%. The filter was trained for the job and aimed at false comments, not at true but needless ones. https://arxiv.org/html/2501.15134
- Predicting which review comments developers act on, 2026: filters with no training dropped 29.14% to 75.94% of the comments nobody acted on, but kept only 36.07% to 87.42% of the ones people did act on. https://arxiv.org/html/2612.24188
- People and language models picking analogies for business problems, 2026: models found nearly every true match, but also picked many false ones that hung together well and did not fit. People missed more and were right more often. 199 people and eight models, most of them older ones, on two small made-up problems with no web search. https://pubsonline.informs.org/doi/full/10.1287/stsc.2025.0426
- Surgeons learning a new operation, 2013: 71 surgeons, more than 6,500 operations. They learned more from other people's failures than from other people's successes. Only the abstract was read. It watched people, in medicine, and did not run a trial. https://pubsonline.informs.org/doi/10.1287/mnsc.2013.1720
- A review of 43 studies on showing designers examples, 2015: examples led to ideas that were newer but closer to the example and less varied. Fewer and less common examples helped more. Design tasks, people only. https://www.cmu.edu/me/idig/pdfs/Design_meta_analysis_inspiration_fixation.pdf
- Forecasting a project's cost from the record of similar projects, 2021: average cost overrun fell from 38% to 5% on large UK projects. It also compared projects that used the method with ones that didn't. Neither was a trial, so other causes may have helped. https://journals.open.tudelft.nl/ejtir/article/download/5504/5000/18137
- Showing a model past cases before it decides a request, 2026: on close calls, agreement with the human answer changed by −19.7 and −15.4 points for two strong models. The requests were refunds, warranties and claims, chosen because they were hard. https://arxiv.org/html/2611.00672
- Review comments tied to a team's own written rules, 2025: developers took up 42% of them, against 22% from a plain model. One company, code review. https://arxiv.org/html/2512.17540
- Models that search but do not open the page, 2026: answers built only on search results had citations that did not back them 6.4% of the time, against 2.3% when a page was opened. Questions about facts that had changed. https://arxiv.org/html/2610.21731

Adopted: nothing. No source tests a skill that searches for cases and then advises on a software plan. The nearest ones show a gain in one place and a cost in another, so the skill should not change without a test.

To test, on fresh plans. The first test's plans gave us the problem, so they can't also show that a fix works. For each idea, use 20 plans with a flaw the project later fixed and 20 that held up, and judges who don't know which version wrote what. The bars below are our own starting points, not from a source. Set them before the first run and don't move them after.

- **A separate worth check at the end.** Today the agent that found the move also argues against it, and in the answers we read the move always survived. Instead, a fresh agent gets the plan, the project and the bare move, without the write-up that sells it. It answers four questions. What goes wrong if this is skipped? How likely is that here? Does the project already handle it? What does it cost? Then it keeps the move or says "leave the plan alone". The evidence is the review filter and the gain from letting agents hold back. The limit is that the same sources show good advice lost too. It can only remove advice, so it won't find more flaws.
  - Cheap test: run the skill once per plan, then run the check on those same answers. Compare before and after.
  - Drop it unless needless advice on the sound plans falls by at least half and at most one useful answer on the flawed plans is lost. Also drop it if the skill gives fewer than four needless answers to begin with, since the test then can't tell.
- **Look for cases that went badly, not only good ones.** The skill starts from good examples. Add one search for a similar project that made this plan's main choice, or went without the move, and was hurt by it. Cite it and say how close it is, or say none was found. The evidence is the surgeon study, which is about people. The short prompt that beat the skill already asks for proof that the main choice fails, so this may only copy it.
  - Cheap test: run the skill as it is, the skill with this search, and the short prompt, once each per plan.
  - Drop it unless useful answers on the flawed plans rise by at least four, needless answers on the sound plans rise by no more than one, and it is useful at least as often as the short prompt.

Test them one at a time, the worth check first. It goes straight at the needless advice and costs one extra short run per plan.

Declined:

- **Say again, or louder, that it may stay silent.** The skill already says so and never did it in the test. Pushing harder in the same prompt also stopped agents from acting when they should have.
- **Collect more examples.** Fewer, less common ones helped designers more, and models' trouble was false matches, not missed ones.
- **Show it a store of past cases with how they turned out.** Past cases pulled two strong models away from the human answer on close calls.
- **Add a forecast from similar projects as a step.** It works on numbers such as cost. It doesn't say which change to make.
- **Add more checks that sources are real.** All 150 of the sources that could be checked were real and backed the claim, so there is little left to gain.

Left for a later pass: whether tying each move to the project's own written rules makes it more useful. The gain in code review was large, but it came from one company and a set of rules written for the tool. How many searches and opened pages "nothing better" needs stays with PRE-1. The last source supports counting opened pages, not search results, but gives no number to use.
