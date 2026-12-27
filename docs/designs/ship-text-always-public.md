# Spec: treat every ship-text draft as public

The spec for ST-4 in the [ship-text backlog](../../skills/ship-text/ship-text-backlog.md), from step 5 of the [v0.1 plan](../plans/ship-text-v0.1-release.md). Any draft ship-text reviews may end up where anyone can read it, so every round runs the leak check, with no switch to turn it off.

## What it flags

Each round checks the draft text before any reviewer sees it. Two of the checks reuse make-public's commit gate:

- private paths, such as a home folder or a user profile, with the gate's path patterns;
- private terms, from the file the gate reads.

One is new in ST-4, because the gate has no pattern that finds it in text: email addresses. A GitHub noreply address, an address at a domain set aside for examples, and the `git@host:` in a repo address are not flagged.

Phone numbers were in this spec until 2026-12-24 and are not checked. Two versions that looked for them kept missing ways to write a number, and found none in 886 real texts. The README says they are not checked.

A finding gives the line number and the kind of leak, never the matched text, since round output may be logged.

Personal data no pattern can catch, such as a street address, was going to be one more question for the reader. On 2026-12-26 we tried the prompt with and without that question, on three short drafts with a made-up person's address, phone number or birth date, three runs each with Sonnet 5.6, which could not open files or search the web. The reader pointed the detail out in 9 of 9 runs with the question, and in 9 of 9 without it. We had set the bar before the runs: add the question only if the prompt without it found fewer than half. So the prompt stays as it is. These drafts were easy, so a detail that is harder to spot may still be missed.

## Tracker IDs

A tracker ID goes on the same list, as a `re:` line such as `re:(?i)(?<![^\W_])ABC-\d+`. The commit gate, `public_readiness.py --words` and ship-text all read that line already.

Until 2026-12-26 this spec planned a second prefix, `id:`, for such lines. Its only use was the exception below, so it went when that did.

## Shipping the patterns

An installed ship-text folder cannot import from another kit. It keeps its own copy of the shared patterns in its `scripts/` folder, and a test in this repo fails when that copy differs from the commit gate's, so the two cannot drift.

## An exception we dropped

This spec used to plan a marker file for a repo that is private by design. In a repo with that file, private paths and tracker IDs would have passed. We dropped it on 2026-12-26, before it was built, because each part has a simpler answer:

- A private path is a finding, not a stop. The author can say it is meant to be there.
- A tracker ID stops a round only if the user put it on the list. For a private repo, use a list without that line.

It comes back if someone who runs ship-text in such a repo says these two answers cost them too much.

## When the terms file is missing

The checks that need it report "not checked" on the round's first line, under item 3 of [ST-3](ship-text-skipped-reviewer.md). The other checks still run.

## Done when

A test draft holding one leak of each kind is flagged once per kind. A missing terms file is reported as not checked. The copy test fails when the copied patterns differ from the gate's. A test runs the `re:` line the README shows and finds a tracker ID with it. Another shows that a line on the list stops a round.
