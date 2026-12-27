# Measurement plan: does the risk tier predict review cost?

The plan for SK-47 in the [root backlog](../../skills-backlog.md). The [risk-tier requirements](risk-tier-classifier.md) say what SK-47 must show. This doc fixes the sample, the measures and the pass marks before anyone reads the outcomes, so the results cannot shape the test. The results go in a second PR, under Results.

## The question

Can a PR in a lower tier safely get a lighter review? It can if lower tiers really do have fewer serious findings and fewer later repairs. SK-48 acts on the answer, one tier at a time.

## The sample

Every PR merged on kphutt/skills, kphutt/gdmutant and kphutt/purnell-maneuver from 2026-11-14T03:43:42Z to 2026-12-12T14:29:18Z. That is 452 PRs: 110 at T0, 125 at T1, 205 at T2 and 12 at T3. The T0 PRs are of three kinds: 91 backlog-only, 18 doc-only and 1 dependency bump. No PR is picked by hand, and none is added later.

The tiers come from `scripts/risk_tier/report.py` and the tier map at 84d2fa2. A later change to the map or the rules does not change this sample's tiers.

## When the outcomes are read

Once, on or after 2026-12-27. A repair can take up to 14 days to show up, and on 2026-12-12 only 1 of the 110 T0 PRs was that old. Reading sooner would make T0 look safe because nobody had had time to find its bugs.

## What is measured

For each PR:

- **Rounds.** The highest round number on any of the pre-merge reviewer's full reviews. Counting posts could miss rounds, because before 2026-12-04 one post could be revised in place. A re-check, a cap fix-up check and a stop notice are not rounds.
- **Serious findings.** The reviewer's P1 and P2 findings over all rounds. A separate agent reads each one and marks it behaviour (the change does the wrong thing) or prose (the text is wrong). It is not told the PR's tier.
- **Repairs.** A repair is a later PR whose title starts with `fix:` or `fix(`. It is traced to every earlier PR it cites in the same repo, directly or through an issue. If it cites none, it is traced, for each file it changes, to the last PR that changed that file in the 14 days before it. Backlog files and `CHANGELOG.md` do not count as shared files, since most PRs of a repo lead back to them. So a repair reaches a backlog-only PR only by citing it.
- **Size.** Changed lines, because a bigger PR may cost more rounds whatever its tier.

The same agent reads every traced pair of repair and PR, from all tiers in a shuffled order and without the tiers. It confirms the pair if the repair fixes something that PR got wrong, a wrong tier included. The results list each answer with its reason. Only confirmed repairs count below.

## The pass marks

| Check | Passes when |
|---|---|
| Backlog-only T0 is safe | None of them has a serious behaviour finding, and none has a confirmed repair |
| Doc-only T0 is safe | None of them has a serious behaviour finding, and none has a confirmed repair |
| The tiers are in order | The share of PRs repaired within 14 days of merging is higher at T2 than at T1, and at T1 is the same as at T0 or higher |

The order check leaves backlog-only PRs out of T0, since the file trace cannot reach them, so T0 there is 19 PRs. A tie between T0 and T1 passes, because both may be 0. A tie between T1 and T2 fails. The 14 days give every PR the same time to be repaired. The two safety checks have no such limit: they count every repair merged before the read.

- **A T0 kind is safe:** SK-48 may start with that kind, and only that kind.
- **A T0 kind is not safe:** SK-48 does not lighten it. Each miss is a fault in the map or the rules, and is fixed first.
- **The order fails:** the tiers do not predict repairs, so no tier above T0 gets lighter. A safe T0 kind still may.

The one dependency bump is too few for a verdict, so SK-48 does not lighten that kind.

T3 is reported but not tested. It holds the changes that need the maintainer's yes whatever the tier.

## What can make a result unreadable

- A PR with no full review is left out of rounds and findings, and counted. It still counts for repairs.
- A PR with a review the script cannot parse is listed and left out in the same way. If more than 10% of a tier's reviewed PRs are unparsed, that tier gets no verdict.
- A tier or T0 kind with fewer than 8 PRs left for a measure gets no verdict on it. A count on 2026-12-12, which read only whether a PR had any review, found one on 89 of the 91 backlog-only PRs and 16 of the 18 doc-only ones.

## The starting values

The requirements leave some numbers for SK-47 to calibrate. This plan uses three of them as they stand: the 14-day trace, the 300-line size cap (in the map that set the tiers) and the 8-PR minimum. No value changes in this measurement, so none can be tuned to its outcome. The results print two facts for SK-48 to set the first two by:

- How many days after its PR each cited repair merged, which shows whether 14 days is long enough.
- The findings and repairs of the PRs that only the 300-line size cap raised from T0 to T1.

The weekly and monthly replays are not built, so there is no data to set their timing. That waits for SK-48 too.

## The results

One table of tier against PRs read, median rounds, serious behaviour findings, share with a confirmed repair within 14 days, PRs with a confirmed repair at any time before the read, and median size. The same table follows for each repo, and for each kind of T0 PR.

## Limits

