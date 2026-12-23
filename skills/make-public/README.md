# make-public

Kind: playbook

Take a repository from private to public, built from standalone components. Each component can be picked up or skipped, in any combination. A component never assumes another is in place unless its Needs line says so.

## Why the going-public set is strict

Changing a repository to public publishes its whole history, not just today's files. That covers every commit and its author address, every branch and tag, every pull request and issue with its comments, releases, and the logs and artifacts of past workflow runs. GitHub's page on changing visibility says anyone can then fork the repository, and that "Actions history and logs will be visible to everyone" ([docs](https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/managing-repository-settings/setting-repository-visibility)). Downloading a run's artifacts takes only read access ([docs](https://docs.github.com/en/actions/how-tos/manage-workflow-runs/download-workflow-artifacts)). Once someone has a clone or a fork, a later fix does not reach their copy.

A normal clone does not hold every ref. GitHub keeps the latest commits of each pull request under `refs/pull/`, and they stay readable there after a squash merge or a deleted branch. Fetch them before any scan, and `--all` then covers them:

```sh
git fetch origin '+refs/pull/*/head:refs/remotes/pull/*'
```

Two gaps stay. The first: a commit that a force-push or a history rewrite replaced is on no ref, so no scan finds it, but GitHub can still show it to anyone who has its SHA. If you know of such a commit and its content cannot be made harmless, see [History decision](#history-decision).

The second: the readiness script does not read text that someone added while resolving a merge conflict. Read that text yourself with `git log --all --remerge-diff --merges -p`, which needs git 2.35 or newer. The secret scan reads it only with `--remerge-diff` in its `--log-opts`. If your git is too old to know that flag, gitleaks prints an error and "0 commits scanned" but still exits 0, so check that count.

So every scan in the going-public set runs over all of history and all refs, and the Visibility switch waits for the maintainer's explicit go-ahead.

## Components

Every component has the same fields:

- Needs: other components it depends on. Real dependencies only. "none" means it stands alone.
- Adds: the files or settings it creates.
- Check: a command or criterion that shows it is in place. Any tool can run it. A Claude skill is named only as one way to run it.
- When to use it: a plain trigger.

There are 26 components.

### README

A project README in the standard format.

- Needs: none.
- Adds: `README.md` at the root.
- Check: It follows [readme-format](../readme-format/README.md): title, one-line description, what it is, quick start, limits, license last.
- When to use it: Always. Anyone who lands on the repo reads this first.

### LICENSE

A license chosen on purpose, so others may legally reuse the work.

- Needs: none.
- Adds: `LICENSE` at the root, a License section in the README, and a decision record that says why. The choice is still open (MIT or Apache-2.0); this kit does not pick one. See [Choosing the license](#choosing-the-license).
- Check: `gh api repos/OWNER/REPO/license --jq .license.spdx_id` prints the chosen SPDX ID, and the README's License section (if there is a README) names the same ID.
- When to use it: The repo is public or about to be. Without a license nobody may reuse the code.

### Full-history secret scan

Proof that no secret was ever committed, on any ref.

- Needs: none.
- Adds: Nothing in the repo. It is a run. A secret found is revoked and replaced, not just deleted.
- Check: `gitleaks git --log-opts="--all --remerge-diff" .` exits 0 and its count of commits scanned is not 0 (any scanner that covers every commit on every ref, and text added while resolving a merge conflict, will do), or every finding left is in history only and a decision record by the maintainer names its commits and confirms that its secret was revoked.
- When to use it: Before any visibility change, and again on a schedule if the repo is public.

### Personal email scrub

No personal address in commit metadata.

- Needs: none.
- Adds: Nothing in the repo. Fixing a finding on a branch or tag means a history rewrite, which is only possible before the switch. A rewrite does not fix one in a pull request's commits: see [History decision](#history-decision). A `.mailmap` file does not help: GitHub's pages still show the original address.
- Check: `python scripts/public_readiness.py` reports `[personal email scrub] clean`, or a decision record by the maintainer accepts each listed address, naming it by a commit that carries it and not writing it out. Each author and committer address is a GitHub noreply address or one you chose to publish.
- When to use it: Before any visibility change. This check has failed most often on past switches.

### Personal data scrub

No personal data and no private people's names in files, commit messages or any ref.

- Needs: none.
- Adds: A private terms file kept outside the repository (`--words FILE`). People appear only by their public handle.
- Check: `python scripts/public_readiness.py --words FILE` reports `[personal data and employer-name scrub] clean`, or every finding left is in history only and a decision record by the maintainer names its commits and says why it is acceptable.
- When to use it: Before any visibility change.

### Employer-name scrub

No employer names (past or present) except in places the maintainer chose.

- Needs: none.
- Adds: Employer names go on the same private terms file as the personal data scrub. The file lives outside the repository.
- Check: `python scripts/public_readiness.py --words FILE` reports `[personal data and employer-name scrub] clean` with the employer names on the list, or every finding left is in history only or in a place the maintainer chose, and a decision record by the maintainer names its commits and says why it is acceptable.
- When to use it: Before any visibility change. Describe the work, not where it was done.

### Private path scrub

No private local paths such as `C:\Users\<user>\` or `/home/<user>/`.

- Needs: none.
- Adds: Nothing in the repo. Findings are fixed in files, and in history if the history decision chose a rewrite.
- Check: `python scripts/public_readiness.py` reports `[private path scrub] clean`, or every finding left is in history only and a decision record by the maintainer names its commits and says why it is acceptable.
- When to use it: Before any visibility change.

### Tracker ID scrub

No private tracker links or IDs. Text that cites a private ticket gets the fact written out instead.

- Needs: none.
- Adds: Nothing in the repo. You pass the tracker's ID pattern with `--id-pattern`.
- Check: `python scripts/public_readiness.py --id-pattern REGEX` reports `[tracker ID scrub] clean`, or every finding left is in history only and a decision record by the maintainer names its commits and says why it is acceptable.
- When to use it: Before any visibility change, if a private tracker was ever used.

### PR and issue text review

Pull requests, issues, comments and releases are safe to publish.

- Needs: none.
- Adds: Nothing in the repo. Edit or delete text that fails. Read release notes and any wiki pages yourself. Past workflow runs go public with their logs and artifacts: read them, or delete the runs.
- Check: `python scripts/public_readiness.py --github OWNER/REPO` reports `[PR and issue text review] clean`, and the release notes, the wiki and the logs and artifacts of every remaining workflow run have been read.
- When to use it: Before any visibility change. The switch publishes all of this text.

### History decision

A recorded choice: keep history as it is, rewrite it, or start a new repository with fresh history.

- Needs: none.
- Adds: A decision record that states the choice and why. The record names a finding that stays by its commits, not by its text, since the record may be published too. Only the maintainer accepts a finding, and one in today's files is fixed, not accepted. The exception is an employer name in a place the maintainer chose. Rewriting is only possible before the switch. A rewrite replaces commits on branches and tags, but GitHub can still show the old ones to anyone who has their SHA. It does not reach the commits GitHub keeps for pull requests, because `refs/pull/` is read-only. If a finding in either place cannot be made harmless, for example by replacing a leaked key, choose a new repository or ask GitHub Support to remove the commits. Support does that only for sensitive data it agrees cannot be fixed another way ([docs](https://docs.github.com/en/authentication/keeping-your-account-and-data-secure/removing-sensitive-data-from-a-repository)). A rewrite does change your local copies of those commits, so a scan right after it can say clean while GitHub still holds the finding. Run the fetch from [the top of this page](#why-the-going-public-set-is-strict) again before you scan. `git filter-repo` also removes the `origin` remote, so add it back first.
- Before accepting: Read every commit that holds the finding. The readiness script shows only the first one and counts the rest as `(+N more)`. These two commands list them all, from file changes and from commit messages. The first needs git 2.35 or newer for `--remerge-diff`, which adds text typed while resolving a merge conflict. `TERM` is a regular expression, so put a backslash before special characters. For an address in commit metadata, use `git log --no-mailmap --all -i -E --author='TERM' --oneline`, then the same with `--committer`. Without `--no-mailmap`, a `.mailmap` file in the repo can hide the address.

  ```sh
  git log --all -i --remerge-diff -s -G'TERM' --oneline
  git log --all -i -E --grep='TERM' --oneline
  ```

- Check: The decision record exists and names one of the three options.
- When to use it: Before any visibility change, once the scans have shown what history holds.

### Visibility switch

The flip to public, with its guards on the same day.

- Needs: the going-public set below, all done, and the maintainer's explicit go-ahead.
- Adds: Visibility public, secret scanning and push protection on, fork pull request workflows set to need approval.
- Check: The repo is public and each of the three settings reads back as set. Read each one after changing it.
- When to use it: Only when the maintainer says go. This kit never flips visibility itself.

### CONTRIBUTING

How to work on the project.

- Needs: none.
- Adds: `CONTRIBUTING.md`: the one command that runs every required check locally, how to propose work (open an issue first), and how a PR names what it finishes (`Closes:`, see [backlogs](../backlogs/README.md)).
- Check: The file names a check command that runs, says to open an issue first, and shows the `Closes:` format.
- When to use it: The repo takes outside contributors.

### CI

The same checks as the local ones, run on GitHub.

- Needs: none.
- Adds: A workflow that triggers on `pull_request` (never `pull_request_target`), sets `permissions: contents: read`, pins actions to a commit SHA, and includes the full-history secret scan.
- Check: A test PR runs every check, and the workflow file passes a workflow linter (for example zizmor).
- When to use it: The repo is public (Actions is free there), or a merge publishes a package or deploys.

### Dependabot

Automatic dependency update PRs.

- Needs: none.
- Adds: `.github/dependabot.yml` with an entry for every ecosystem in the repo, GitHub Actions included, each with a 7-day cooldown.
- Check: Every ecosystem in the repo has an entry with `cooldown: default-days: 7`.
- When to use it: The repo has any dependencies, including its own workflows.

### SECURITY.md

A private way to report a vulnerability.

- Needs: none.
- Adds: `SECURITY.md` that sends reports to GitHub's private vulnerability reporting, never a public issue, and says which versions are supported. The private reporting setting turned on.
- Check: The Security tab offers "Report a vulnerability" to a signed-in user who is not the owner.
- When to use it: The repo is public, or runs code other people depend on.

### Issue and PR templates

Forms that tell newcomers what to send.

- Needs: none.
- Adds: `.github/ISSUE_TEMPLATE/` with a bug form, a request form and a `config.yml` that points security reports to `SECURITY.md` (drop that link if the repo has no SECURITY.md). A PR template with the `Closes:` line.
- Check: The new-issue page lists both forms, and a new PR starts from the template.
- When to use it: The repo takes outside issues or PRs.

### Code of conduct

A standard behavior policy with a contact.

- Needs: none.
- Adds: `CODE_OF_CONDUCT.md` using a standard text, such as the [Contributor Covenant](https://www.contributor-covenant.org/), with a contact the maintainer is willing to publish.
- Check: The file exists with a working contact, or a decision record says why not.
- When to use it: The project invites contributors.

### Backlog

Public work tracking in three Markdown files.

- Needs: none.
- Adds: The three backlog files from [backlogs](../backlogs/README.md), holding no private content.
- Check: The three files exist, and `python scripts/public_readiness.py` is clean on them.
- When to use it: The repo tracks its work in the open.

### Required status checks

Branch protection that blocks a merge until named checks pass.

- Needs: CI, with at least one run already reported.
- Adds: A branch protection rule that requires the CI checks. Set it in the same change as the workflow, after a first run has reported: a required check that never reports blocks every PR.
- Check: `gh api repos/OWNER/REPO/branches/main/protection --jq .required_status_checks.contexts` lists the CI check names.
- When to use it: A merge publishes a package or deploys, or you want no merge without a green run.

### Community profile

GitHub's score for the community files a public repo has.

- Needs: README, LICENSE, CONTRIBUTING, Code of conduct, SECURITY.md, Issue and PR templates (the score counts exactly these files).
- Adds: Nothing new. It shows the gaps in the files above.
- Check: `gh api repos/OWNER/REPO/community/profile --jq .health_percentage` prints 100.
- When to use it: You want GitHub to show the repo as complete.

### Releases

A tagged release with notes for each version.

- Needs: none.
- Adds: A release per tag, with notes in the [release-notes](../release-notes/README.md) format: one short line per change with its PR link.
- Check: Each tag has a release with notes in that format (one way to run it: the `release-notes` skill).
- When to use it: A merge publishes a package, or users need to know what changed.

### CHANGELOG

A file that lists changes by version.

- Needs: none.
- Adds: `CHANGELOG.md` in the [release-notes](../release-notes/README.md) format.
- Check: Each tag has a CHANGELOG entry in that format.
- When to use it: Users read changes in the repo, not only on the releases page.

### Comment norms

Review comments, replies and PR text that a contributor can act on.

- Needs: none.
- Adds: A link to [comments](../comments/README.md) from CONTRIBUTING if the repo has one, or from the README if not.
- Check: The next review comment follows the norms (one way to check: the `ship-text` skill).
- When to use it: Anyone but the maintainer reviews or replies in the repo.

### First reply within 48 hours

Outside contributors hear back fast.

- Needs: none.
- Adds: A routine for hearing about waiting items. A first human reply to every issue or PR from someone outside the project, and a closing reply that says what happened.
- Check: No outside issue or PR older than 48 hours is waiting on a first reply.
- When to use it: The repo takes outside issues or PRs.

### Contributor credit

Every merged outside PR is credited by @handle.

- Needs: Releases (the credit goes in the release that ships the PR).
- Adds: A `thanks @handle` credit in the release notes.
- Check: Every outside PR merged since the last tag appears with a credit.
- When to use it: The repo takes outside PRs and cuts releases.

### Good first issues

A way in for new contributors.

- Needs: none.
- Adds: One open issue labelled `good first issue`, or a line in CONTRIBUTING that says issues are the best way to help for now.
- Check: One open issue has the label, or the CONTRIBUTING line exists.
- When to use it: The repo invites code.

## The going-public set

Before the Visibility switch, a repo needs these components:

- README
- LICENSE
- Full-history secret scan
- Personal email scrub
- Personal data scrub
- Employer-name scrub
- Private path scrub
- Tracker ID scrub
- PR and issue text review
- History decision

Then the Visibility switch, which needs all of them and the maintainer's go-ahead.

A finding from a scrub is fixed in the files, and in history too where the History decision chose a rewrite. One that stays in history goes in the decision record.

[`scripts/public_readiness.py`](scripts/public_readiness.py) runs the Personal email scrub, Personal data scrub, Employer-name scrub, Private path scrub, Tracker ID scrub and PR and issue text review in one pass. It exits 0 when clean, 1 on a finding, and 2 when a check could not run or was not requested, so a skipped check never reads as a pass. It does not do the Full-history secret scan. Skip vendored third-party files with `--exclude-path`.

## Example recipes

These are examples. Anyone can compose their own list from the catalog. A recipe is just a list of component names.

- Going public, bare: the going-public set, then the Visibility switch.
- Taking outside contributors: CONTRIBUTING, Issue and PR templates, Code of conduct, SECURITY.md, Comment norms, First reply within 48 hours, Contributor credit, Good first issues, Community profile.
- Shipping a package: CI, Required status checks, Dependabot, Releases, CHANGELOG, SECURITY.md.
- Working in the open: Backlog, Comment norms.

[assets/make-public-backlog.md](assets/make-public-backlog.md) holds every component as backlog rows, ready to copy.

## Choosing the license

- The choice is still open. The candidates are MIT and Apache-2.0. This kit does not pick one.
- Pick it on purpose and record why, in a decision record, before the switch.
- Use the project's default license unless the ecosystem norm or a dependency says otherwise. Examples of a norm: Rust crates are usually dual-licensed `MIT OR Apache-2.0` ([Rust API guidelines](https://rust-lang.github.io/api-guidelines/necessities.html#crate-and-its-dependencies-have-a-permissive-license-c-permissive)), and a plugin linked into a GPL program must be GPL-compatible ([GPL FAQ](https://www.gnu.org/licenses/gpl-faq.html#GPLPlugins)).
- Prose and code may differ, for example a content license such as CC BY 4.0 for a site's writing.
- Vendored third-party files keep their own license.

## What earlier switches showed

Examples from one maintainer's public repositories:

- A site went public with no license, so nothing in it could legally be reused. The license came later ([kphutt.github.io #38](https://github.com/kphutt/kphutt.github.io/pull/38)).
- Three manual sweeps each missed a leak. A test that matches the leak pattern found all three.
- `.mailmap` does not change the address GitHub shows, so a personal address in the commits of a branch or tag can only be removed by a history rewrite before the switch. A rewrite does not reach a pull request's commits, and GitHub can still show a replaced commit to anyone who has its SHA.
- Files that ship in a package go public twice: once on GitHub and once on the package index.

## Sources

- GitHub Docs, setting repository visibility: https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/managing-repository-settings/setting-repository-visibility
- GitHub Docs, pull request commits and the read-only `refs/pull/`: https://docs.github.com/en/authentication/keeping-your-account-and-data-secure/removing-sensitive-data-from-a-repository
- GitHub Docs, private vulnerability reporting: https://docs.github.com/en/code-security/security-advisories/working-with-repository-security-advisories/configuring-private-vulnerability-reporting-for-a-repository
- GitHub Docs, community profiles: https://docs.github.com/en/communities/setting-up-your-project-for-healthy-contributions/about-community-profiles-for-public-repositories
- GitHub Docs, approving workflow runs from forks: https://docs.github.com/en/actions/how-tos/manage-workflow-runs/approve-runs-from-forks
- GitHub Docs, keeping your email address private: https://docs.github.com/en/account-and-profile/setting-up-and-managing-your-personal-account-on-github/managing-email-preferences/setting-your-commit-email-address
- CHAOSS, time to first response (First reply within 48 hours): https://chaoss.community/kb/metric-time-to-first-response/
- gitleaks, full-history scan (Full-history secret scan): https://github.com/gitleaks/gitleaks
- Maintainer decisions: all text is written as if public (2026-11-11); no employer names outside named places (2026-11-14); a 7-day release-age delay on every dependency update; a public repo runs its checks on GitHub and locally, with the same commands; outside contributors get a first reply within 48 hours and credit in the release (2026-11-10).
