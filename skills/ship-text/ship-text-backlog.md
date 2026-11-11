# ship-text backlog

Reviewed 2026-11-10. Works today in one AI tool and needs two outside AI reviewers. Its test set is still too small to score it.

ship-text takes a draft of public text, such as a pull request body, a release note or a review comment. It loops until the text reads as a person wrote it and makes sense on first read. It also checks that the text flows and claims nothing the code does not do. It never posts. A person reads the result and decides.

## Next

Prove every claim, the first row. In real use, every false sentence that got through was a claim nobody had run against the code.

## Board

A row is ready when its spec is written and reviewed and its Done when is a check that can run. An agent may then pick it up unattended. A row that is not ready says what it waits on.

| # | Item | Ready | Waits on | Done when |
|---|---|---|---|---|
| 1 | Prove every claim: before round 1 and after each revision, list each claim with the command or file and line that proves it | no | a spec | every false claim in the test drafts shows up as a failing row in the proof table |
| 2 | Judge flow across the whole piece, not one sentence at a time | no | a spec | the choppy drafts in the test set fail the flow check |
| 3 | Report a skipped reviewer in the first line of the report | no | a spec | a run with a missing reviewer cannot open with a clean summary |
| 4 | Review the edits made after the last round | no | a spec | the report shows a review of each late edit, or lists it as unreviewed |
| 5 | Set a length budget for each kind of text | no | a spec | the lint flags a draft over its budget |
| 6 | Run reviewers inside the user's own AI tool, with outside tools as optional extras | no | decision A | a run with no outside tools installed still gets two reviews |
| 7 | Stop counting a code-blind reviewer's unchecked claims as findings | no | decision B | a round with only unchecked claims can end clean, and the claims appear in the proof table |
| 8 | Merge the 53 playbook rules into fewer | no | decision C | the playbook is shorter and every test case still scores the same or better |
| 9 | Score the skill against its bars | no | more cases: 20 fix and 15 keep per scoring set, from 8 or more threads | a scored result is published with the test set it used |
| 10 | Publish the skill | no | the shared repo in the cross-skill backlog | it installs with one command |

## Decisions needed

Answer these before an unattended run, so the agent never stops to ask.

- A. Should reviewers run as fresh-context prompts inside the user's AI tool? Recommended: yes, since most users will not have both outside tools.
- B. Should a reviewer that cannot see the code count its unchecked claims as findings? Recommended: no. The proof step in row 1 checks them instead.
- C. Should the playbook drop from 53 rules to fewer, merged rules? Recommended: yes, because a reviser applies only the rules it remembers.

## Not doing

- Posting the text. A person always makes the final call.
- A switch to skip the lint. A skip switch is a bypass.

## Done

Newest first. Older entries move to `archive/done-YYYY-MM.md`, one file per month.

- 2026-11-09: the review loop. Each round runs a prose lint, then two AI reviewers with fixed questions. It stops after three rounds and logs every decision.
- 2026-11-09: a test set of 41 fix cases from 19 threads and 16 keep cases. It is split by thread, with a locked holdout.
- 2026-11-09: a 53-rule writing playbook. Each rule says how it is checked.
