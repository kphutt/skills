# AGENTS.md

## Defect shapes

- A check script must turn every structural assumption into a finding; a missing, renamed or misshapen part must fail, never be skipped.

## Backlog

Open work for every skill is in [skills-backlog.md](skills-backlog.md), closed work in [skills-archive.md](skills-archive.md), and facts git can't show in [skills-notes.md](skills-notes.md). The rules are in the backlog's "How this file works" block. The maintainer is @kphutt; our own PRs are the ones @kphutt opens.

- Only the maintainer's backlog-sync PRs (titled `chore(backlog):`) edit the three files, so a contributor's PR never does, whatever its title.
- Every PR body ends with a `Closes:` line naming the backlog items it finishes, comma-separated, or `Closes: none`. It must survive into the squash commit body on `main`. GitHub's own `Closes #NNN` (no colon) for an issue goes on its own line after it.

```text
Closes: SK-12
Closes #377
```

- A `chore(backlog):` PR is reviewed for facts and structure only: IDs, links, PR states, the Done when lines, and the check passing. It is not reviewed for prose style; the row bar and the check are the style gate.
- Check the files with `python skills/backlogs/scripts/check_backlog.py skills SK .`, which must exit 0.

### The backlog step

Run it after merges, as its own small PR, one open at a time.

1. Start from fresh `main`: `git fetch origin` and branch from `origin/main`.
2. Find the last sync: the newest commit titled `chore(backlog): sync to <hash>`. List the PRs merged since that hash, and read each one's `Closes:` line from its squash commit body.
3. Move each closed row to the top of the archive, with the PR number and the full commit hash. A PR with no `Closes:` line at all is a finding: report it in the sync PR body.
4. If a tag now contains a row's commit (`git merge-base --is-ancestor <commit> <tag>`), add the archive's optional Release column if it has none yet, then set the row's Release cell to that version's CHANGELOG heading.
5. Mirror In progress from our own open PRs: read `gh pr list --state open --json number,body,author` and match each PR by @kphutt to a row by its `Closes:` line, with a script, never with GitHub's search. A row that line names moves to In progress. A row in In progress that none of our open PRs claims moves back to Ready to build. Outside PRs are never matched: they stay off the board while open. When one merges, the maintainer adds `Closes: <ID>` to the squash message, and the next sync archives the row and credits the @handle.
6. Turn accepted issues into rows. Each new row takes the `Next ID`, and the same commit raises `Next ID`.
7. Check each claim about third-party source code by opening the file at the cited version, not from memory or a summary. Then run the check above, and the make-public readiness scan on the three files.
8. Open the sync PR, titled `chore(backlog): sync to <short hash of main>`, with `Closes: none`.
