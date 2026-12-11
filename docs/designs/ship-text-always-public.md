# Spec: treat every ship-text draft as public

The spec for ST-4 in the [ship-text backlog](../../skills/ship-text/ship-text-backlog.md), from step 5 of the [v0.1 plan](../plans/ship-text-v0.1-release.md). Any draft ship-text reviews may end up where anyone can read it, so every round runs the leak check, with no switch to turn it off.

## What it flags

Each round checks the draft before any reviewer sees it, for:

- personal email addresses, by the rule make-public's commit gate uses, where a GitHub noreply address passes;
- phone numbers;
- private paths, such as a home folder or a user profile, with the commit gate's patterns;
- tracker references: the `re:` patterns in the private terms file the commit gate reads;
- private people's names: the plain terms in that same file.

The patterns are imported from the commit gate, not copied, so the two cannot drift. A finding gives the line number and the kind of leak, never the matched text, since round output may be logged. Personal data that no pattern can catch, such as a street address, is on the reviewers' list of questions instead.

## The exception

The maintainer's own content, in a repo marked private by design (an operator runbook, say), may name the maintainer's own paths and trackers. The repo marks itself with a committed marker file, and only there do private paths and tracker references pass. Email addresses, phone numbers and private people's names never pass.

## When the terms file is missing

The two checks that need it report "not checked" on the round's first line, under the same rule as ST-3. The other checks still run.

## Done when

A test draft holding one leak of each kind is flagged once per kind. The same draft in a repo marked private by design passes the paths and tracker references only. A missing terms file is reported as not checked.
