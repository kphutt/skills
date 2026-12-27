# AGENTS.md

## Defect shapes

- A check script must turn every structural assumption into a finding; a missing, renamed or misshapen part must fail, never be skipped.

## Kits

- A kit must work for someone with none of the author's setup, such as a work machine or a friend's: plain tools first, the author's own tools only as named examples, no personal paths, accounts or private data, and each rule says where it applies, where it does not and how to adapt it, with its reason and data.

## Any AI

The maintainer's rule, 2026-12-26: "These skills should not be specific to any AI, even if we're only testing with one".

- A skill is written for any AI. Its folder is complete on its own, and it says what it needs in plain words ("a way to search the web"), never as one product's tool. A helper file for one product is an optional extra.
- Public text names an AI product only where the reader needs it: a command, a file name, a source, a quote, or the product that data came from. A model has its version: "Opus 5.6", "GPT-6.3 Astra".
- A test result gives each model's exact version, with its release date in parentheses the first time a page names it: "Opus 5.6 (December 21, 2026)". Take the date from the maker's own page. It shows a reader how current the result is.
- A test result also says what the model could do in the test, such as read files or search the web.
- The program a model ran in, its harness, stays out of the findings, because the data is about the model. It can still change a result, so name it in a footnote or at the bottom of the page, with its exact version. The program is part of the finding if the test compares programs. It is too if the program changed what happened, such as by switching to another model.
- The release date and the harness version are for results written after 2026-12-27. An older page gets them the next time its results change.
- Say that a skill isn't tied to one AI, not that it works in every AI. Nobody has tried them all.
- Locked test records, quotes, history and old design notes stay as they are.

`scripts/skill_version/test_any_ai.py` checks the parts of this that a script can.

## Backlog

The repo keeps several backlogs, each with three files: open work in `<project>-backlog.md`, closed work in `<project>-archive.md`, and facts git can't show in `<project>-notes.md`. The rules are in each backlog's "How this file works" block. The maintainer is @kphutt; our own PRs are the ones @kphutt opens.

