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

- **Rounds.** The number of full reviews the pre-merge reviewer posted. A re-check, a cap fix-up check and a stop notice are not rounds.
- **Serious findings.** The reviewer's P1 and P2 findings over all rounds. A separate agent reads each one and marks it behaviour (the change does the wrong thing) or prose (the text is wrong). It is not told the PR's tier.
- **Repairs.** A repair is a later PR whose title starts with `fix:` or `fix(`. It is traced to a PR it cites in the same repo, if the two share a changed file. If it cites none like that, it is traced, for each file it changes, to the last PR that changed that file in the 14 days before it. Backlog files and `CHANGELOG.md` do not count as shared files, since most PRs of a repo lead back to them. So no repair can be traced to a backlog-only PR.
- **Size.** Changed lines, because a bigger PR may cost more rounds whatever its tier.

The same agent reads every repair traced to a T0 PR, again without the tier, and says whether the repair fixes something that PR broke. The results list each answer with its reason.

## The pass marks

| Check | Passes when |
|---|---|
| Backlog-only T0 is safe | None of them has a serious behaviour finding. Repairs can't be tested |
| Doc-only T0 is safe | None of them has a serious behaviour finding, and none has a confirmed repair |
| The tiers are in order | The share of PRs with a traced repair rises from T0 to T1 to T2, with backlog-only PRs left out of T0 |

- **A T0 kind is safe:** SK-48 may start with that kind, and only that kind.
- **A T0 kind is not safe:** SK-48 does not lighten it. Each miss is a fault in the map or the rules, and is fixed first.
- **The order fails:** the tiers do not predict repairs, so no tier above T0 gets lighter. A safe T0 kind still may.

The one dependency bump is too few for a verdict, so SK-48 does not lighten that kind.

T3 is reported but not tested. It holds the changes that need the maintainer's yes whatever the tier.

## What can make a result unreadable

- A PR with no full review is left out of rounds and findings, and counted. It still counts for repairs.
- A PR with a review the script cannot parse is listed and left out in the same way. If more than 10% of a tier's reviewed PRs are unparsed, that tier gets no verdict.
- A tier or T0 kind with fewer than 8 PRs left for a measure gets no verdict on it. A count on 2026-12-12, which read only whether a PR had any review, found one on 89 of the 91 backlog-only PRs and 16 of the 18 doc-only ones.

## The results

One table of tier against PRs read, median rounds, serious behaviour findings, share with a repair, and median size. The same table follows for each repo, and for each kind of T0 PR.

## Limits

- Zero misses does not mean zero risk. If the PRs are independent, it puts the true rate, at 95% confidence, below about 3% for 89 PRs but only below about 17% for 16. The doc-only answer is the weak one.
- The same-file trace is a guess. It can blame a PR for a bug an older PR made.
- Rounds stop at 3, so the hardest PRs look cheaper than they were.
- The tier rules were corrected after a hand check of 450 of these PRs, all but gdmutant#593 and skills#84, which merged later. That check read paths and diffs, never review rounds or repairs.
- The plan's author had already worked on this repo's PRs #71 to #87 and seen their reviews. The per-repo tables show whether the result holds without this repo.

## Results

Not read yet.
