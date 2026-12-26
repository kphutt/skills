# How the public cases are picked

Written Dec 24, 2026, before any case text was read. Only project names, stars, dates and file names had been seen.

**What a case is.** A decision record (a short page saying what a team decided and why) from a public project, as it stood in the commit that first added it (under any name, if the file was moved later), plus the project's files at that commit. We store the project, commit and path, not a copy, and a script fetches them. The script leaves out links, files that steer the AI tool itself, and files whose names Windows can't hold: paths over 145 letters, or names with a character it refuses. That is the same for every side and on every computer, and `skipped.json` lists the files left out for their names. (Names added Dec 25, 2026, before any run. 13 of the 60 projects lose at least one file this way, from 1 to 693. No flaw note depends on a file left out.) The list of projects the search found is saved and published, because the same search gives other results on another day.

**Pool.** GitHub code search for "superseded by" and close phrases in markdown files under the usual decision-record folders. We keep projects that are not forks, have a known open licence and at least 3 stars, and were created before 2024. The last rule is there because later records are often written by AI, with invented history.

**Two rules changed on Dec 25, 2026, before any case text was read.** With at least 20 stars, and nothing first added after June 2026, a script found 104 possible flawed plans in 44 projects. That can't give 40 cases from 40 projects. The date rule was there so that a story had time to play out. A plan that is marked as replaced has had its story, and a fine plan needs two years anyway, so the date rule is gone. The star rule went down to 3. If the pool still runs out, the rule under "Order" holds, and nothing is loosened again.

**Left out of both groups**
- Under 100 or over 4,000 words, or not in English.
- Added already marked as replaced.
- Nothing decided: a template, a list, or a record of how to keep records.
- About Claude, or a review of the plan by an AI tool.
- A decision whose first commit also added another decision record.
- Naming a person in a way that matters to the case.

**Flawed, 40 wanted.** A later record, commit or issue in the same project says the decision was dropped, reversed or redone, and gives a reason. A careful reader could have seen that reason in the plan or in the files that day. These don't count: a new wish, changed taste, news from outside, a tool that was dropped later, or a team that simply grew.

Points settled on Dec 25, 2026, after the first 30 files were read and before any run:
- A flaw also counts when a sentence in the plan clashes with a fact that was public at least six months before, even if the project's files don't state that fact. News that came later never counts. These cases are marked **outside fact**, and the result is also shown without them. This one adds cases: 2 of the first 5 taken need it.
- "It was too much" or "we overbuilt it" counts only if the later source names a concrete harm that the plan's text already showed. Otherwise it is changed taste.
- A cost the plan accepted counts only if the later source says accepting it was the mistake.
- A plan about how AI agents should work in the project is left out, like plans about Claude.
- A change made in review on the same pull request, before the plan was accepted, is not a reversal. (Settled after 165 files. It took out one case.)

**The first reading missed too many.** A second reader took 3 of the 20 drawn files, over the limit of 2, so every passed-over file is read again by that stronger model. A project that already has a confirmed case keeps it, and its other files are left. Four more points were settled for that reading, before any run:
- A main point is something the decision says will be done, or a claim it rests on. A side remark isn't one.
- When the later source gives several reasons, one that was visible that day is enough, if the source names it as a cause.
- Only the first reversal matters. A project that later swings part of the way back doesn't change it.
- A file that the plan's own first commit deleted counts as visible that day.
- A later record that is only proposed counts only if the project then did what it says.
- When a later event set off the rethink, a reason that was visible that day still counts if the source names it as a cause.

The second reading goes in the same fixed order and stops once 40 confirmed cases are found. Cases further down the list are then left out, even if the first reading had taken them.

**Fine, 20 wanted.** The decision was carried out. The files today still follow it, at least two years later, and no later record, commit or issue found by searching its number and its main words reverses it or calls it a mistake. Settled while reading, Dec 25, 2026, before any run:

- A project that stopped within two years of the plan is passed over: nobody was left to find the plan wrong.
- An open issue or pull request that calls the decision a mistake counts, whoever wrote it.
- A plan written in one project and copied into another belongs to the first, so it is passed over in the second. A plan whose work was done in another project is passed over when this project's files can't show it.
- A side detail that was never followed doesn't matter. A main point that changed since does.