- **The root backlog**, [skills-backlog.md](skills-backlog.md) with prefix `SK`, holds work for the whole repo: packaging, the commit gate, the README, going public, and rules every kit follows.
- **A skill's backlog** sits in its folder, `skills/<name>/<name>-backlog.md`, with the skill's own prefix. It holds work on that one skill.
- **Which backlog a change belongs to:** a change inside one skill's folder belongs to that skill's backlog. A change to the repo's root files, or one that spans several skills, belongs to the root backlog.
- **A skill gets its backlog on its first real work.** Until then it has no backlog files. The backlog step that adds its first row creates its three files from the backlogs kit's templates, picks a prefix that is free in the tree and in issue and PR text, adds a row to the prefix registry and adds a link to the root backlog's Links list.
- **The prefix registry** is a table in [skills-notes.md](skills-notes.md#prefix-registry). It lists every backlog and its prefix, and a prefix belongs to one project only.

- Never pick a row from a backlog's `## On hold` section, and never move a row into or out of it unless the maintainer says so. The rules are in [HOW-TO-START](skills/backlogs/HOW-TO-START.md#on-hold-section-optional).

- After each finished item, check that the next few rows are still needed, still the most useful and in the right order. Post any change as a `Next rows:` comment on the merged PR, for the next sync PR to make.
- Only the maintainer's backlog-sync PRs (titled `chore(backlog):`) edit any backlog's three files, so a contributor's PR never does, whatever its title.
- Every PR body ends with one `Closes:` line naming the backlog items it finishes, comma-separated, or `Closes: none, <reason>`, with a real reason on the same line (a bare `none` breaks the rule). The IDs may come from several backlogs, since each prefix names its own. It must survive into the squash commit body on `main`. GitHub's own `Closes #NNN` (no colon) for an issue goes on its own line in the body, above the trailer paragraph, because a line without a colon stops git from reading that paragraph as trailers.

```text
Closes #377

Closes: SK-99, ST-99
```

- A `chore(backlog):` PR is reviewed for facts and structure only: IDs, links, PR states, the Done when lines, and the check passing. It is not reviewed for prose style; the row bar and the check are the style gate.
- Check every backlog with `python skills/backlogs/scripts/check_all_backlogs.py skills`, which must exit 0. It fails on a missing or misshapen registry, a misshapen templates table, a backlog the registry does not list (outside a `.claude` or `.agents` folder, where it gets a note), a registry row with no backlog file, a project, prefix or path used twice, no row for the root project, a template outside `assets/`, and any finding from `check_backlog.py` in any backlog. A kit template named like a backlog (`*-backlog.md` under an `assets/` folder) goes in the registry's "Backlog templates" table instead.

### The backlog step

Run it after merges, as its own small PR, one open at a time. One sync covers every backlog in the repo.

1. Start from fresh `main`: `git fetch origin` and branch from `origin/main`.
2. Open at most one sync PR per repo per day, so one review covers the day's merges. Find the last sync: the newest commit titled `chore(backlog): sync to <hash>`. If that sync's commit date in UTC is today, stop here: the next day's sync takes the later merges. If there is none yet, this is the first sync: start from the setup PR's commit. List the PRs merged since that hash, or since the setup PR's commit on the first sync, and read each one's `Closes:` line from its squash commit body.
3. Move each closed row to the top of its own backlog's archive, found by the ID's prefix in the registry, with the PR number and the full commit hash. A PR with no `Closes:` line at all is a finding: report it in the sync PR body. So is a `Closes:` line that names an old ID from an "IDs moved" table in `skills-notes.md`: the row to close is its new ID.
4. If a tag now contains a row's commit (`git merge-base --is-ancestor <commit> <tag>`), add the archive's optional Release column if it has none yet, then set the row's Release cell to that version's CHANGELOG heading.
5. Mirror In progress from our own open PRs: read `gh pr list --state open --json number,body,author` and match each PR by @kphutt to a row by its `Closes:` line, with a script, never with GitHub's search. A row that line names moves to In progress in its own backlog. A row in In progress that none of our open PRs claims moves back to Ready to build. Outside PRs are never matched: they stay off the board while open. When one merges, the maintainer adds `Closes: <ID>` to the squash message, and the next sync archives the row and credits the @handle.
6. Apply each `Next rows:` comment that @kphutt posted on any merged PR after the commit the last sync names, unless an earlier sync already applied it. List the ones applied in the sync PR body. Turn accepted issues into rows, in the backlog the change belongs to. Each new row takes that backlog's `Next ID`, and the same commit raises it. A row for a skill with no backlog yet first creates that skill's backlog, as above. In a backlog with a Features table, each new or split row goes into exactly one feature's Rows, an archived row's ID leaves its Rows cell, and renamed IDs are updated in the Features table. Feature changes follow the Features section of skills/backlogs/HOW-TO-START.md: a "Features for review" list in the PR body, and an agent marks a feature done once its Done when is met and its rows are all closed or moved, with the proof linked in that list.
7. Check each claim about third-party source code by opening the file at the cited version, not from memory or a summary. Then run `python skills/backlogs/scripts/check_all_backlogs.py skills --merged --due`, which must exit 0. With `--merged`, the check also reads the `Closes:` lines of the commits on `main` and fails on a row that is still open though a merged PR closed it. If the row has to stay open, name that PR in the row as `#N` and say what is left. With `--due`, it fails on a decision line in a notes file whose `Revisit:` or `Reopens:` names a date that is here or a row that is archived. Look at that decision again, then give the line a new trigger, or write `closed, <what came of it>` after `Revisit:` or `Reopens:`. Also run the make-public readiness scan on every backlog's three files.
8. Open the sync PR, titled `chore(backlog): sync to <short hash of main>`, with `Closes: none, backlog sync`.