- Zero misses does not mean zero risk. If the PRs are independent, it puts the true rate, at 95% confidence, below about 3% for 89 PRs but only below about 17% for 16. The doc-only answer is the weak one.
- The same-file trace is a guess. It can blame a PR for a bug an older PR made.
- Rounds are capped, so the hardest PRs look cheaper than they were. The cap is 3 on skills, and on the other two repos it went from 3 to 6 on 2026-11-29. Rounds compare fairly only within one repo, and they are not a pass mark.
- A backlog-only PR's repair shows up only if the repair cites it, so that kind rests mostly on findings.
- The tier rules were corrected after a hand check of 450 of these PRs, all but gdmutant#593 and skills#84, which merged later. That check read paths and diffs, never review rounds or repairs.
- The plan's author had already worked on this repo's PRs #71 to #87 and seen their reviews. The per-repo tables show whether the result holds without this repo.

## Results

**No tier gets a lighter review.** All three checks failed. About a third of the reviewed T0 PRs had a serious behaviour finding, raised by the review before the merge. T2 PRs needed a repair about four times as often as T1 PRs, but T0 did not come out lowest, so by the plan's rule the tiers don't predict repairs.

Findings are counted over reviewed PRs, and repairs over all PRs, because a PR with no review can still need a repair.

| Check | Result | What was found |
|---|---|---|
| Backlog-only T0 is safe | Fails | 33 of 89 reviewed PRs had a serious behaviour finding. None had a confirmed repair |
| Doc-only T0 is safe | Fails | 4 of 16 reviewed PRs had a serious behaviour finding, and 1 of 18 had a confirmed repair |
| The tiers are in order | Fails | Repaired within 14 days: T2 21 of 205 (10%), T1 3 of 125 (2%), T0 without backlog-only PRs 1 of 19 (5%) |

