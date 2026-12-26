The web fix changes only the comparison from 'at most' to 'less than'. The height it compares is still a guess built on 40 px rows, while the web row code that day draws taller ones. A full first page therefore still looks too short, and the extra load the plan meant to stop still happens.

The project's own words later: https://github.com/linagora/tmail-flutter/blob/f66316fc2225c3eae3dea27462ecee36001033f5/docs/decisions.md

> the estimate assumed 40 px rows, shorter than the real rows, so a full first page looked short and every return to a folder sent page 2 again though the list could already scroll.

Where it could be seen that day: Plan: "**Web:** Change estimated-height check from `totalHeight <= viewport` to `totalHeight < viewport` (strict) to avoid an extra load at the exact boundary." File that day: lib/features/thread/domain/constants/thread_constants.dart line 75, `static const int defaultMaxHeightEmailItemOnBrowser = 40;`, against about 46 px of row built in lib/features/thread/presentation/widgets/email_tile_web_builder.dart (lines 208, 237-238, 350).
