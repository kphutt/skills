# Spec: one version number per skill

The spec for SK-16 in the [root backlog](../../skills-backlog.md), from step 2 of the [v0.1 plan](../plans/ship-text-v0.1-release.md). A user who installs a skill should see the same version everywhere it is stated.

## The source of truth

The version lives in one place: the `metadata.version` field of the skill's `SKILL.md` frontmatter, which the open Agent Skills format allows. It is a semantic version string, such as `"0.1.0"`.

## The other places that state it

Each must match the source, or state no version:

- The newest version heading in the skill's `CHANGELOG.md`, when the file exists (`## 0.1.0`, or `## [0.1.0]`, with an optional date after it). An `Unreleased` heading above it is allowed.
- Every `vX.Y.Z` string in the README's status line. That is the line whose first word is `Status`, followed by a colon, a dash, a table bar or nothing. A hyphen that joins `Status` to the next word, as in `Status-code`, is not a dash. With nothing after it on that line, the next line of text counts.
- The git tag that releases the skill. It is checked at release time only, since a tag comes after the merge.

## How it is checked

A test reads the source and each other place for every folder under `skills/`. When any place differs, it fails and names the file and both values. A skill with no `metadata.version` passes while no other place states a version. Once any place does, a missing source fails, so a version cannot appear first in a changelog.

The check is [scripts/skill_version/skill_version.py](../../scripts/skill_version/skill_version.py), and its tests run it on this repo in the push checks. A part that is there but can't be read also fails: frontmatter that is not valid YAML or repeats a key, a `version` at the top level of the frontmatter, a `metadata` that is not a set of keys, a `metadata.version` that is not a semantic version string, a newest changelog heading with no version, a fenced code block that never closes, or a file whose name differs only in case.

## Out of scope

Choosing the next version. Which change needs which bump is a release decision, not a check.

## Done when

A skill folder whose changelog or README states a version that differs from `metadata.version` fails the test suite, and a folder where they match passes.
