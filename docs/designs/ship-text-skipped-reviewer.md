# Spec: report a skipped reviewer in the first line

The spec for ST-3 in the [ship-text backlog](../../skills/ship-text/ship-text-backlog.md), from step 4 of the [v0.1 plan](../plans/ship-text-v0.1-release.md). A run that lost a reviewer must not open with a clean summary.

## Today

Each round records one status per reviewer: `ok`, `missing`, `timeout`, `failed`, `empty` or `unparsed`. Any status but `ok` makes the round exit 2. The round summary's first line gives the round number, the lint status and the exit code; the reviewers follow, one line each. The final report names a reviewer that never answered in its last part, under anything unresolved. A reader who stops at the top can miss it.

## The change

1. The first line of each round summary names every reviewer that is not `ok`, with its status, right after the round number, such as `round 2: NOT FULLY REVIEWED: reviewer B timeout`. A fully reviewed round keeps today's first line.
2. The first line of the final report does the same for the whole run, such as `Not fully reviewed: reviewer B timed out in round 2.` A clean opening such as "clean" or "ready" may appear only when every reviewer was `ok` in every round that ran.
3. A lint, or a part of the leak check from [ST-4](ship-text-always-public.md), that could not check is named on the first line the same way.

## Out of scope

Retrying a reviewer. The run still stops and reports, as today.

## Done when

A test that forces one reviewer into each status but `ok` gets a first line naming that reviewer and status, in both the round summary and the final report. A run whose lint or leak check could not check gets the same. A fully reviewed run keeps its clean first line.
