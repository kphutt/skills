# Spec: the front matter every SKILL.md must have

The spec for SK-37 in the [root backlog](../../skills-backlog.md). An AI tool decides whether to load a skill from the few lines at the top of its `SKILL.md`, so those lines must be ones every tool can read.

## The standard

The open [Agent Skills specification](https://agentskills.io/specification), in full, as of commit [217be54](https://github.com/agentskills/agentskills/blob/217be548739f21d6008915c29aefe320ea1a90af/docs/specification.mdx) (2026-08-04). It has no version numbers, so the commit is the pin. That page says which fields are required, which are allowed and how long each may be. This page does not repeat it.

One rule here is stricter: a field that is present must not be empty.

## How it is checked

[scripts/skill_version/check_frontmatter.py](../../scripts/skill_version/check_frontmatter.py) runs on every commit and in CI. For each folder under `skills/` it applies the rules of [skills-ref](https://pypi.org/project/skills-ref/0.1.1/) 0.1.1, the checker the specification names. That version misses three things, so the script does them itself:

- **Types.** It accepts a value of the wrong type, such as a `metadata.version` of `1.0` without quotes.
- **The exact name.** It trims and normalizes the name before it compares it with the folder's.
- **Reading the file.** It ends the front matter at the first `---`, even one inside a value, and never sees the fields after it.

A folder with no `SKILL.md` fails, unless the script lists it as a skill still being moved in. A listed folder that has a `SKILL.md` fails too, and so does a listed name with no folder, so the list can't go stale.

## Known limits

- Fields that only one tool reads, such as Claude Code's `disable-model-invocation`, fail. The specification does not have them.
- The authors of skills-ref call it a demonstration, not for production use. Here it checks our own files and never runs for a user.
- The `skills-ref` command itself still refuses a valid file with `---` inside a value. This check accepts it.
- Nothing announces a change to the specification. Moving to a newer commit is a manual step.

## Done when

`python scripts/skill_version/check_frontmatter.py skills` exits 0 on `main`, exits 1 for a `SKILL.md` that breaks the standard, and runs on every commit beside `check_all_backlogs.py`.
