# release-notes

Kind: guide

Write release notes and CHANGELOG entries as one short line per change, each with its PR link, so a reader learns in a few lines whether to upgrade and what changed.

- Needs: none.
- Adds: An entry in `CHANGELOG.md`, the text of a release, or both.
- Check: Every item in [Checks](#checks) passes, and any that could not run is reported as not checked.
- When to use it: A new version is about to go out, and its users need to know what changed.

## The shape

1. A lead of at most four sentences: what this release is.
2. An upgrade note, only when the same run can now give a different result or stop working. Say what changes and what the reader does about it. For a result that moves, bound how far, and say what to compare against ("compare 0.1.8 scores with 0.1.8 scores").
3. The changes, one line each: what changed, then the PR link, then credit for an outside contributor by @handle.
4. A link that compares this tag with the previous one.

No backstory, no "why it happened", no caveats that the reader cannot act on. Design reasoning lives in the PR or decision record the line links to.

## Two CHANGELOG formats

Read the existing `CHANGELOG.md` and copy the format its newest entry uses. Never mix the two in one entry, and never rewrite older entries unasked. With no existing file, use grouped.

Grouped uses [Keep a Changelog](https://keepachangelog.com/en/1.1.0/) headings, in its order, each only when it has entries: Added, Changed, Deprecated, Removed, Fixed, Security.

```markdown
## [0.2.0] - 2026-12-01

### Added

- `--resume FILE` finishes a stopped run when the same command runs again. (#379, thanks @sam)

### Fixed

- A temporary folder is no longer left behind on older Python versions. (#382)
```

Flat is one bullet list per version, with no `###` headings. Every bullet starts with a change verb: Added, Changed, Deprecated, Removed, Fixed, Improved, Updated. A Removed or Deprecated line never comes after a Fixed one, so what the reader must act on is not buried. The upgrade note is a paragraph before the first bullet.

```markdown
## [0.1.7] - 2026-11-10

Before you upgrade: scores from 0.1.6 are not comparable with 0.1.7 scores.

- Added `--exclude-tests` to leave tests out of a run (#335).
- Changed `--jobs` to share one set of workers across files (#332).
- Fixed `--runner command` running out of memory on flooded output (#331).
```

The examples are illustrations, adapted from one maintainer's project.

## Rules

- One line per change. About 25 words a sentence and 60 an entry at most. A cap tells you to rewrite, not to trim until the count passes.
- Every flag and every string a user sees in their own output, exactly as typed or printed, in code font. If the release adds a word to the tool's output, the notes contain that word.
- A figure appears only when it decides what the reader does, and it keeps the exact phrase that says what was measured.
- No superlatives and no comparison with other tools.
- A credit or thank-you is never invented. Credit outside contributors by @handle, once in the release notes and on each entry in the CHANGELOG.
- An empty section is left out, never filled with "None".
- Prepare the text and stop. Publishing a release is the maintainer's call.

## Capture at merge time

The notes are only as good as what was written down when each change merged. Each PR that changes what a user sees records, in its body, the category, the exact flags and output strings, the one fact a reader acts on, and any figure with what it measured. A PR that changes nothing visible says so. At release time, build the notes from those records, not by rereading the commit log.

A record with every field filled in (the tool, its output and the figure are made up):

```text
Release note
- Category: Changed
- Flags and output, exact: `--jobs`, and the new output line `sharing 4 workers`
- What the reader does: lower `--jobs` if a run now needs more memory than the machine has
- Figure: 38 s instead of 61 s, the median of 5 runs of the example project with `--jobs 4`
```

Leave out a line that has nothing to say, such as the figure when nobody measured one.

## Checks

These can be checked by a script before the notes go out: every merged PR since the last tag is either mentioned or marked as invisible; every flag named exists in the tool's help output; every output string appears in the built package; every link resolves; the section order holds; the version and date match the tag. A check that could not run is reported as not checked, never as passed.

## Sources

- Keep a Changelog 1.1.0, for the grouped headings and their order: https://keepachangelog.com/en/1.1.0/
- Semantic Versioning: https://semver.org/spec/v2.0.0.html
- "Demystifying Software Release Note Issues on GitHub" (Wu and others), for upgrade notes that cover breaking changes and say what to do: https://arxiv.org/abs/2203.15592
- Examples of one line per change with a PR link: uv (https://github.com/astral-sh/uv/blob/main/CHANGELOG.md), and cargo-mutants (https://mutants.rs/changelog.html).
- A public CHANGELOG in this format: [gdmutant CHANGELOG](https://github.com/kphutt/gdmutant/blob/main/CHANGELOG.md).
- Maintainer decisions: the short version, without backstory, on every release note and CHANGELOG entry (2026-11-14); outside contributors credited by @handle (2026-11-14); a draft that explained every change and caveat was rejected as too long, and a version cut for length rather than purpose dropped new flags.
