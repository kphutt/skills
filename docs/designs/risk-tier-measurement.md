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

Not read yet.
