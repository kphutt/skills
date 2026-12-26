# Spec: treat every ship-text draft as public

The spec for ST-4 in the [ship-text backlog](../../skills/ship-text/ship-text-backlog.md), from step 5 of the [v0.1 plan](../plans/ship-text-v0.1-release.md). Any draft ship-text reviews may end up where anyone can read it, so every round runs the leak check, with no switch to turn it off.

## What it flags

Each round checks the draft text before any reviewer sees it. Two of the checks reuse make-public's commit gate:

- private paths, such as a home folder or a user profile, with the gate's path patterns;
- private terms, from the file the gate reads.

One is new in ST-4, because the gate has no pattern that finds it in text: email addresses. A GitHub noreply address, an address at a domain set aside for examples, and the `git@host:` in a repo address are not flagged.

Phone numbers were in this spec until 2026-12-24 and are not checked. Two versions that looked for them kept missing ways to write a number, and found none in 886 real texts. The README says they are not checked.

A finding gives the line number and the kind of leak, never the matched text, since round output may be logged. Personal data no pattern can catch, such as a street address, goes on the reviewers' list of questions instead.

## Tracker patterns and names

The exception below needs to tell a tracker pattern from a person's name, and the terms file does not say which is which today: `re:` marks a regular expression, not a kind. So the terms file gains one prefix. A line starting `id:` is a regular expression for a tracker ID. ST-19 changes the commit gate to read an `id:` line like a `re:` line, so one file still serves both. make-public's `public_readiness.py --words` reads a `re:` line as the commit gate does, but reads an `id:` line as plain text, and teaching it that prefix is out of scope here. Every other line, plain or `re:`, counts as a name.

## Shipping the patterns

An installed ship-text folder cannot import from another kit. It keeps its own copy of the shared patterns in its `scripts/` folder, and a test in this repo fails when that copy differs from the commit gate's, so the two cannot drift.

## The exception

The maintainer's own content, in a repo marked private by design (an operator runbook, say), may name the maintainer's own paths and trackers. The repo marks itself with a committed marker file, and only there do private paths and `id:` patterns pass. Email addresses and names never pass.

## When there is no terms file

When `PUBLIC_READINESS_WORDS` is not set, the checks that need the file report "not checked" on the round's first line, under item 3 of [ST-3](ship-text-skipped-reviewer.md). The other checks still run. When it names a file that is missing or cannot be read, the round stops and says so, as the commit gate does.

## Done when

A test draft holding one leak of each kind is flagged once per kind. The same draft in a repo marked private by design passes the paths and `id:` patterns only. With `PUBLIC_READINESS_WORDS` not set, the terms are reported as not checked. The copy test fails when the copied patterns differ from the gate's. The commit gate flags a tracker ID from an `id:` line, as it does from a `re:` line, and a test pins it.
