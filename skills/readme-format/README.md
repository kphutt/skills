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

## Why each rule, and when to change it

A rule marked "our choice" rests on one maintainer's judgment and no measurement. Change it when your readers show you otherwise, unless its row says it is not expected to change.

| Rule | Why | Change it when |
|---|---|---|
| The order, and the first screen | On ordinary web pages, people spent 57% of their viewing time on the first screen ([Nielsen Norman Group, 2018](https://www.nngroup.com/articles/scrolling-and-attention/)). That study did not cover READMEs. What the project is and whether it works come first, so a reader can stop early. The exact sequence is our choice. | Your readers ask something else first, such as which systems it runs on. |
| The title is the repository's and package's name | A reader who arrives from a search or an install command can tell it is the right page. Standard Readme asks for the same, or for a note that says why the names differ. | The names differ. Then say so in What it is. |
| One line, under 120 characters, the same as the repository's description | Standard Readme sets both the number and the match, and gives no reason for the number. One short line can be reused wherever the project is listed, and two versions drift apart. | A place that lists the project cuts it shorter. |
| Status, until version 1.0 and until the project is usable | In version numbers that start with 0, [anything may change at any time](https://semver.org/#spec-item-4), so a reader needs to know what holds today. A [study of 393 READMEs](https://link.springer.com/article/10.1007/s10664-018-9660-3) found many leave out purpose and status. One line is our choice. | The project is past 1.0 and usable. If work on it has stopped, keep the line and say that. |
| What it is, in a short paragraph | The same study found a section on why the project exists in 26% of the files. Without it, a reader can't tell whether the project solves their problem. That it is required, and the template's two to four sentences, are our choice. | The problem needs more background. Link to a longer page. |
| Quick start, with the fewest commands and what the reader should see | Asked what they expect in a README, 20 software professionals named usage instructions most often (same study). The expected output tells the reader whether it worked. Standard Readme asks for a code block. Fewest commands is our choice. | There is no code to run. Standard Readme makes install and usage optional there too. |
| Known limits near the top | A reader should learn what it does not do before spending time on it. Our choice. | There are none you know of. Leave the section out. |
| Contributing is required | Standard Readme requires it: where to ask, and whether pull requests are welcome. The link leads to the details that don't fit here. | You take no pull requests. Keep the section and say so in one line. |
| License is required and last, by its SPDX ID | Standard Readme requires the section, puts it last, and takes the SPDX name or ID. A fixed place is quick to find, and an SPDX ID names one exact license. A folder under another license is named, because a reader would otherwise think the main one covers it. Standard Readme suggests the link to the license file. | The repository has no license yet. Standard Readme's word for that is `UNLICENSED`. |
| Is this for you?, How it works, Documentation and Credits are optional | Standard Readme says optional sections may be left out. An empty heading costs the reader time and tells them nothing. | Readers keep asking what the section would answer. Then write it. |
| How it works is not a design document | Someone deciding whether to use the project needs enough to trust it, not every choice behind it. Our choice. | The README is the project's only documentation. |
| No claims to be first, only or best, and no product named for contrast | Such a claim is hard to prove and can turn false without any change in your code. A tool you build on is a plain fact, so it goes in Credits. Our choice. [Make a README](https://www.makeareadme.com/) suggests listing what sets you apart from alternatives. | Readers keep asking how it differs. Answer with facts they can check. |
| Every claim is true today, and every command was run | A command that fails can be the first thing a reader sees the project do. Our choice. | Not expected to change. |
| Plain words, short sentences, each term explained once | A newcomer can follow it, and an expert loses little time. Our choice. | Every reader shares the terms. |
| Badges after the title, with no heading, showing live facts | Standard Readme sets the place. A badge that shows no live fact is decoration, which is our choice to leave out. | A registry or a sponsor requires a badge. |
| Relative links inside the repository | GitHub [recommends them](https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/customizing-your-repository/about-readmes), because absolute links may not work in clones. | The README is also shown somewhere that does not resolve them. |
| Every link works | Standard Readme rules out broken links. Opening each one before the README ships is how we check. | Not expected to change. |
| Nothing private | A repository can become public later, with its whole history. Our choice. | Not expected to change. |
| A table of contents only over about 100 lines | Standard Readme makes it optional under 100 lines and gives no reason for the number. GitHub also builds an outline from the headings of any Markdown file. | Readers use the file outside GitHub, or can't find a section. |

## Sources

- Standard Readme specification (section order, the 120-character description, license last, no broken links): https://github.com/RichardLitt/standard-readme/blob/main/spec.md
- GitHub Docs, about READMEs (relative links, where GitHub looks for the file): https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/customizing-your-repository/about-readmes
- Make a README (the reader's questions a README should answer): https://www.makeareadme.com/
- Categorizing the Content of GitHub README Files, Prana and others, 2018 (what 393 READMEs contain, and what 20 professionals expect): https://link.springer.com/article/10.1007/s10664-018-9660-3
- Nielsen Norman Group, Scrolling and Attention, 2018 (viewing time by screen): https://www.nngroup.com/articles/scrolling-and-attention/
- Semantic Versioning 2.0.0 (what a version below 1.0 means): https://semver.org/
- Examples of the order in practice, from one maintainer's public repositories: a question-led opening ([purnell-maneuver](https://github.com/kphutt/purnell-maneuver)), and What it is, Quick start and a License section last ([gdmutant](https://github.com/kphutt/gdmutant)).
- Maintainer decisions: no superiority claims and no naming rival products (2026-07-25; an open-source tool in use may be named as a plain fact, 2026-11-11); all text is written as if public (2026-11-11). The status line was proposed for every skill README in this repository's own backlog (2026-11-10).
