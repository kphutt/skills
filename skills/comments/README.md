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

Before it goes out, check that each slot of each ask matches the code you opened. Then a second reader with no stake in the verdict reads it for sense, flow and claims, and you check each point it raises against the code. Give that reader the text, the context and these rules, and no hint of the answer you expect. (One way to run it: [ship-text](../ship-text/README.md), which runs a prose lint and a fresh reader in rounds.)

## Sources

- Maintainer decisions: the review comment shape, every finding an ask, no obvious asks, each ask with where, what and why (2026-11-09), made four slots in order: where as file:line, what happens today, what to change, how a test checks it (2026-12-22); every claim proven by data or a trusted record, and the standing OK for replies that pass every check (2026-11-11); never hand a contributor upkeep we caused, never nudge their schedule, refer to them by @handle (2026-11-14); all text written as if public (2026-11-11); PR bodies open with a plain TL;DR and every PR claim is proven (2026-11-12 and 2026-11-21); no superiority claims and no naming rival products (2026-07-25, clarified 2026-11-11); no employer names outside named places (2026-11-14); blocks the repository asks for do not count toward the one technical line (2026-12-22); a first reply within 48 hours and a closing reply on every report (2026-11-10).
- Google's engineering practices, writing good change descriptions: https://google.github.io/eng-practices/review/developer/cl-descriptions.html
- CHAOSS, time to first response: https://chaoss.community/kb/metric-time-to-first-response/
- Open Source Guides, best practices for maintainers: https://opensource.guide/best-practices/
