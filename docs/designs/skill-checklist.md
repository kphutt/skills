# Spec: the checklist every skill must pass

The spec for SK-15 in the [root backlog](../../skills-backlog.md), from step 8 of the [v0.1 plan](../plans/ship-text-v0.1-release.md). A stranger should be able to tell from the README alone what a skill does, whether it works today and what they may do with it.

## The checklist

A skill folder passes when all of these hold:

1. **Before and after.** The README has a `## Before and after` section that shows one real input and the skill's output for it, in two fenced blocks, before any `## How it works` section.
2. **Status line.** One line before the first `## ` heading says what works today and what does not, as the [readme-format](../../skills/readme-format/README.md) kit's Status section asks.
3. **Tests.** A folder that holds code (any `.py` file) passes when one run of `python -m pytest` on `skills/` collects at least one test from a file inside that folder, and the suite passes. That one run is the check's test command, since the push checks today run each kit's tests separately and would not collect a newly opted-in folder. A folder with no code is exempt. The check decides from what the folder holds, never from a line the author writes.
4. **Measured result.** Any claim about how well the skill works names the test set and the score, with the command that reproduces it. With no score yet, the README makes no quality claim.
5. **License.** The `SKILL.md` frontmatter has a `license:` value, and the repo's `LICENSE` file covers it. The check knows MIT, this repo's license. Another license fails until it is added to the check.

## How it is checked

A script, [scripts/skill_version/check_skill.py](../../scripts/skill_version/check_skill.py), checks items 1, 2, 3 and 5 and prints one line per failure. It runs in the push checks on every folder under `skills/` that has opted in by setting `metadata.version` in its `SKILL.md` (see [one version number](one-version-number.md)). No kit here passes yet, so a kit opts in when it is ready to release. The output lists each folder that has not opted in by name, so none is skipped silently. A script can see that the status line and the two blocks are there, not that they are true, so the pre-merge review reads them. Nor can it tell a quality claim from a plain one, so that review checks item 4 too: every number about quality in the README must cite a command or a file.

A missing README, a missing section or unreadable frontmatter fails the check. Nothing is skipped.

## Out of scope

The README's section order beyond items 1 and 2, which the readme-format kit owns.

## Done when

The script runs in the push checks, fails on an opted-in folder missing any of items 1, 2, 3 or 5, names each folder that has not opted in, and ship-text's folder opts in and passes it.