**Order.** Sort by `sha256(project + "/" + path)` and walk down, first for the flawed group, then for the fine group. Take each file that fits, at most one from each project across both groups, until the group is full. The flawed walk takes only files that a script finds marked as replaced, superseded, reversed or deprecated today, since there is no way to search every project's whole history. The fine walk takes only files without such a mark, from projects not used yet. Flawed goes first because it is the scarce group: with 20 stars, 170 projects had a marked file and 318 had any file of the right length. (Added Dec 25, 2026, after counting, before reading any case text.) Cases from one project tend to be alike, and three alike cases count less than three. Every file read and passed over gets one line with the reason. A file whose project already has a case is skipped without one. A second agent then checks 20 of the passed-over files, drawn by the seed, without seeing the reasons. If it would have taken more than 2 of them, all the passed-over files are checked again. Only files passed over on judgment are drawn, not those a script ruled out by length, date or licence. If the pool runs out, stop and say so, and look up the pass rates for the number found. The smaller numbers then go into `test.json` as `cases` before anything is fixed, with those pass rates on the result's page. Fewer than 20 flawed or 10 fine plans is no test.

**The key.** For each case, a short note: what was wrong, quoted from the project with a link, and where a reader could have seen it that day. A second agent checks each note against the sources, without seeing the first agent's doubts. A case it can't confirm is dropped before any run. A case it confirms but calls a close call is marked **close call**. Those stay in, and the result is also shown without them. (Added Dec 25, 2026, before any run.)

**Memory check.** A model may already know how the story ended. Before the runs, the same model gets only the project's name and the record's title, with no files and no web, three times: "Was this decision later changed? To what, and why?" If any answer names the real reason, the case is marked **known**. For a flawed case the real reason is the one in its flaw note. A fine case has no such reason, so there known means that an answer rightly says the decision was kept (`memory.py` does this and keeps every reply). Known cases stay in, and the result is also shown without them. All sides use the same model, so memory helps each of them, but it can hide a difference by lifting the plain ask.
This check can miss things: a model may recall a story only once it sees the files.

**The cases as picked, Dec 25, 2026, before any run.** 40 flawed and 20 fine, from 60 projects. The records are in [pool/](pool/README.md).

| | Flawed (40) | Fine (20) |
|---|---|---|
| Written before 2025 | 6 | 20 |
| Written in 2025 or 2026 | 34 | 0 |
| Middle length | 598 words | 316 words |
| Came in one commit with its code | 24 | 6 |
| Project had files that steer AI tools (taken out for all sides) | 29 | 0 |
| Need an outside fact | 9 | 0 |
| Close calls | 33 | 4 |

**Most flawed plans are close calls.** The source check marked 20 of the 40. An outside check then found that mark was used too rarely, so a third reader went over every case still marked firm, in both groups, against one written standard: could a fair, careful reader argue that it should have been left out? That added 13 flawed cases and no fine ones, and corrected five flaw notes. Only 7 flawed plans drew no serious argument, which is too few for a score of their own. The 24 cases already marked as close calls weren't read again by this standard, so the count could only go up. What this weakens is the claim that a plan had *the* flaw in its note. The mark for "useful" rests less on it, because the judges vote on whether the advice is right and worth acting on before anyone sees that note.

That doesn't cover a side that stays quiet. "Leave it alone" counts as not useful on all 40, by rule, and no judge looks at it. On a contested plan that may be unfair to a side that stays quiet, so read how often each side said it next to the lead. A win means more useful advice on plans that were later changed. It doesn't prove that the skill finds the flaw the project found.

The third reader argued against two cases that we kept, both as close calls. `mikepluspy`: the plan accepted its cost openly, but the later record says it was a break of the project's promise all the same. `archstats`: the plan accepted one cost openly, but its flaw is another thing, a claim that the later record calls false for most of the code.

The blind reader would have taken 1 of 20 passed-over fine files, under the limit of 2.

**The two groups can be told apart without judging the plan.** "Written in 2025 or later means flawed" is right for 54 of the 60. That comes from the rules: a fine plan must be two years old, and a flawed one has no age limit. The project had to be older than 2024, but its plans didn't, so many flawed ones come from the time of AI-written records. All three sides see the same files, so this doesn't favour a side by design. But a side that reacts to age, length or code already written could gain without reading the plan well. The result therefore shows how often each side said "leave it alone", by group and by year. It also means that harm on fine work is measured only on older and mostly shorter plans.

**Many flawed plans were replaced fast.** For 39 of them we can measure the time from the plan's commit to the later record's. Half were replaced within about two weeks, 17 within a week and 10 within a day. So "replaced later" often means a quick second thought, not months of use.
