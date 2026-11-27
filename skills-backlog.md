# skills backlog

Open work for skills. Closed work is in [skills-archive.md](skills-archive.md). Facts git can't show are in [skills-notes.md](skills-notes.md).

This file starts as the [make-public](skills/make-public/README.md) kit's backlog, filled in for getting this repository ready to go public. The skill work in [all-skills-backlog.md](all-skills-backlog.md) moves in here as SK-9.

## Links

- Repo: https://github.com/kphutt/skills
- Board: this file
- Ask for work: [open an issue](https://github.com/kphutt/skills/issues/new/choose)

## How this file works

<!-- backlog-rules v2. -->

- One writer. Only the backlog step changes this file, the archive and the notes. It runs from `main` after merges, as its own small PR, one at a time. Feature PRs, contributor PRs included, never edit these three files.
- Closing. A PR names the item it finishes with a `Closes: SK-12` line in its body, or `Closes: none`. After merge, the backlog step moves the row to the archive with the PR, the commit and, once a release contains it, the version.
- IDs. Every item has a permanent ID that is never reused. The `SK-` prefix keeps GitHub from reading it as an issue or PR number. Only the backlog step assigns IDs, from `Next ID` below, and raises it in the same commit.
- Order. A row's position is its order. The next item is the top row of In progress, or else the top row of Ready to build.
- Sections are status. In progress: an open PR, draft allowed, carries the item's `Closes:` line. Blocked: waiting on something named in Next step, since the date in Since. Ready to build: defined, with a Done when. Needs definition: not yet ready to build.
- Work with no PR, such as a settings change, stays in Ready to build until the backlog step archives it. A settings row closes only after the setting is read back.
- Who. `agent`: any agent may pick it up. `maintainer`: it needs the maintainer, for example a secret, an account setting or a call on taste.
- Effort. S: under an hour. M: a few hours. L: a day or more. ?: not sized yet.
- Public. This file is public. It never holds an unfixed security issue, a private link, personal data or a local path. People appear only by @handle.
- Seeding. A backlog PR from `main` may add or re-plan many rows at once. It follows every other rule here.
- Asking for work. Open a GitHub issue. Accepted issues become rows that cite the issue number.

Next ID: SK-29

## In progress

| # | Item | Who | Effort | Description | Next step | Done when |
|---|---|---|---|---|---|---|
| SK-1 | Move the backlog into the repository | agent | M | The three files from the backlogs kit, with no private content, seeded from the make-public rows. | Review and merge the seeding PR | The three files exist, and `public_readiness.py` with every flag reports no finding in them |

## Blocked

| # | Item | Who | Effort | Description | Next step | Done when | Since |
|---|---|---|---|---|---|---|---|
| SK-7 | Remove employer names | maintainer | S | Put past and present employer names on the private terms file. Only the maintainer knows the full list. A scan with a draft list found none. | Waiting on: the maintainer adding every employer name to the terms file | `public_readiness.py --words FILE` reports no employer name, or every remaining finding is only in history and SK-15 accepts it | 2026-11-27 |
| SK-8 | Make the repository public, with its guards | maintainer | S | Visibility public, then on the same day: secret scanning and push protection on, fork PR workflows need approval. | Waiting on: every going-public row done, the v0.1 release ready, and the maintainer's go-ahead | Every going-public scan is run again on the day and is still clean, then the repo is public and each of the three settings reads back as set | 2026-11-27 |

## Ready to build

| # | Item | Who | Effort | Description | Next step | Done when |
|---|---|---|---|---|---|---|
| SK-2 | Check every commit before it lands | agent | S | Scan the staged changes and the commit message for secrets, private paths, personal addresses, tracker IDs and the private terms. The terms file's path comes from `PUBLIC_READINESS_WORDS`, and the gate refuses a commit while it is unset. | Add `.pre-commit-config.yaml` and the gate script | A commit adding a private path, a personal address or a test secret is refused, and so is a commit with `PUBLIC_READINESS_WORDS` unset |
| SK-3 | Write the README in the standard format | agent | S | There is no README yet. Title, one-line description, status, what it is, quick start, known limits, contributing, and MIT last, as the readme-format kit sets out. | Write the README | Every required section from the readme-format kit is present, in its order, and every command in it has been run |
| SK-4 | Name the license in the README | agent | S | `LICENSE` is MIT and `gh api repos/kphutt/skills/license --jq .license.spdx_id` prints `MIT`. Only the README's License section is missing. | Closes with SK-3 | The README's License section names `MIT` |
| SK-5 | Remove private tracker IDs | agent | S | A scan with real tracker prefixes found one: an example `Closes:` line in the backlogs kit README that borrows a real prefix. | Replace the example ID with a neutral one | `public_readiness.py --id-pattern REGEX` finds nothing in the files, and the history-only finding is listed in the notes as accepted |
| SK-6 | Remove personal data and private names | agent | M | A scan with a draft terms list found one: the backlogs kit's description names a hosted tracker product. Say "another tracker" instead. | Reword the description, then run the check | `public_readiness.py --words FILE` finds nothing in the files, and the history-only finding is listed in the notes as accepted |
| SK-9 | Move the rows of all-skills-backlog.md into this file | agent | M | Decision G. Map each row and decision to a row here, merge all-skills row 11 into SK-2, and leave a one-line pointer behind. Count rows read against rows written. | After PR #2 merges, run it as a backlog-step PR | all-skills-backlog.md points here, and every one of its open rows has a row here |
| SK-10 | Set up the repository page | agent | S | Today the description is empty, there are no topics, and the wiki and projects tab are on with nothing in them. | After SK-3, set them with `gh repo edit` | `gh repo view --json description,repositoryTopics,hasWikiEnabled,hasProjectsEnabled` shows the README's one-line description, a topic, and wiki and projects off |

## Needs definition

| # | Item | Who | Effort | Description | Next step | Done when |
|---|---|---|---|---|---|---|
| SK-16 | Write CONTRIBUTING.md | agent | S | The one command that runs every required check, how to propose work, and the `Closes:` line. | Write it once SK-2 names the check command | CONTRIBUTING names the check command, says to open an issue first, and shows the `Closes:` format |
| SK-17 | Run CI on GitHub | agent | M | The same commands as the local checks. `pull_request` trigger, read-only token, SHA-pinned actions, full-history secret scan. A private repo runs its checks locally, so this lands with the switch. | Add the workflow in the switch PR | A test PR runs every check, and the workflow file passes a workflow linter (for example zizmor) |
| SK-18 | Require the CI checks before merge | maintainer | S | Needs CI, with a first run already reported. A required check that never reports blocks every PR. | Waiting on: the first CI run | `gh api repos/kphutt/skills/branches/main/protection --jq .required_status_checks.contexts` lists the CI check names |
| SK-19 | Add dependency updates | agent | S | The only ecosystem will be GitHub Actions, once CI exists. The Python code uses the standard library only. 7-day cooldown. | Add `.github/dependabot.yml` with CI | Every ecosystem in the repo has an entry with `cooldown: default-days: 7` |
| SK-20 | Add SECURITY.md and turn on private vulnerability reporting | maintainer | S | Reports go to private reporting, never a public issue. Say which versions are supported. | Write the file, then change the setting after the switch | The Security tab offers "Report a vulnerability" to a signed-in user who is not the owner |
| SK-21 | Add issue forms and a PR template | agent | S | A bug form, a request form, a `config.yml` that points to SECURITY.md, and a PR template with the `Closes:` line. | Write the files | The new-issue page lists both forms, and a new PR starts from the template |
| SK-22 | Add a code of conduct | maintainer | S | A standard text and a contact the maintainer is willing to publish. | Pick the contact | `CODE_OF_CONDUCT.md` exists with a working contact, or a decision record says why not |
| SK-23 | Complete the community profile | agent | S | Needs the community files above. | Fill the gaps the profile lists, after the switch | `gh api repos/kphutt/skills/community/profile --jq .health_percentage` prints 100 |
| SK-24 | Write release notes | agent | S | One short line per change with its PR link, as the release-notes kit sets out. | At the v0.1.0 tag | Each tag has a release with notes in that format |
| SK-25 | Keep a CHANGELOG | agent | S | One entry per tag, in the release-notes kit's format. | At the v0.1.0 tag | Each tag has a CHANGELOG entry in that format |
| SK-26 | Adopt the review and comment norms | agent | S | Review comments, replies and PR text follow the comments kit. | Link the kit from CONTRIBUTING | The link exists |
| SK-27 | Reply to outside contributors within 48 hours, and credit them | maintainer | S | A first human reply, a closing reply that says what happened, and a `thanks @handle` in the release that ships their PR. | Set up a way to hear about waiting items | No outside issue or PR older than 48 hours is waiting on a first reply, and every merged outside PR is credited |
| SK-28 | Keep a way in for new contributors | maintainer | S | An open `good first issue`, or a CONTRIBUTING line that says issues are the best way to help for now. | Label one issue, or write the line | One open issue has the label, or CONTRIBUTING says why there is none |