- **The order fails by one PR.** The check needs T0's share to be no higher than T1's. T0 is only 19 PRs here, so its single repair is enough to break that: [purnell-maneuver#196](https://github.com/kphutt/purnell-maneuver/pull/196) corrected a page from [purnell-maneuver#190](https://github.com/kphutt/purnell-maneuver/pull/190). The two safety checks don't hang on one PR.
- **It holds without this repo.** With kphutt/skills left out, all three checks still fail: 30 of 77 backlog-only PRs and 2 of 13 doc-only PRs had a serious behaviour finding, and the repair shares are 1 of 15 at T0, 3 of 125 at T1 and 15 of 155 at T2.
- **Lower tiers were not much cheaper to review.** The median was 2 rounds at T0, 3 at T1 and T2, and 2 at T3.
- **What a backlog-only finding looks like.** A row that an open PR already claims still sits in Ready to build, so an agent would start work that is under way. Or the title of a sync PR misses the form that the next sync looks for, so the next one starts from the wrong commit.
- **The misses are not fixed here.** The plan calls each miss a fault in the map or the rules. That doesn't fit the backlog-only ones: the faults are in what a row or a title says, and a path can't show that. It may fit the doc-only ones. Three PRs that change design or spec pages hold 9 of their 10 serious behaviour findings ([skills#60](https://github.com/kphutt/skills/pull/60), [skills#74](https://github.com/kphutt/skills/pull/74) and [purnell-maneuver#135](https://github.com/kphutt/purnell-maneuver/pull/135)), and the one repair is of a design page too. Raising such pages to T1 might help. This sample suggested the idea, so it can't also prove it.
- **What this means for SK-48.** It has no safe kind to start with, so every kind of T0 PR keeps its full review. Doc-only PRs without design or spec pages are the first kind to test, on new PRs. The one dependency bump had no findings and no repair, but one PR is too few for a verdict. T3 was counted and not tested, as planned.

### The tables

A behaviour finding is one where the change does, or would do, the wrong thing. Rounds and findings count only the reviewed PRs, and repairs count all of them. The two repair columns match because the search by shared file stops at 14 days, and every confirmed repair that cites its PR came within hours.

| | PRs | Reviewed | Median rounds | Serious behaviour findings | Repaired within 14 days | Repaired at any time | Median lines |
|---|---|---|---|---|---|---|---|
| T0 | 110 | 106 | 2 | 50 in 37 PRs | 1 (1%) | 1 | 31 |
| T1 | 125 | 122 | 3 | 35 in 28 PRs | 3 (2%) | 3 | 120 |
| T2 | 205 | 156 | 3 | 79 in 52 PRs | 21 (10%) | 21 | 207 |
| T3 | 12 | 12 | 2 | 6 in 3 PRs | 1 (8%) | 1 | 198.5 |

The three kinds of T0 PR:

| | PRs | Reviewed | Median rounds | Serious behaviour findings | Repaired within 14 days | Repaired at any time | Median lines |
|---|---|---|---|---|---|---|---|
| Backlog-only | 91 | 89 | 3 | 40 in 33 PRs | 0 (0%) | 0 | 27 |
| Doc-only | 18 | 16 | 2 | 10 in 4 PRs | 1 (6%) | 1 | 90.5 |
| Dependency bump | 1 | 1 | 1 | 0 | 0 (0%) | 0 | 4 |

kphutt/gdmutant:

| | PRs | Reviewed | Median rounds | Serious behaviour findings | Repaired within 14 days | Repaired at any time | Median lines |
|---|---|---|---|---|---|---|---|
| T0 | 47 | 47 | 2 | 19 in 16 PRs | 0 (0%) | 0 | 21 |
| T1 | 48 | 47 | 2 | 9 in 8 PRs | 0 (0%) | 0 | 85 |
| T2 | 95 | 86 | 3 | 36 in 28 PRs | 8 (8%) | 8 | 210 |
| T3 | 11 | 11 | 2 | 5 in 2 PRs | 1 (9%) | 1 | 199 |

kphutt/purnell-maneuver:

| | PRs | Reviewed | Median rounds | Serious behaviour findings | Repaired within 14 days | Repaired at any time | Median lines |
|---|---|---|---|---|---|---|---|
| T0 | 45 | 44 | 3 | 20 in 16 PRs | 1 (2%) | 1 | 56 |
| T1 | 77 | 75 | 3 | 26 in 20 PRs | 3 (4%) | 3 | 225 |
| T2 | 60 | 56 | 3 | 36 in 18 PRs | 7 (12%) | 7 | 327.5 |

kphutt/skills:

| | PRs | Reviewed | Median rounds | Serious behaviour findings | Repaired within 14 days | Repaired at any time | Median lines |
|---|---|---|---|---|---|---|---|
| T0 | 18 | 15 | 2 | 11 in 5 PRs | 0 (0%) | 0 | 16.5 |
| T2 | 50 | 14 | 2 | 7 in 6 PRs | 6 (12%) | 6 | 105.5 |
| T3 | 1 | 1 | 2 | 1 in 1 PR | 0 (0%) | 0 | 198 |

Every PR and every answer is in two files, so anyone can count again: [prs.csv](risk-tier-measurement/prs.csv) has one row for each of the 452 PRs, and [marks.csv](risk-tier-measurement/marks.csv) has the mark and the reason for each finding and each traced pair.

### Two facts for the starting values

- **Days to a cited repair.** The 5 confirmed ones merged 0.06, 0.07, 0.10, 0.24 and 0.37 days after the PR they repaired. A sixth, [purnell-maneuver#281](https://github.com/kphutt/purnell-maneuver/pull/281), came 16 days after [purnell-maneuver#137](https://github.com/kphutt/purnell-maneuver/pull/137), and the judge could not tell whether it was a repair. So 14 days covered every sure case, but there were only five.
- **The 300-line cap** raised 8 PRs from T0 to T1, all in kphutt/purnell-maneuver. They had 3 serious behaviour findings, in 2 of the PRs, and 5 serious prose findings. None was repaired.

### How it was read

- The plan merged in [#88](https://github.com/kphutt/skills/pull/88) on 2026-12-12 at 15:25 UTC, before the first read. The reviews and repairs were downloaded on 2026-12-27 between 00:01 and 00:14 UTC. The tier report ran with `--days 44`, which covers the whole sample and stays under the script's limit of 500 PRs.
- 56 PRs had no full review, 49 of them at T2. Most merged before the reviewer was set up on their repo, or came from an outside contributor. No review was left out as unreadable.
- The script that reads the reviews was corrected after the download, because older reviews write their counts in other ways. In 31 PRs the review's summary counted more serious findings than it had posted as comments. The judge read those summaries too, which added 31 findings.
- One AI judge (Opus 5.6) marked all 257 serious findings and 128 traced pairs, in shuffled order, without the tiers. One review summary held two findings (I136a and I136b), and one held no new finding, so there is no I165. The judge worked from rules written before the download. It did not check whether the reviewer was right.
- Two pairs stayed unclear: [purnell-maneuver#208](https://github.com/kphutt/purnell-maneuver/pull/208) after [purnell-maneuver#188](https://github.com/kphutt/purnell-maneuver/pull/188), and [purnell-maneuver#281](https://github.com/kphutt/purnell-maneuver/pull/281) after [purnell-maneuver#137](https://github.com/kphutt/purnell-maneuver/pull/137). Counting them as repairs changes no check.

### What could be wrong

- **The line between behaviour and prose decides a lot in backlog files.** The judge counted a row in the wrong place, or a Done when that can't be met, as behaviour, because an agent acts on it. A reader who disagrees can sort `marks.csv` another way. Backlog-only T0 still fails if only one such finding stands, and [gdmutant#521](https://github.com/kphutt/gdmutant/pull/521) is a plain case: its title would have made the next sync archive a row twice.
- **Some findings are counted twice.** A few PRs were reviewed twice at the same commit, and some summaries repeat a posted finding. This raises the number of findings, and not the number of PRs that had one.
- **The judge saw labels.** Some reviews call their own findings "behaviour" or "prose", so the judge was not blind to the reviewer's opinion.
- **Most repairs rest on a guess.** 21 of the 26 were found through a shared file. T2 PRs are also bigger than T1 PRs, 207 lines against 120 at the median, so size may explain part of the gap between them.
- **Some repairs are missing.** Only PRs titled as a fix count, so a mistake that was put right in some other PR is missed.
