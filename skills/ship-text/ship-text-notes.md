<!-- backlog-format: 4 -->
# ship-text notes

What git can't show: facts, and dated decisions, that are not a how-to (those go in `AGENTS.md` or `CONTRIBUTING.md`). A design decision with long reasoning still gets its own decision record, and its line here links to it. Only the maintainer's backlog-sync PRs (titled `chore(backlog):`) edit this file.

- **ship-text's files moved here in December 2026.** The lint came in with [#172](https://github.com/kphutt/skills/pull/172) and the review rounds with [#174](https://github.com/kphutt/skills/pull/174).
- **How the kit grew before it was public.** Dates only, since that history stays private. 2026-11-08: one playbook, written after several rejected drafts of release notes. 2026-11-09: the rules a script can count moved into a Vale style. 2026-11-10: the review rounds. 2026-11-12: one reviewer in place of several, because one vendor's terms forbid a third-party tool from driving its login. 2026-12-22: a question about second meanings, and public docs covered as well as posts.
- **What kept coming back in review.** The cap on sentence length was found wrong in two rounds of [#157](https://github.com/kphutt/skills/pull/157) and all three of [#160](https://github.com/kphutt/skills/pull/160), and the rule on a credit to the bare name Claude in all three of [#166](https://github.com/kphutt/skills/pull/166). Patching did not end it. Cutting both did. ST-16 holds the cap.
- **ship-text's test set and playbook, as last recorded.** The old ship-text board of 2026-11-10 recorded 41 fix cases, 16 keep cases and 53 playbook rules; not re-counted, since those files are not in this repo. The test set stays out of this repo until each case is rewritten (v0.1 plan, step 7).
- **ship-text's review loop was finished before this repo.** The old board's Done list dated it 2026-11-09: each round runs a prose lint and then AI reviewers with fixed questions, stops after three rounds, and logs every decision.
- **This backlog started on 2026-11-28 with rows moved from the root backlog.** The old-to-new IDs are listed in the [root notes](../../skills-notes.md#ids-moved-on-2026-11-28).

## Decisions

- 2026-12-26. Decision: in [#222](https://github.com/kphutt/skills/pull/222), keep the reader's prompt as it is. Data: the trial in that pull request, with and without a question about personal details. Cost accepted: a detail that is hard to spot may be missed. Revisit: when a reader misses a personal detail in a real draft.
- 2026-12-26. Deferred: in [#222](https://github.com/kphutt/skills/pull/222), the marker file and the `id:` line. Reopens: someone who runs ship-text in a private repo says that keeping findings or using another list costs them too much. Collect: how many such findings they get.
- 2026-12-26. Decision: in [#220](https://github.com/kphutt/skills/pull/220), use universalmutator's own `analyze_mutants` command, and add no script of ours. Data: it ran on Windows on a copy of the kit, and named the breaks that no test noticed. Cost accepted: a break that Vale can't load counts as noticed, and it isn't counted apart. Revisit: when someone needs that count from the tool.
- 2026-12-26. Decision: in [#220](https://github.com/kphutt/skills/pull/220), replace the 2026-12-23 choice to break the Vale rules only with our own list. The counting script, `ShipTextCounts.tengo`, keeps that list, because no tool we found supports its language. Data: of 195 breaks in the lines of `Leaks.yml` that hold its patterns, the tests missed 57 before and 0 after, and 19 wouldn't load in Vale. Cost accepted: the check runs only when someone starts it, not on every push. Revisit: when a break in a rule gets past the tests.
- 2026-12-27. Decision: the Ready to build order is ST-19, ST-20, ST-21, ST-22. Data: without ST-19, a person using the kit can publish a tracker ID by mistake, because the page doesn't say how to flag one; ST-20 and ST-21 only make the kit's own tests stricter, and ST-20 is six lines; ST-22 is comments that few people read. Cost accepted: a break in a Vale rule can go unnoticed until ST-21. Revisit: closed, ST-19 merged in [#222](https://github.com/kphutt/skills/pull/222), ST-20 in [#217](https://github.com/kphutt/skills/pull/217), ST-21 in [#220](https://github.com/kphutt/skills/pull/220) and ST-22 in [#221](https://github.com/kphutt/skills/pull/221).
- 2026-12-26. Decision: in [#206](https://github.com/kphutt/skills/pull/206), the reader's `first-read` question does not name the kinds of misreading to look for. Data: on 24 planted misreadings, wording that named them caught 12 and the old wording caught 10, which missed the bar set before the trial. Cost accepted: a misreading of those kinds can still get past the reader. Revisit: when someone has a wording to try on new drafts, not on these.
- 2026-12-26. Dial (calibrate, then fix): in [#206](https://github.com/kphutt/skills/pull/206), when ship-text stops = the first round with no wrong claim and no real misreading, and round 3 at the latest. Lives: "Each round" in `SKILL.md`. Moves on: rounds per comment and real findings per round. Adjusted by: the maintainer. Fixes when: 10 more comments have been through it.
- 2026-12-26. Decision: in [#204](https://github.com/kphutt/skills/pull/204), skip the comparison with the commit gate only when `skills-backlog.md` is missing, which means the folder is a copy. Data: the test failed in a copy with "No such file", and in this repo it still fails if the gate moves. Cost accepted: a copy doesn't check that the two stay the same. Revisit: when ship-text ships as its own package.
- 2026-12-26. Decision: in [#204](https://github.com/kphutt/skills/pull/204), keep flagging a date that must stay. Data: "merge it by" and "upgrade by" a date look the same to the lint. Cost accepted: one finding to decline in a release note. Revisit: when a release note draws three or more of these.
- 2026-12-26. Decision: in [#199](https://github.com/kphutt/skills/pull/199), a listed name in the path of the run folder also stops the round. Data: the script prints that path, and output gets logged. Cost accepted: someone who lists their own account name has to keep the run folder outside their home folder. Revisit: when someone reports that they can't.
- 2026-12-26. Decision: in [#199](https://github.com/kphutt/skills/pull/199), copy the two functions that read the list from make-public's commit gate instead of importing them. Data: each kit has to work when it is installed alone, and a test fails when the copies differ. Cost accepted: a change lands in two files. Revisit: when the two kits share a package.
- 2026-12-26. Decision: ST-4 goes first in Ready to build, then ST-18 and ST-15. It looks for the names on the user's list before the lint runs, and a round that finds one ends there; an email address or a home folder path is still only flagged, so an author can keep one that is meant to be public. It does not look for a name split over two lines. Data: [#193](https://github.com/kphutt/skills/pull/193) ran out of review rounds over names split over two lines, and [#194](https://github.com/kphutt/skills/pull/194) mostly over lint messages that quote the draft. Cost accepted: a person takes a listed name out of the draft, or off the list, before seeing any lint findings; a split name passes; ST-18 waits one row. Revisit: if the new pull request runs out of rounds over the same kind of fault, the feature is dropped.
- 2026-12-24. Decision: the Ready to build order is ST-18, ST-4, ST-15. Data: our own agent-spend page held a wrong count until [#190](https://github.com/kphutt/skills/pull/190), so ST-18 may find more on pages people read now; ST-4 stops a private name from reaching a public page; ST-15 only lists gaps; ST-19 waits on ST-4. Cost accepted: a private name in a draft is caught by a reader or the commit gate until ST-4 merges. Revisit: closed, the order was replaced by the 2026-12-26 Decision.
- 2026-12-24. Decision: in [#191](https://github.com/kphutt/skills/pull/191), add a second helper that runs the claims. Data: 6 of 6 known false claims found, against 3 for the existing reader, one run each. The bar set beforehand was two more, with no true claim called false. Cost accepted: one more helper in each round. Revisit: if authors decline most of its findings.
- 2026-12-24. Decision: in [#191](https://github.com/kphutt/skills/pull/191), run it only when a code folder is named. Data: every passage in the trial was about code. Cost accepted: a draft about anything else gets no claim check. Revisit: when it has been tried on such a draft.
- 2026-12-24. Deferred: in [#191](https://github.com/kphutt/skills/pull/191), running the private test set that the ST-5 row names. Reopens: when that set is available to this repo. Collect: false claims missed, and true drafts blocked.
- 2026-12-24. Decision: in [#188](https://github.com/kphutt/skills/pull/188), count rounds from the folders next to the run folder, not from a file in the user's home folder. Data: in all 14 known cases of a draft started again, the two folders sat side by side, and a file would keep a copy of every draft. Cost accepted: a folder kept elsewhere is not counted. Revisit: when such a restart gets through.
- 2026-12-24. Dial (calibrate, then fix): in [#188](https://github.com/kphutt/skills/pull/188), two drafts are one when they share 0.7 of the shorter one's long words. Data: over 6,235 pairs of this repo's pull request descriptions, it matched 64, each one change opened again. Lives: `SAME_DRAFT` in `review.py`. Moves on: a refusal of a different text, or a restart that gets through. Adjusted by: an agent, by PR. Fixes when: 2027-03-24.
- 2026-12-24. Dial (calibrate, then fix): in [#188](https://github.com/kphutt/skills/pull/188), rounds count for 7 days. This is a guess, so that a page can be reviewed again later. Lives: `CAP_DAYS` in `review.py`. Moves on: a restart after more than a week, or a refusal of a page that changed for a new reason. Adjusted by: an agent, in a pull request. Fixes when: 2027-03-24.
- 2026-12-24. Decision: in [#187](https://github.com/kphutt/skills/pull/187), phone numbers are left out. Data: the version in [#186](https://github.com/kphutt/skills/pull/186) found none in 886 real texts, and review kept finding shapes it missed. Cost accepted: a phone number in a draft reaches the helper with no warning. Revisit: when one does.
- 2026-12-24. Decision: in [#187](https://github.com/kphutt/skills/pull/187), a detail is a finding, and the skill asks the author, so a published contact address can stay. Data: the author list of requests and the code of conduct of the GitHub CLI both hold addresses on purpose. Cost accepted: the agent must follow the step. Revisit: when a private detail reaches a helper.
- 2026-12-24. Decision: in [#187](https://github.com/kphutt/skills/pull/187), example domains and `git@host:` are skipped, which the spec did not say. Data: 18 of the 24 addresses a first version found in 500 pull request descriptions were one of these. Cost accepted: none known. Revisit: when one hides a real address.
- 2026-12-24. Decision: in [#187](https://github.com/kphutt/skills/pull/187), a path that starts with `~/` stays an ordinary lint finding and does not stop the round. Data: it holds no user name, unlike the other home paths. Cost accepted: a private folder name after `~/` reaches the helper. Revisit: when one does harm.
- 2026-12-24. Decision: the Ready to build order is ST-15, ST-3, ST-4, and ST-14 waits until a second repo trips on it. Data: ST-15 can find what stops a stranger from using the kit, which nobody has checked since its files came in; ST-3 stops a report from looking complete when a reviewer failed; ST-4 adds a check that a person can do by reading; no user has reported a missing reason in the reference pages. Cost accepted: a limit in `references/` can be hard to change until ST-14. Revisit: closed, ST-3 and the first part of ST-4 merged, and the order is now ST-18, ST-4, ST-15.
- 2026-12-23. Decision: in [#172](https://github.com/kphutt/skills/pull/172), cut the two sentence checks, for length and for code names. Data: all three rounds of #160 found a sentence that was split or joined wrongly. Cost accepted: a long sentence passes the lint, and a person has to notice it. Revisit: if long sentences turn out to be a real problem in shipped text.
- 2026-12-23. Decision: in [#172](https://github.com/kphutt/skills/pull/172), cut the bare name Claude from the rule on AI credit. Data: all three rounds of #166 found this rule wrong about it, in a new way each time. Cost accepted: a credit line that names only Claude passes the lint. Revisit: if such a line gets into shipped text.
- 2026-12-23. Decision: in [#172](https://github.com/kphutt/skills/pull/172), open one more pull request, though #169 was meant to be the last. Data: its last review found no bug, and what was missing is tests. Cost accepted: up to three more reviews. Revisit: if this one uses up its rounds, stop and mark the row blocked.
- 2026-12-23. Decision: in [#172](https://github.com/kphutt/skills/pull/172), break the Vale rules and the counting script with our own list of changes, not a mutation tool. Data: a search found no tool for the script's language, Tengo. The nearest, [universalmutator](https://github.com/agroce/universalmutator), doesn't list it either. Cost accepted: the list holds only the breaks someone thought of. Revisit: closed, the 2026-12-26 Decision replaces it for the Vale rules.
- 2026-12-23. Decision: in [#172](https://github.com/kphutt/skills/pull/172), skip indented code in every rule, as fenced code is. Data: `Counts` read it as prose, and a 29-word finding on eight shell commands failed a run. Cost accepted: a private path in indented code is no longer flagged, the same as in a fence. Revisit: if a real leak gets through that way.
- 2026-12-23. Decision: in [#172](https://github.com/kphutt/skills/pull/172), remove the mode that checks only a commit's added lines. Data: nothing in this repo calls it, and at least four review findings came from it. Cost accepted: an old file with old findings fails as a whole until someone cleans it up. Revisit: when a commit hook needs it.
- 2026-12-22. Decision: in [#174](https://github.com/kphutt/skills/pull/174), the reader is a helper agent in the user's own AI tool, and no product is named. Data: step 3 of the [release plan](../../docs/plans/ship-text-v0.1-release.md). Cost accepted: the reader may share the writer's blind spots, which the README says. Revisit: with ST-2.
- 2026-12-22. Dial (calibrate, then fix): in [#174](https://github.com/kphutt/skills/pull/174), rounds = 3. Lives: `MAX_ROUNDS` in `review.py`. Moves on: findings applied in round 3. Adjusted by: the maintainer. Fixes when: 20 logged runs.
- 2026-12-22. Dial (calibrate, then fix): in [#174](https://github.com/kphutt/skills/pull/174), prompt limit = 30,000 characters. Lives: `MAX_PROMPT_CHARS`. This number is a guess, not measured. Moves on: a long draft whose reader misses planted errors. Adjusted by: the maintainer. Fixes when: ST-11 gives a score.
- 2026-12-22. Decision: in [#172](https://github.com/kphutt/skills/pull/172), keep ship-text in this repo. Data: the goal of the [release plan](../../docs/plans/ship-text-v0.1-release.md) is a kit a stranger can install. Cost accepted: the text changes often, and each tweak becomes a public review. Revisit: when more than half of a month's merged pull requests here are ship-text wording changes.
- 2026-12-22. Decision: in [#172](https://github.com/kphutt/skills/pull/172), the lint requires Vale, with no switch to skip it. Data: step 6 of the [release plan](../../docs/plans/ship-text-v0.1-release.md). Cost accepted: one more install. Revisit: if a user reports they can't install it.
- 2026-12-22. Decision: in [#172](https://github.com/kphutt/skills/pull/172), do not include a third-party word list of stock AI phrases. Data: it is another project's package, so shipping it adds a dependency and a licence to track. Cost accepted: fewer stock phrases caught. Revisit: with ST-11, the scored test set.
- 2026-12-22. Decision: in [#172](https://github.com/kphutt/skills/pull/172), refuse text Vale would skip, instead of reading it some other way. Data: Vale 3.26.0 exits 0 on it, and `lint.py` can't tell that from a clean run. Cost accepted: a doc with a `<pre>` block must use a code fence. Revisit: if a real doc can't.
- 2026-12-22. Decision: in [#172](https://github.com/kphutt/skills/pull/172), read math between single dollar signs as prose. Data: Vale 3.26.0 skips the text between two shell variables on one line, and it reports nothing. Cost accepted: a mark inside such math, as in `$n!$`, is flagged. Revisit: if a real doc needs that math.
- 2026-12-22. Decision: in [#172](https://github.com/kphutt/skills/pull/172), `lint.py` decides what is a comment, code or a heading, and the counting script trusts it. Data: the script's own guess hid text in 34 of 2,767 random layouts, and this hid none in 12,223. Cost accepted: Vale run without `lint.py` takes a comment mark in code for a real one. Revisit: if a layout still hides text.
- 2026-12-22. Decision: one of ST-2's two reviewers becomes a say-back reader, and stays only if it beats the pair without it. Data: the maintainer agreed in chat on 2026-12-22; the `first-read` question already asks about two readings but nothing asks for a say-back; the prior art is the Comprehension reviewer in google/elephant-goldfish-model (Apache-2.0), at https://github.com/google/elephant-goldfish-model/blob/636786c9706f999006deaf9d729e50580b3ae885/agents/comprehension.md, read on 2026-12-22, whose "Paraphrase First" step this row's step does not copy. Cost accepted: ST-2 gains a second comparison run, and ST-1 still goes first. Revisit: when ST-2's dev-split comparison runs.
- 2026-12-10. Decision: ST-3 and ST-4 move to Ready to build below ST-2. Data: their specs merged in #60 (`docs/designs/ship-text-skipped-reviewer.md` and `ship-text-always-public.md`); both change ship-text's own files, which ST-1 moves into this repo, so neither can start before ST-1. Cost accepted: they wait behind ST-2's comparison run although they do not depend on it. Revisit: closed, ST-1 merged in [#174](https://github.com/kphutt/skills/pull/174) and the 2026-12-24 Decision sets the order.
- 2026-12-07. Decision: the long-doc method (ST-13) belongs in ship-text's backlog, as a Needs definition row that waits for a pilot, and no skill text is written yet. Data: ship-text is the repo's review loop for public text and already holds the proof-step and length rows (ST-5, ST-6, ST-8); readme-format fixes one README's section order and says nothing about rewriting a long page; the method's last technique cut a glossary in purnell-maneuver PRs #49 (+97/-142) and #118, both merged. Cost accepted: the row sits in Needs definition until the pilot reports, so no skill gets the method for now. Revisit: when the pilot's result (techniques that held, fact-list diff, word counts, cold-reader paraphrase, and how the page scored on flow, readability and less duplication) is in.

## Audits

### Works for anyone, 2026-12-26

ST-15 asked whether ship-text works for someone with none of the author's setup. One agent read all 41 files at [a5e3ee6](https://github.com/kphutt/skills/commit/a5e3ee67110dd2bfe0a062c0bbfe74934f283c20).

Fixed in [#204](https://github.com/kphutt/skills/pull/204): the rule against deadlines told people to drop a date their readers need; the commands said `python`, which some systems only have as `python3`; and one test failed in a copy of the folder.

Already had a row: limits and rules with no reason, and with no word on where they don't apply (ST-14); tracker IDs, and repos that are private on purpose (ST-19).

Not checked: Vale was not installed for the audit, so 198 tests were skipped, and nothing was run on macOS or Linux.

<details>
<summary>Every file read</summary>

- `README.md`
- `SKILL.md`
- `references/glossaries.md`
- `references/playbook.md`
- `references/reporting-experiments.md`
- `scripts/fences.py`
- `scripts/leaks.py`
- `scripts/lint.py`
- `scripts/review.py`
- `ship-text-archive.md`
- `ship-text-backlog.md`
- `ship-text-notes.md`
- `tests/conftest.py`
- `tests/test_fences.py`
- `tests/test_leaks.py`
- `tests/test_lint.py`
- `tests/test_private_names.py`
- `tests/test_review.py`
- `tests/test_style.py`
- `vale/.vale.ini`
- `vale/LICENSE-Google`
- `vale/README.md`
- `vale/styles/ShipText/Apology.yml`
- `vale/styles/ShipText/Attribution.yml`
- `vale/styles/ShipText/BareAdjectives.yml`
- `vale/styles/ShipText/Bold.yml`
- `vale/styles/ShipText/ByHand.yml`
- `vale/styles/ShipText/Claims.yml`
- `vale/styles/ShipText/Counts.yml`
- `vale/styles/ShipText/Deadlines.yml`
- `vale/styles/ShipText/Exclamation.yml`
- `vale/styles/ShipText/Hedges.yml`
- `vale/styles/ShipText/LGTM.yml`
- `vale/styles/ShipText/Labels.yml`
- `vale/styles/ShipText/Leaks.yml`
- `vale/styles/ShipText/Punctuation.yml`
- `vale/styles/ShipText/RightCall.yml`
- `vale/styles/ShipText/Slang.yml`
- `vale/styles/ShipText/Standalone.yml`
- `vale/styles/ShipText/Thanks.yml`
- `vale/styles/config/scripts/ShipTextCounts.tengo`

</details>

## Precedent passes

### Precedent pass 2026-12-26: ship-text

What the kit does: it reviews a draft of public text before it is posted, with a prose lint, a fresh reader and, for text about code, a helper that runs the claims.

Opened by the agent that ran the pass, and the quotes below checked again on the pages:
- Claimify, a method for pulling claims out of text (2025): https://arxiv.org/html/2502.10855v2
- AbsenceBench, on how well models notice what is missing (2025): https://arxiv.org/html/2506.11440v1
- A study of pull request descriptions that don't match their code (2026): https://arxiv.org/html/2601.04886v2
- Fact-checking steps from the Association of Health Care Journalists: https://healthjournalism.org/blog/2016/11/fact-checking-101-step-by-step-tips-to-check-for-errors-annotating-your-stories/
- GitLab's Vale setup: https://docs.gitlab.com/development/documentation/testing/vale
- GOV.UK, fact checking content: https://www.gov.uk/government/publications/how-content-requests-from-government-get-published/fact-checking-content-on-govuk
- OpenSpec's skill for checking its docs: https://github.com/Fission-AI/OpenSpec/blob/ee9038a09e0e8275d6889479f75b692c9305a980/.agents/skills/verify-openspec-docs/SKILL.md
- Anthropic's doc-coauthoring skill, stages 2 and 3: https://github.com/anthropics/skills/blob/00756142ab04c82a447693cf373c4e0c554d1005/skills/doc-coauthoring/SKILL.md
- Humanizer, a skill that edits AI-sounding text: https://github.com/blader/humanizer/blob/0c6cec54e991838dec02f94cb796f219489ecaab/SKILL.md
- A skill that pulls claims out of docs by script: https://github.com/nickcrew/claude-cortex/blob/475c91dfac686cf160e936829a8f8750b8002a3b/skills/doc-claim-validator/SKILL.md
- Doc Detective, which runs tests written in docs: https://github.com/doc-detective/doc-detective

Adopted: nothing.

Tried and declined:
- **List the lines the claim check did not cover.** Fact checkers "underline every fact" before they check any (AHCJ), and OpenSpec's skill asks for a list of "exactly what you verified". The idea was a script that prints each draft line with no claim listed for it. We tried it on the claim lists saved from the twelve skill pages in [#203](https://github.com/kphutt/skills/pull/203). It printed 491 of 790 lines. In a random 45 of those, one reader found 2 that hold a claim to check, and another found 6. The bar, set before the count, was a third. Nearly all the rest were instructions and rules. This does not show how it would do on a pull request description.

Declined:
- **Label every sentence, claim or no claim** (Claimify). It needs a sentence splitter, and finding where a sentence ends is what the length rule failed on (ST-16).
- **Test the draft with 5 to 10 reader questions** (doc-coauthoring). ST-2 already plans a second kind of reader. This could be a third version to compare there.
- **Compare the final text with the original** (Humanizer). ST-13 already plans a list of facts from before and after.
- **Check only what changed in later rounds** (GOV.UK). ship-text reads the whole draft each round, so it can catch a fix that breaks another sentence.
- **Severity levels for lint rules** (GitLab). ship-text blocks nothing, and the skill already says which findings may stay.
- **Pull claims out with patterns** (doc-claim-validator). That skill says itself that claims about behavior are "free-form prose", which patterns miss.
- **Tests inside the docs** (Doc Detective). It fits docs that live for years, not a comment that is posted once.

Left for a later pass: whether a pull request description leaves out a change. In the 2026 study, 22.0% of the mismatched descriptions did that, and 45.4% claimed a change that was not made. ship-text checks the second kind only. It would need the diff, and a few real cases first.
