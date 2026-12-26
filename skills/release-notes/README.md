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

## Why each rule, and when to change it

A rule marked "our choice" rests on one maintainer's judgment and no measurement. Change it when your readers show you otherwise, unless its row says it is not expected to change.

**The shape**

| Rule | Why | Change it when |
|---|---|---|
| The order: lead, upgrade note, changes, compare link | A reader decides first whether to upgrade, then looks up what changed. A [study of 1,731 GitHub issues](https://arxiv.org/abs/2203.15592) about release notes found that a poor layout can bury important information. The exact order is our choice. | Your readers ask something else first, such as how to install it. |
| A lead of at most four sentences | It is read by people who may read nothing else. Four is our choice. | One sentence says it all, or a major release needs a page of its own. Then link to that page. |
| An upgrade note, only when the same run can give a different result or stop working; say what the reader does | The same study found that people who write release notes miss information more often than they get it wrong, breaking changes above all. A note on every release would teach readers to skip it. That second part is our choice. | Not expected to change. |
| For a result that moves, bound how far and say what to compare | Without a bound, the reader can't tell a changed tool from a changed project. Our choice. | Nobody measured it. Then say that it is not known. |
| One line per change: what changed, the PR link, then credit | A reader scans for what affects them and follows the link for the rest. [uv](https://github.com/astral-sh/uv/blob/main/CHANGELOG.md) does this for enhancements and bug fixes, and explains breaking changes at more length. [cargo-mutants](https://mutants.rs/changelog.html) gives most changes one line. The order in the line is our choice. | The project has no pull requests. Then link the commit. |
| A compare link to the previous tag | It lets a reader check the notes against the code. Our choice. | This is the first release, or the host has no compare page. |
| No backstory, no reasons, no caveats the reader can't act on | They hide the lines that matter. A draft that explained every change was rejected as too long. Our choice. [Keep a Changelog](https://keepachangelog.com/en/1.1.0/) says people also want to know why, and here the link in each line answers that. | The reason changes what the reader does. Then it belongs in the upgrade note. |

**CHANGELOG formats**

| Rule | Why | Change it when |
|---|---|---|
| Copy the newest entry's format, and never mix two in one entry | Readers, and any script that reads the file, rely on the pattern. Our choice. | The maintainer wants to switch. Start with a new entry. |
| Never rewrite older entries unasked | Someone may have linked or quoted them. Our choice. Keep a Changelog is freer: it says there are always good reasons to improve a changelog. | An old entry left out a breaking change. Tell the maintainer, so they can ask for the fix. |
| Grouped when there is no file yet | Keep a Changelog is a published convention, and it groups changes of one type. Making it the default is our choice. | The project's releases hold only a few changes each. Flat is shorter. |
| Grouped headings, in Keep a Changelog's order, only when they have entries | The names and their order come from that convention. It dropped empty sections from its own file because they "create too much noise". | The convention changes. |
| Flat: no `###` headings, and each bullet starts with one of seven verbs | With no headings, the first word is the only sign of what kind of change it is. The list of verbs is our choice. | A change fits none of them. Add the verb, and use it the same way from then on. |
| Flat: Removed and Deprecated never come after Fixed; the upgrade note comes first | What the reader must act on is not buried under what they need not. Keep a Changelog asks that it be "painfully clear when something will break". This order is our choice. | Not expected to change. |

**Wording**

| Rule | Why | Change it when |
|---|---|---|
| About 25 words a sentence | [GOV.UK's limit](https://insidegovuk.blog.gov.uk/2014/08/04/sentence-length-why-25-words-is-our-limit/). It cites research that readers find sentences difficult from about that length. | An exact flag or output string makes the sentence longer. Keep the string. |
| About 60 words an entry | Two sentences at that length and a little room: what changed, and what to do about it. Our choice. | The entry covers more than one change. Split it. |
| A cap tells you to rewrite, not to trim | A version cut for length instead of purpose once dropped new flags. Our choice. | Not expected to change. |
| Flags and output strings exactly as typed or printed, in code font; a new output word appears in the notes | A reader searches the notes for the text on their screen, and one changed letter hides the answer. Our choice. | Not expected to change. |
| A figure only when it decides what the reader does, with the phrase that says what was measured | A number without its conditions promises more than was tested. Our choice. | Not expected to change. |
| No superlatives, no comparison with other tools | They are hard to prove and can turn false when the other tool changes. Our choice. | Readers keep asking how it differs. Answer in the README, with facts they can check. |
| No invented credit; outside contributors by @handle, once in the notes and on each CHANGELOG entry | A false thank-you is a false statement about a person, and a handle is the name they use there. The notes are read once from top to bottom. A CHANGELOG is searched entry by entry, so each entry names its author. Our choice. | A contributor asks for another name, or for none. |
| An empty section is left out | See the grouped headings above: it takes space and says nothing. | Readers ask whether something was forgotten. Then say so in the lead. |

**The work around it**

| Rule | Why | Change it when |
|---|---|---|
| Prepare the text and stop | A release reaches people at once, and copies stay after a correction. Our choice. | Not expected to change. Publishing is a separate step, and the maintainer's call. |
| Capture at merge time, on every PR a user would notice; the others say so | Right after the work, the author still knows the exact flags and figures. A PR that says nothing could be forgotten or invisible, and nobody can tell which. Our choice. | One person merges and releases within the hour. |
| Build from those records, not from the commit log | Keep a Changelog calls commit logs "full of noise": a commit records a step in the code, and an entry tells a user what is different. | There are no records yet. Then read the merged PRs, and start recording. |
| Every item in Checks, before the notes go out | Each one catches a mistake a reader would meet: a missing change, a flag or string that isn't there, a dead link, the wrong version. Our choice. | An item can't apply, such as the help output of a library with no commands. |
| A check that could not run is "not checked", never "passed" | Reported as passed, it hides the gap from the person who decides to release. Our choice. | Not expected to change. |

## Sources

- Keep a Changelog 1.1.0, for the grouped headings and their order: https://keepachangelog.com/en/1.1.0/
- Semantic Versioning: https://semver.org/spec/v2.0.0.html
- "Demystifying Software Release Note Issues on GitHub" (Wu and others), for upgrade notes that cover breaking changes and say what to do: https://arxiv.org/abs/2203.15592
- GOV.UK, why its sentence limit is 25 words: https://insidegovuk.blog.gov.uk/2014/08/04/sentence-length-why-25-words-is-our-limit/
- An example of one line per change with a PR link: uv (https://github.com/astral-sh/uv/blob/main/CHANGELOG.md). One line per change, mostly without the link: cargo-mutants (https://mutants.rs/changelog.html).
- A public CHANGELOG with mostly the same headings, and with some entries longer than this format allows: [gdmutant CHANGELOG](https://github.com/kphutt/gdmutant/blob/main/CHANGELOG.md). Versions 0.1.5 to 0.1.11 give PR numbers, and the others don't.
- Maintainer decisions: the short version, without backstory, on every release note and CHANGELOG entry (2026-11-14); outside contributors credited by @handle (2026-11-14); a draft that explained every change and caveat was rejected as too long, and a version cut for length rather than purpose dropped new flags.
