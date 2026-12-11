# Spec: the checklist every skill must pass

The spec for SK-15 in the [root backlog](../../skills-backlog.md), from step 8 of the [v0.1 plan](../plans/ship-text-v0.1-release.md). A stranger should be able to tell from the README alone what a skill does, whether it works today and what they may do with it.

## The checklist

A skill folder passes when all of these hold:

1. **Before and after.** The README shows one real input and the skill's output for it, in two fenced blocks, before any section on how it works.
2. **Status line.** One line near the top says what works today and what does not, as the [readme-format](../../skills/readme-format/README.md) kit's Status section asks.
3. **Tests.** The folder has a `tests/` folder that the repo's test command runs, and the suite passes. A kit with no code (a guide or a template) is exempt, and its `Kind:` line says which it is.
4. **Measured result.** Any claim about how well the skill works names the test set and the score, with the command that reproduces it. With no score yet, the README makes no quality claim.
5. **License.** The `SKILL.md` frontmatter has a `license:` value, and the repo's `LICENSE` file covers it.

## How it is checked

A script, `scripts/check_skill.py <folder>`, checks items 1, 2, 3 and 5 and prints one line per failure. It runs in the push checks on every folder under `skills/`. No script can tell a quality claim from a plain one, so the pre-merge review checks item 4: every number about quality in the README must cite a command or a file.

A missing README, a missing section or unreadable frontmatter fails the check. Nothing is skipped.

## Out of scope

The README's section order beyond items 1 and 2, which the readme-format kit owns.

## Done when

The script runs in the push checks, fails on a folder missing any of items 1, 2, 3 or 5, and ship-text's folder passes it.
