# AGENTS.md

## Defect shapes

- A check script must turn every structural assumption into a finding; a missing, renamed or misshapen part must fail, never be skipped.

## Backlog

The repo keeps several backlogs, each with three files: open work in `<project>-backlog.md`, closed work in `<project>-archive.md`, and facts git can't show in `<project>-notes.md`. The rules are in each backlog's "How this file works" block. The maintainer is @kphutt; our own PRs are the ones @kphutt opens.

- **The root backlog**, [skills-backlog.md](skills-backlog.md) with prefix `SK`, holds work for the whole repo: packaging, the commit gate, the README, going public, and rules every kit follows.
- **A skill's backlog** sits in its folder, `skills/<name>/<name>-backlog.md`, with the skill's own prefix. It holds work on that one skill.
- **Which backlog a change belongs to:** a change inside one skill's folder belongs to that skill's backlog. A change to the repo's root files, or one that spans several skills, belongs to the root backlog.
- **A skill gets its backlog on its first real work.** Until then it has no backlog files. The backlog step that adds its first row creates its three files from the backlogs kit's templates, picks a prefix that is free in the tree and in issue and PR text, adds a row to the prefix registry and adds a link to the root backlog's Links list.
- **The prefix registry** is a table in [skills-notes.md](skills-notes.md#prefix-registry). It lists every backlog and its prefix, and a prefix belongs to one project only.

- Only the maintainer's backlog-sync PRs (titled `chore(backlog):`) edit any backlog's three files, so a contributor's PR never does, whatever its title.
- Every PR body ends with one `Closes:` line naming the backlog items it finishes, comma-separated, or `Closes: none`. The IDs may come from several backlogs, since each prefix names its own. It must survive into the squash commit body on `main`. GitHub's own `Closes #NNN` (no colon) for an issue goes on its own line after it.

```text
Closes: SK-99, ST-99
Closes #377
```

- A `chore(backlog):` PR is reviewed for facts and structure only: IDs, links, PR states, the Done when lines, and the check passing. It is not reviewed for prose style; the row bar and the check are the style gate.
- Check every backlog with `python skills/backlogs/scripts/check_all_backlogs.py skills`, which must exit 0. It fails on a missing or misshapen registry, a misshapen templates table, a backlog the registry does not list, a registry row with no backlog file, a project, prefix or path used twice, no row for the root project, a template outside `assets/`, and any finding from `check_backlog.py` in any backlog. A kit template named like a backlog (`*-backlog.md` under an `assets/` folder) goes in the registry's "Backlog templates" table instead.

### The backlog step

Run it after merges, as its own small PR, one open at a time. One sync covers every backlog in the repo.

1. Start from fresh `main`: `git fetch origin` and branch from `origin/main`.
2. Find the last sync: the newest commit titled `chore(backlog): sync to <hash>`. List the PRs merged since that hash, and read each one's `Closes:` line from its squash commit body.
3. Move each closed row to the top of its own backlog's archive, found by the ID's prefix in the registry, with the PR number and the full commit hash. A PR with no `Closes:` line at all is a finding: report it in the sync PR body. So is a `Closes:` line that names an old ID from an "IDs moved" table in `skills-notes.md`: the row to close is its new ID.
4. If a tag now contains a row's commit (`git merge-base --is-ancestor <commit> <tag>`), add the archive's optional Release column if it has none yet, then set the row's Release cell to that version's CHANGELOG heading.
5. Mirror In progress from our own open PRs: read `gh pr list --state open --json number,body,author` and match each PR by @kphutt to a row by its `Closes:` line, with a script, never with GitHub's search. A row that line names moves to In progress in its own backlog. A row in In progress that none of our open PRs claims moves back to Ready to build. Outside PRs are never matched: they stay off the board while open. When one merges, the maintainer adds `Closes: <ID>` to the squash message, and the next sync archives the row and credits the @handle.
6. Turn accepted issues into rows, in the backlog the change belongs to. Each new row takes that backlog's `Next ID`, and the same commit raises it. A row for a skill with no backlog yet first creates that skill's backlog, as above. New or split rows go into a feature's Rows or, as the exception, are left out, and renamed IDs are updated in the Features table. If the sync adds, changes, reorders or finishes a feature, the PR body starts with a short "Features for review" list (each feature, what changed and why); the maintainer reviews features, and a row-only change needs no such review. The Features table's order is the priority, set by the maintainer with each session; Ready to build rows follow it apart from linked dependencies, and reordering goes in the same list. A feature whose Done when holds is archived only after the maintainer confirms it: the list asks for that, and the PR is not merged until it is given. Then it gets one line under `## Features done` in its notes file, and its row leaves the table.
7. Check each claim about third-party source code by opening the file at the cited version, not from memory or a summary. Then run the check above, and the make-public readiness scan on every backlog's three files.
8. Open the sync PR, titled `chore(backlog): sync to <short hash of main>`, with `Closes: none`.
