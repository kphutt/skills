---
name: comments
description: Write or check a PR review comment, a reply to an issue or outside contributor, or a PR description, so every claim is proven, every finding is an ask with a reason, and nothing private leaks. Use when drafting any of those. It never posts. Not for the review loop of lint and fresh-reader rounds (that is the ship-text skill).
license: MIT
---

Write the text, then stop. Never post it.

- Write as if public: no personal data, private paths, tracker IDs or employer names.
- Prove every claim against the code at the PR's current head. Cut what can't be proved. No superiority claims, no rival products.
- Review comment on someone's PR: thank them by @handle, give a verdict ("Looks good", never "LGTM"), one sentence on what the change now does for users, then "N asks before I merge:". Every finding is an ask that blocks merge and fills four slots in order: where (`file:line`), what happens today, what to change, how a test checks it (it fails before the change and passes after; for an open question, the test that settles it; with no test to run, a command and its expected output). Fill each from the code, tests and real output you opened first. Start from [assets/review-comment.template.md](assets/review-comment.template.md).
- Reply to an issue: first reply within 48 hours, and close with what happened.
- PR description: a one-sentence plain TL;DR, then at most one technical line. Blocks the repository's rules ask for in this PR do not count toward it, and come after it unless the rule places them elsewhere.

Full rules: [README.md](README.md). Before you bend a rule, read [why it is there and when to change it](README.md#why-each-rule-and-when-to-change-it).
