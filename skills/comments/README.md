# comments

Kind: guide

How to write review comments, replies to contributors, and PR descriptions, so the reader knows what to do and why, and everything said is true.

- Needs: none.
- Adds: No files.
- Check: A second reader finds nothing in the text that breaks a rule below. See [Checking a draft](#checking-a-draft).
- When to use it: Before you post a review comment, answer an issue or an outside contributor, or open a PR.

## Every text

1. Write it as if it is public, whatever the repository's visibility. No personal data, personal email, private local paths, internal tracker IDs, or employer names.
2. Prove every claim before it goes out: a code path, a command and its output, or a CI log line, checked against the code at the PR's current head. A lint pass or someone's earlier say-so is not proof. What can't be proved is cut.
3. State only what data or a trusted record shows. Never pass on what someone said or guessed, the maintainer's own words included, without checking it.
4. Describe what the change does. No superiority claims ("first", "only", "best", "unique") and no naming another product to compare. An open-source tool you use may be named as a plain fact.
5. The text stands alone. Never "see the ticket" or "as discussed": the reader has neither.
6. Short, and still complete. An expert and a newcomer should both follow it. Terse and choppy fails as surely as padded.
7. No deadlines and no nudges to move faster.

## Review comments on someone else's PR

1. Open with thanks by their GitHub @handle (never a real name they have not put on GitHub), a verdict ("Looks good" or "Looks great" when true, never "LGTM"), and one sentence on what the change does for users. When the change does not do its job yet, the verdict says so plainly.
2. Then "One ask before I merge:" or "N asks before I merge:", numbered when there are two or more. Start from [assets/review-comment.template.md](assets/review-comment.template.md).
3. Every finding is an ask that blocks merge. Never "optional", never `nit:`. If it is not worth asking for, drop it.
4. Each ask fills four slots, in this order, and stands alone for someone who never read the code. Their AI may have written it.
   1. Where: `file:line` at the PR's current head.
   2. What happens today: what goes wrong now, in one plain sentence. This is the reason for the ask.
   3. What to change: the outcome, not the implementation. Name a fix only when the obvious one has a trap.
   4. How a test checks it: a test that fails before the change and passes after it. For an open question, slot 2 says what you could not settle, and this slot names the test that settles it, which may pass at once. Where no test applies, as on a docs-only change, name a command and the output it must give after the change.
5. Fill each slot from what you opened before drafting: the code at the head, the tests that exist, and the real output of a run. A slot you can't fill from those is not ready: open what is missing, or drop the ask.
6. Don't ask for the obvious, such as a rebase.
7. Post one consolidated comment. Later rounds say what is done and number only what is still open.
8. Upkeep you caused is yours: a conflict from your merge order, catching the branch up, a CHANGELOG fix. Do it on their branch and say it is done.
9. Never accuse a contributor of using AI, and never ask.
10. Bot findings on an outside contributor's PR stay private. Fold the ones that hold up into your own comment.

An example of the shape (the name and code are made up):

```text
Thanks, @sam. Looks great. A test that floods its output can no longer exhaust memory under
either test framework.

2 asks before I merge:

1. `runner/bounded_output.py:12`: today `BoundedOutput.of` lives in the runner module, which is
   installed for every user, and only tests call it. Please move it into the test helpers. A test
   that imports the runner module and finds no `of` on `BoundedOutput` checks it.
2. `runner/bounded_output.py:30`: today output that hits the cap is cut with no notice, so a reader
   takes it for the whole output. Please make cut output say that it was cut. A test that floods the
   output and expects the notice at the end checks it.
```

## Replies to issues and outside contributors

- Reply first within 48 hours, and close every report with what happened: fixed in which PR, a duplicate of what, or not taken and why.
- Where the maintainer has given a standing OK, a short reply that passes every rule above and the draft check below may go out without the maintainer reading it first. Anything that fails goes to the maintainer.

## PR descriptions

- Open with a one-sentence TL;DR in plain words: what was wrong, and that it is fixed.
- Then at most one short technical line: exact names, and any step to run after merge. A block the repository's rules ask for in this PR, such as its template's sections, a release-note record or a closing trailer, does not count toward that line. It comes after the line unless the repository's rule places it elsewhere.
- No backstory that retells the TL;DR.

## Checking a draft

Before it goes out, check that each slot of each ask matches the code you opened. Then a second reader with no stake in the verdict reads it for sense, flow and claims, and you check each point it raises against the code. Give that reader the text, the context and these rules, and no hint of the answer you expect. (One way to run it: [ship-text](../ship-text/README.md), which runs a prose lint and a fresh reader in rounds. Give it the context and these rules as its context file, since its reader sees neither otherwise.)

## Why each rule, and when to change it

A rule marked "our choice" rests on one maintainer's judgment and no measurement. Change it when your readers show you otherwise, unless its row says it is not expected to change.

**Every text**

| Rule | Why | Change it when |
|---|---|---|
| Write as if public; nothing private | A private repository can become public, and copies of a comment, such as notification emails, can't be called back. Our choice. | Not expected to change. |
| Prove every claim at the PR's current head, and cut what can't be proved | The code may have changed since you last read it, and a lint pass checks form, not whether a claim is true. One false claim costs the author work and makes the rest harder to trust. Our choice. | Not expected to change. |
| State only what data or a trusted record shows | A guess that is passed on reads like a fact. Our choice. | Not expected to change. |
| No superiority claims, and no product named to compare | Such a claim is hard to prove and can turn false without any change in your code. A tool you use is a plain fact, so it may be named. Our choice. | Readers keep asking how it differs. Answer with facts they can check. |
| The text stands alone | The reader may have no access to the ticket or the talk it points to. Our choice. | Not expected to change. |
| Short, and still complete | A [study of code review comments](https://arxiv.org/html/2302.11686v2) says a review should be concise and easy to understand, and should explain itself. The rule sets no length. | Readers ask what you meant. Then say more. |
| No deadlines and no nudges | An outside contributor gives their own time. Our choice. | The contributor asked for a date, or a release needs one. Then give the date and its reason once. |

**Review comments**

| Rule | Why | Change it when |
|---|---|---|
| Open with thanks by @handle, a verdict and one sentence on what the change does | The author learns first where they stand, and the sentence shows you understood the change. When the change does not do its job yet, a kind verdict that hides it wastes a round. A real name may be one they chose not to give. Our choice. | You and the author review each other's work daily. Then the verdict is enough. |
| "Looks good", never "LGTM" | A newcomer may not know the abbreviation. Our choice. | Everyone who reads the repository's reviews uses it. |
| "N asks before I merge:", numbered from two up | The author can see how much is left and answer by number. Our choice. | Your review tool counts open asks for the author. |
| Every finding blocks merge; no "optional", no `nit:` | In [interviews at Microsoft](https://www.microsoft.com/en-us/research/wp-content/uploads/2016/02/bosu2015useful.pdf), authors rated comments that found real defects as useful, and rated praise and out-of-scope future work as not useful. They rated small points, such as style and typos, somewhat useful or useful, so dropping those is our choice, not the study's. It means an author never has to guess what is required. [Google's guide](https://google.github.io/eng-practices/review/reviewer/comments.html) labels them instead, for example with "Nit:". | Your reviewers and authors already share a set of labels. |
| Four slots, in order: where, what happens today, what to change, how a test checks it | Google's guide suggests explaining why, and `file:line` takes the author to the place. The author sees the problem, knows when it is solved and can prove it. Each ask stands alone because the author may not know the code, for example when an AI wrote it. The four slots and their order are our choice. | A slot is empty in most of your asks. |
| Say the outcome, not the implementation | Google's guide says that letting the author decide can give a better solution, because the author is closer to the code. Naming a fix only when the obvious one has a trap is our choice. | The author asks how you would do it. |
| The test fails before the change and passes after | A test that passes both times shows nothing about the change. An open question has no known failure yet, so its test may pass at once. A docs change has nothing to run, so a command's output stands in. Our choice. | Not expected to change. |
| Fill each slot from what you opened | A slot filled from memory can be wrong about the code at the head. Our choice. | Not expected to change. |
| Don't ask for the obvious | It spends the author's attention on what they would do anyway. Our choice. | The author is new and has missed the step. |
| One consolidated comment; later rounds number only what is open | The author can plan the work once, and settled points don't come back. Our choice. | The change is large enough to review in parts. Say so in the first comment. |
| Upkeep you caused is yours | The author did nothing to cause it, and you can do it faster. Our choice. | You can't push to their branch. Then ask, and say why. |
| Never accuse a contributor of using AI, and never ask | The code can be judged without knowing. A wrong guess insults someone who gave their time. Our choice. | Your project requires contributors to say so. Then ask everyone, in the PR template. |
| Bot findings on an outside contributor's PR stay private | A bot's finding can be wrong, and the contributor can't tell which ones you stand behind. Our choice. | The bot already posts on every PR, and contributors are told so. |

**Replies, PR descriptions and drafts**

| Rule | Why | Change it when |
|---|---|---|
| First reply within 48 hours | A [study of the mailing lists of four open source projects](https://doi.org/10.1109/hicss.2011.264) found newcomers who got a reply, especially within 48 hours, more likely to take part again. That is a link, not a proof of cause, and it studied mailing lists, not issues. [CHAOSS](https://chaoss.community/kb/metric-time-to-first-response/) defines how to measure the time. | You can't keep it. Write the time you can keep in `CONTRIBUTING.md`. |
| Close every report with what happened | The person who reported it learns whether to upgrade, look elsewhere or stop waiting. Our choice. | Not expected to change. |
| A short reply may skip the maintainer only with a standing OK and a pass on every rule | A reply goes out under the maintainer's name, so the maintainer decides how far that trust goes. Our choice. | A reply that went out this way turned out wrong. Then take the OK back until the cause is fixed. |
| PR description: a one-sentence TL;DR first | [Google's guide](https://google.github.io/eng-practices/review/developer/cl-descriptions.html) asks for a first line that says what is being done and stands alone. Plain words, and naming what was wrong, are our choice. | One sentence can't say it. Then the PR may hold two changes: split it. |
| At most one short technical line | The diff holds the detail. This is our choice, and Google's guide asks for more: the problem, why this solution, and its shortcomings. | Reviewers keep asking for background. Add it, or link to it. |
| Required blocks don't count toward that line, and come after it | A repository's own rule wins over this kit, and the reader still meets the summary first. Our choice. | The repository's rule places them elsewhere. |
| No backstory that retells the TL;DR | Reading the same thing twice costs time and adds nothing. Our choice. | Not expected to change. |
| A second reader with no stake, told no expected answer | A writer reads what they meant, not what they wrote. A reader who knows the answer you want may give it back to you. The reader can be wrong too, so you check each point against the code. Our choice. | No second reader is free. Then say that the check did not run. |
| Write the text, then stop; never post it | A posted comment reaches people at once, and deleting it doesn't unsend the emails. The person decides. Our choice. | Not expected to change. A short reply under a standing OK has its own row above. |

## Sources

- Maintainer decisions: the review comment shape, every finding an ask, no obvious asks, each ask with where, what and why (2026-11-09), made four slots in order: where as file:line, what happens today, what to change, how a test checks it (2026-12-22); every claim proven by data or a trusted record, and the standing OK for replies that pass every check (2026-11-11); never hand a contributor upkeep we caused, never nudge their schedule, refer to them by @handle (2026-11-14); all text written as if public (2026-11-11); PR bodies open with a plain TL;DR and every PR claim is proven (2026-11-12 and 2026-11-21); no superiority claims and no naming rival products (2026-07-25, clarified 2026-11-11); no employer names outside named places (2026-11-14); blocks the repository asks for do not count toward the one technical line (2026-12-22); a first reply within 48 hours and a closing reply on every report (2026-11-10).
- Google's engineering practices, writing good change descriptions: https://google.github.io/eng-practices/review/developer/cl-descriptions.html
- CHAOSS, time to first response: https://chaoss.community/kb/metric-time-to-first-response/
- Open Source Guides, best practices for maintainers: https://opensource.guide/best-practices/
- "Joining Free/Open Source Software Communities: An Analysis of Newbies' First Interactions on Project Mailing Lists" (Jensen, King and Kuechler, 2011), for the 48 hours: https://doi.org/10.1109/hicss.2011.264
- "Characteristics of Useful Code Reviews: An Empirical Study at Microsoft" (Bosu and others, 2015), for what authors find useful: https://www.microsoft.com/en-us/research/wp-content/uploads/2016/02/bosu2015useful.pdf
- A study of what makes a code review useful to OpenDev developers (Turzo and Bosu, 2023): https://arxiv.org/html/2302.11686v2
- Google's engineering practices, how to write code review comments, which differs from this kit on labels: https://google.github.io/eng-practices/review/reviewer/comments.html
