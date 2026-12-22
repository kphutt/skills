# readme-format

Kind: template

The order and rules for a project README, so a newcomer learns what the project is, whether it is for them, and how to try it, in the first screen. Copy [assets/README.template.md](assets/README.template.md) to start.

- Needs: none.
- Adds: `README.md` at the repository's root.
- Check: Every required section is there, in the order below, each command in the file was run and did what the README says, and every link works.
- When to use it: A repository has no README, or a newcomer can't tell from the one it has what the project is or how to try it.

## The order

Required sections are marked. Leave out an optional section that has nothing to say, rather than filling it.

1. Title (required). The project's name as it appears in the repository and the package.
2. One-line description (required). What it does, in plain words, under 120 characters. Use the same line as the repository's description.
3. Status (required while the project is pre-1.0 or not yet usable). One line: what works today and what does not.
4. What it is (required). A short paragraph on the problem and what the project does about it. A question the reader already has makes a good opening.
5. Is this for you? (optional). Who should use it, and who should not.
6. Quick start (required for code). The fewest commands that show it working, in a code block, with what the reader should see.
7. How it works (optional). Enough for a user to trust the output, not a design document.
8. Known limits (required when it has any). What it does not do, stated near the top of the page rather than buried.
9. Documentation (optional). Links to the longer guides.
10. Contributing (required). Where to ask, whether PRs are welcome, and a link to `CONTRIBUTING.md`.
11. Credits (optional). The prior art and tools it builds on.
12. License (required, last). The SPDX ID and a link to `LICENSE`. Name any folder that carries a different license.

A documentation-only repository may leave out Quick start.

## Rules

- Say what the project does, never how it compares. No "first", "only", "best", "unique" or similar, and no naming another product to contrast with it. Naming a tool you build on is credit, and belongs in Credits.
- Every claim is true of the code today. A command in the README is run before the README ships.
- Write for a newcomer and an expert at once: plain words, short sentences, every term explained once.
- Badges are optional and go right after the title, with no heading. Use only badges that show a live fact (CI, version, license).
- Links inside the repository are relative, so they work in forks and clones.
- Every link works. Check relative links and heading anchors against the files, and open each outside link before the README ships.
- The README is public text. No private paths, personal data, internal tracker IDs or internal status.
- A table of contents is only for a README over about 100 lines.

## Sources

- Standard Readme specification (section order, the 120-character description, license last, no broken links): https://github.com/RichardLitt/standard-readme/blob/main/spec.md
- GitHub Docs, about READMEs (relative links, where GitHub looks for the file): https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/customizing-your-repository/about-readmes
- Make a README (the reader's questions a README should answer): https://www.makeareadme.com/
- Examples of the order in practice, from one maintainer's public repositories: a question-led opening and Known limits near the top ([purnell-maneuver](https://github.com/kphutt/purnell-maneuver)), and What it is, Quick start and a License section last ([gdmutant](https://github.com/kphutt/gdmutant)).
- Maintainer decisions: no superiority claims and no naming rival products (2026-07-25; an open-source tool in use may be named as a plain fact, 2026-11-11); all text is written as if public (2026-11-11). The status line was proposed for every skill README in this repository's own backlog (2026-11-10).
