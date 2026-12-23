---
name: release-notes
description: Write or check release notes, a GitHub release body, or a CHANGELOG entry as one short line per change with its PR link, in the repository's existing flat or grouped CHANGELOG format. Use when asked to write, draft, shorten or check any of those. It never publishes. Not for commit messages or PR bodies.
license: MIT
---

Prepare the text and stop. Do not create or edit a release.

1. A lead of at most four sentences. 2. An upgrade note only when the same run can now give a different result or stop working; say what changes and what the reader does about it. 3. One line per change: what changed, PR link, @handle for an outside contributor. 4. A compare link to the previous tag.

Copy the format of the newest `CHANGELOG.md` entry: grouped (Keep a Changelog headings, in order) or flat (bullets starting Added, Changed, Fixed). Never mix them. Put flags and output strings in code font. No backstory, superlatives or invented thanks. Leave out empty sections.

Examples and checks: [README.md](README.md). Before you bend a rule, read [why it is there and when to change it](README.md#why-each-rule-and-when-to-change-it).
