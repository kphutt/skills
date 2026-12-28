# make-public

Kind: playbook

Take a repository from private to public, built from standalone components. Each component can be picked up or skipped, in any combination. A component never assumes another is in place unless its Needs line says so.

## Why the going-public set is strict

Changing a repository to public publishes its whole history, not just today's files. That covers every commit and its author address, every branch and tag, every pull request and issue with its comments, releases, and the logs of past workflow runs. GitHub's page on changing visibility says anyone can then fork the repository, and that "Actions history and logs will be visible to everyone" ([docs](https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/managing-repository-settings/setting-repository-visibility)). Once someone has a clone or a fork, a later fix does not reach their copy.

The scans in the going-public set go back through the commits on every ref in your clone. Each one reads this much:

- `gitleaks git --log-opts="--all" .` reads the lines that ordinary commits (not merge commits) add to text files, except in files on the skip list in [its default config](https://github.com/gitleaks/gitleaks/blob/v8.30.1/config/gitleaks.toml), such as images and lock files. It also skips files that `.gitattributes` marks `-diff`, and lines that hold `gitleaks:allow`. It does not read commit or tag messages, so the [Full-history secret scan](#full-history-secret-scan) has a second command for them.
- `scripts/public_readiness.py` reads the lines that commits add to files, including lines typed while merging. It also reads commit messages, file names, branch and tag names, tag messages, and the names and addresses of the people who made the commits and tags. Its last lines say what it read in that run. With `--github`, it also reads the titles, bodies and conversation comments of pull requests and issues, the summary text of each review, the branch name of each pull request, and review comments on lines with the file name and code GitHub shows above them. It says whether your clone holds the last commit of each pull request.

A clean result covers only that. A person looks at everything else the switch publishes, and the Visibility switch waits for the maintainer's explicit go-ahead.

## Components

Every component has the same fields:

- Needs: other components it depends on. Real dependencies only. It names GitHub if a step uses a GitHub file, setting, page or API, so that step won't work as written on another host. "none" means it stands alone.
- Adds: the files or settings it creates.
- Check: a command or criterion that shows it is in place. Any tool can run it. A skill is named only as one way to run it. On a Mac or a Linux system with no `python` command, use `python3` instead.
- When to use it: a plain trigger.

There are 29 components.

### README

A project README in the standard format.

- Needs: none.
- Adds: `README.md` at the root.
- Check: It has the parts that [readme-format](../readme-format/README.md) requires, with the license last.
- When to use it: Always. Anyone who lands on the repo reads this first.

### LICENSE

A license chosen on purpose, so others may legally reuse the work.

- Needs: GitHub, for the check only.
- Adds: `LICENSE` at the root, a License section in the README if there is one, and a decision record that says why. Pick a license, such as MIT or Apache-2.0. See [Choosing the license](#choosing-the-license).
- Check: `gh api repos/OWNER/REPO/license --jq .license.spdx_id` prints the chosen SPDX ID (for a dual license, one of the two), and the README's License section (if there is a README) names the same ID.
- When to use it: The repo is public or about to be. Without a license nobody may reuse the code.

### Pull request commits in your clone

The commits GitHub keeps for each pull request, fetched so the scans can read them. A normal clone holds only branches and tags. GitHub still shows a pull request's commits after its branch is deleted.

- Needs: GitHub.
- Adds: Nothing in the repo. It adds refs to your clone: `git fetch origin "+refs/pull/*/head:refs/remotes/origin/pull/*"`. In a clone of a fork, put the main repo's address in place of the first `origin`.
- Check: `python scripts/public_readiness.py --github OWNER/REPO` reports `[pull request commits] in this clone`.
- When to use it: Before the scans below, in the same clone. Fetch again if a pull request changed since, and after a history rewrite, which changes your copies of these commits but not GitHub's.

### Full-history secret scan

A search for secrets in the lines that ordinary commits add to the text files `gitleaks` reads, and in every commit and tag message, on every ref in your clone. It misses the message of a tag that only another tag points to.

```sh
gitleaks git --log-opts="--all" .
(set -o pipefail; (git log --all --format='%H%n%B' && git for-each-ref refs/tags --format='%(refname)%0a%(contents)') | gitleaks stdin)
```

On Windows, run both in Git Bash. In the second one, `pipefail` makes a `git` error fail the scan too. Neither one reliably notices a damaged clone, so run `git fsck` first, which must exit 0. It also fails on an old commit with a malformed header, which is not damage. If errors like that are all it prints, name each one and run it again, as in `git -c fsck.missingSpaceBeforeEmail=ignore fsck`.

To see which message holds a secret, save the text to a file outside the repo and run `gitleaks stdin --redact -f json -r - < FILE`. Each finding's `StartLine` is its line in that file, and the commit hash or tag name is on a line above it.

- Needs: none.
- Adds: Nothing in the repo. It is a run. A secret found is revoked and replaced, not just deleted.
- Check: `git fsck` and both commands exit 0 (another scanner will do if it reads at least as much).
- When to use it: Before any visibility change, and again on a schedule if the repo is public.

### Personal email scrub

No personal address in commit metadata.

- Needs: none.
- Adds: Nothing in the repo. Fixing a finding in a commit on a branch or tag means a history rewrite, which is only possible before the switch. For an annotated tag, make the tag again. A `.mailmap` file does not help: GitHub's pages still show the original address.
- Check: `python scripts/public_readiness.py` reports `[personal email scrub] clean`. Each address of an author, a committer or a person who made a tag is a GitHub noreply address or one you chose to publish. The same goes for each address in angle brackets in a commit or tag message, such as `Co-authored-by: Ana <ana@a.example>`, except a `noreply@`, `no-reply@` or `git@` address and GitHub's `support@github.com`. An address there without the brackets, or with `mailto:`, a slash or a space inside them, isn't read, so look for those yourself. Name each address you chose with `--allow-email`, for example `--allow-email me@example.com`, and repeat the flag for several.
- When to use it: Before any visibility change. This check has failed most often on past switches.

### Personal data scrub

No personal data and no private people's names in files, commit messages or any ref.

In the terms file, a plain name matches in any case, but not inside a longer word: `Acme` finds `acme` and not `Acmeville`. Between its words, spaces, hyphens and underscores count as the same, so `Acme Boats` also finds `acme-boats`. A line that starts with `re:` is a Python regular expression, where capitals count unless you say otherwise. A line that starts with `#` is a comment.

- Needs: none.
- Adds: A private terms file kept outside the repository (`--words FILE`). It is a UTF-8 text file with one name on each line. People appear only by their public handle.
- Check: `python scripts/public_readiness.py --words FILE` reports `[personal data and employer-name scrub] clean`. If some findings will stay, see [when that scrub is done](#the-going-public-set).
- When to use it: Before any visibility change.

### Employer-name scrub

No employer names (past or present) except in places the maintainer chose.

- Needs: none.
- Adds: Employer names go on the same private terms file as the personal data scrub. The file lives outside the repository.
- Check: `python scripts/public_readiness.py --words FILE` reports `[personal data and employer-name scrub] clean` with the employer names on the list. If some findings will stay, see [when that scrub is done](#the-going-public-set).
- When to use it: Before any visibility change. Describe the work, not where it was done.

### Private path scrub

No private local paths such as `C:\Users\<user>\` or `/home/<user>/`.

- Needs: none.
- Adds: Nothing in the repo. Findings are fixed in files, and in history if the history decision chose a rewrite.
- Check: `python scripts/public_readiness.py` reports `[private path scrub] clean`. A folder named `home` or `Users` in your own source tree looks like a home folder when it has a folder inside it, and so does a page address that starts with `/home/` or `/Users/`. Name each path like that with `--allow-path`, as the finding prints it but without the quotes, and repeat the flag for several. If some findings will stay, see [when that scrub is done](#the-going-public-set).
- When to use it: Before any visibility change.

### Tracker ID scrub

No private tracker links or IDs. Text that cites a private ticket gets the fact written out instead.

- Needs: none.
- Adds: Nothing in the repo. You pass the letters before the hyphen in the tracker's IDs, such as `--id-prefix ABC` for `ABC-12`, once for each tracker or team. It finds `abc-12` too. For an ID of another shape, pass a regular expression with `--id-pattern`.
- Check: `python scripts/public_readiness.py --id-prefix PREFIX` reports `[tracker ID scrub] clean`. If some findings will stay, see [when that scrub is done](#the-going-public-set).
- When to use it: Before any visibility change, if a private tracker was ever used.

### PR and issue text review

Pull requests, issues, comments and releases are safe to publish.

The scan looks for private paths in this text every time. It looks for names only if you pass `--words`. It looks for tracker IDs only if you pass `--id-prefix` or `--id-pattern`, or put a `re:` line for them in the `--words` file. Without them it can say `clean` with a private name still in the text.

It reads the text as it is now. GitHub also keeps older versions of a description or a comment you edited, and [anyone who can read the repository can see them](https://docs.github.com/en/communities/moderating-comments-and-conversations/tracking-changes-in-a-comment). After you edit something out, click "edited" at the top of the text, pick the change that added it, then choose Options and "Delete revision from history". You can do that for your own text, and for anyone's if you have write access. A changed title stays too: the page keeps a "changed the title" line with the old one. The scan doesn't read those lines, so read them yourself.

- Needs: GitHub.
- Adds: Nothing in the repo. Edit or delete text that fails. Read release notes and any wiki pages yourself. Past workflow runs go public with their logs and artifacts: read them, or [delete the runs](https://docs.github.com/en/actions/how-tos/manage-workflow-runs/delete-a-workflow-run).
- Check: `python scripts/public_readiness.py --github OWNER/REPO`, with the names and tracker options above, reports `[PR and issue text review] clean`. Also, someone has read the release notes, the wiki, and the logs and artifacts of every run that is left. If some findings will stay, see [when that review is done](#the-going-public-set).
- When to use it: Before any visibility change. The switch publishes all of this text.

### History decision

A recorded choice: keep history as it is, rewrite it, or start a new repository with fresh history.

- Needs: none.
- Adds: A decision record that states the choice and why. Rewriting is only possible before the switch. A rewrite does not change the commits GitHub keeps for pull requests, because their refs are [read-only](https://docs.github.com/en/authentication/keeping-your-account-and-data-secure/removing-sensitive-data-from-a-repository). If one of those holds something you can't make harmless, such as by replacing a leaked key, choose a new repository.
- Check: The decision record exists and names one of the three options.
- When to use it: Before any visibility change, once the scans have shown what history holds.

### Visibility switch

The flip to public, with its guards on the same day.

- Needs: GitHub, the going-public set below (all done), and the maintainer's explicit go-ahead.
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

- Needs: GitHub.
- Adds: A workflow that triggers on `pull_request` (never `pull_request_target`), sets `permissions: contents: read`, pins actions to a commit SHA, and includes the full-history secret scan.
- Check: A test PR runs every check, and the workflow file passes a workflow linter (for example zizmor).
- When to use it: The repo is public (Actions is free there), or a merge publishes a package or deploys.

### Commit gate

A check on each commit you make, to help keep out the private text that the scrubs removed.

[`scripts/commit_gate.py`](scripts/commit_gate.py) reads what a commit adds, its file names, its message, and its author and committer. It refuses a home folder path (not `/home/runner/`, which GitHub's build machines use), a name on your private terms file, and an author or committer whose address is not a GitHub noreply address. It has no option to allow another address, even one you chose to publish, so set git to your noreply address first. It also refuses most files that aren't text, such as images, and a file kept in Git LFS. The maintainer looks at such a file, or one where a listed name may stay, then commits it alone. With pre-commit, that is `SKIP=commit-gate git commit`, and a merge that brings the file in needs the same `SKIP`. The message and both addresses are still checked. It doesn't look for email addresses in files or messages. It never prints the text it matched. To make it refuse your tracker's IDs too, add a line to the terms file with `re:` and the pattern, such as `re:(?i)(?<![^\W_])ABC-\d+` for `ABC-12`.

- Needs: none.
- Adds: A copy of `commit_gate.py` in the repo, and git hooks that run it. If the copy is in `scripts/` and you use [pre-commit](https://pre-commit.com/), put this in `.pre-commit-config.yaml` at the root. Each person installs pre-commit 3.2 or later, then runs `pre-commit install` once in their clone.

  ```yaml
  default_install_hook_types: [pre-commit, pre-merge-commit, commit-msg]
  repos:
    - repo: local
      hooks:
        - id: commit-gate
          name: commit gate (staged changes)
          entry: python scripts/commit_gate.py staged
          language: python
          pass_filenames: false
          always_run: true
          verbose: true
          stages: [pre-commit, pre-merge-commit]
        - id: commit-gate-message
          name: commit gate (commit message)
          entry: python scripts/commit_gate.py message
          language: python
          verbose: true
          stages: [commit-msg]
  ```

  To check your private names too, set the environment variable `PUBLIC_READINESS_WORDS` to the path of the terms file you pass to `--words`. Without it, the gate says those names were not checked and runs the rest.
- Check: Put a made-up home folder path in a file (`/home/`, then a name you make up, then a slash) and try to commit it. Git refuses the commit.
- When to use it: Before the first scrub, or as soon as you can. It does not look for secrets, so run a secret scanner beside it. It does not see a commit made on GitHub's website, in a clone without the hooks, or by `git revert`, `git rebase`, `git cherry-pick` or `git am`. A revert of a scrub puts the private text back.

### Dependabot

Automatic dependency update PRs.

- Needs: GitHub.
- Adds: `.github/dependabot.yml` with an entry for every ecosystem in the repo, GitHub Actions included, each with a 7-day cooldown.
- Check: Every ecosystem in the repo has an entry with `cooldown: default-days: 7`.
- When to use it: The repo has any dependencies, including its own workflows.

### SECURITY.md

A private way to report a vulnerability.

- Needs: GitHub.
- Adds: `SECURITY.md` that sends reports to GitHub's private vulnerability reporting, never a public issue, and says which versions are supported. The private reporting setting turned on.
- Check: The Security tab offers "Report a vulnerability" to a signed-in user who is not the owner.
- When to use it: The repo is public, or runs code other people depend on.

### Issue and PR templates

Forms that tell newcomers what to send.

- Needs: GitHub.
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
- Check: The three files exist, and `python scripts/public_readiness.py` reports no finding in them.
- When to use it: The repo tracks its work in the open.

### Required status checks

Branch protection that blocks a merge until named checks pass.

- Needs: GitHub, and CI with at least one run already reported.
- Adds: A branch protection rule that requires the CI checks. Set it in the same change as the workflow, after a first run has reported: a required check that never reports blocks every PR.
- Check: `gh api repos/OWNER/REPO/branches/main/protection --jq .required_status_checks.contexts` lists the CI check names.
- When to use it: A merge publishes a package or deploys, or you want no merge without a green run.

### Community profile

GitHub's score for the community files a public repo has.

- Needs: GitHub, README, LICENSE, CONTRIBUTING, Code of conduct, SECURITY.md, Issue and PR templates (the score counts these files and the repository's description).
- Adds: Nothing new. It shows the gaps in the files above.
- Check: `gh api repos/OWNER/REPO/community/profile --jq .health_percentage` prints 100.
- When to use it: You want GitHub to show the repo as complete.

### Repository page

The short description and topics people see at the top of the page and in search results.

- Needs: GitHub.
- Adds: A one-line description, a few topics and, if there is one, the website link: `gh repo edit OWNER/REPO --description "TEXT" --add-topic TOPIC --homepage URL`. The README's one-line description will often do for the text.
- Check: `gh repo view OWNER/REPO --json description,repositoryTopics,homepageUrl` prints each one as you chose it.
- When to use it: The repo is public or about to be.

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
- Check: The next review comment follows the norms (one way to check: a prose linter, then a model that did not write the draft).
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
- Pull request commits in your clone
- Full-history secret scan
- Personal email scrub
- Personal data scrub
- Employer-name scrub
- Private path scrub
- Tracker ID scrub
- PR and issue text review
- History decision

Then the Visibility switch, which needs all of them and the maintainer's go-ahead.

Keep your list of this work outside the repository, because the switch publishes every old version of it. A row that says which employer name to remove would give the name away.

A finding from a scrub is fixed in the files, and in history too where the History decision chose a rewrite.

A scrub for names, paths or tracker IDs, or the PR and issue text review, may never print `clean`, because the scan goes on reporting whatever text stays. Old commits can hold some, and so can the commits GitHub keeps for pull requests, even after a rewrite. Whatever the reason, that check is done when all three of these are true:

- None of what it reports is still in text you can change: a file on any branch, a branch or tag name, a tag's message or its maker's name, a pull request or an issue. An employer name may stay in a file the maintainer chose. Search for each one, because the commit a finding names can be old while the text is still in the file.
- The maintainer has accepted each finding that is left. If one can't be accepted, go back to the History decision.
- The history decision record says how many findings of each kind were accepted, without the private text.

[`scripts/public_readiness.py`](scripts/public_readiness.py) runs the Personal email scrub, Personal data scrub, Employer-name scrub, Private path scrub, Tracker ID scrub and PR and issue text review in one pass. It scans the repository in the folder you run it from. To scan another one, name its folder with `--repo`, as in `--repo ../my-project`. With `--github`, it also checks that your clone holds the last commit of each pull request, which a normal clone may lack, and prints the command that fetches them if not. It exits 0 when every check ran and found nothing, and 1 when every check ran and one found something. It exits 2 when a check could not run or was not requested, even if another check found something, so a skipped check never reads as a pass. It does not do the Full-history secret scan. Skip vendored third-party files with `--exclude-path`.

## Example recipes

These are examples. Anyone can compose their own list from the catalog. A recipe is just a list of component names.

- Going public, bare: the going-public set, then the Visibility switch.
- Taking outside contributors: CONTRIBUTING, Issue and PR templates, Code of conduct, SECURITY.md, Comment norms, First reply within 48 hours, Contributor credit, Good first issues, Community profile.
- Shipping a package: CI, Required status checks, Dependabot, Releases, CHANGELOG, SECURITY.md.
- Working in the open: Backlog, Comment norms.

[assets/make-public-backlog.md](assets/make-public-backlog.md) holds every component as backlog rows, ready to copy.

## Choosing the license

- Pick a license, such as MIT or Apache-2.0, before the switch, and record why in a decision record. This kit does not pick for you.
- Use the project's default license unless the ecosystem norm or a dependency says otherwise. Examples of a norm: Rust crates are usually dual-licensed `MIT OR Apache-2.0` ([Rust API guidelines](https://rust-lang.github.io/api-guidelines/necessities.html#crate-and-its-dependencies-have-a-permissive-license-c-permissive)), and a plugin linked into a GPL program must be GPL-compatible ([GPL FAQ](https://www.gnu.org/licenses/gpl-faq.html#GPLPlugins)).
- Prose and code may differ, for example a content license such as CC BY 4.0 for a site's writing.
- Vendored third-party files keep their own license.

## What earlier switches showed

Examples from one maintainer's public repositories:

- A site went public with no license, so nothing in it could legally be reused. The license came later ([kphutt.github.io #38](https://github.com/kphutt/kphutt.github.io/pull/38)).
- Three manual sweeps each missed a leak. A test that matches the leak pattern found all three ([gdmutant #190](https://github.com/kphutt/gdmutant/pull/190)).
- `.mailmap` does not change the address GitHub shows, so a personal address in the commits of a branch or tag can only be removed by a history rewrite before the switch ([gdmutant #132](https://github.com/kphutt/gdmutant/pull/132)).
- Files that ship in a package go public twice: once on GitHub and once on the package index ([gdmutant #167](https://github.com/kphutt/gdmutant/pull/167)).

## Sources

- GitHub Docs, setting repository visibility: https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/managing-repository-settings/setting-repository-visibility
- GitHub Docs, private vulnerability reporting: https://docs.github.com/en/code-security/security-advisories/working-with-repository-security-advisories/configuring-private-vulnerability-reporting-for-a-repository
- GitHub Docs, community profiles: https://docs.github.com/en/communities/setting-up-your-project-for-healthy-contributions/about-community-profiles-for-public-repositories
- GitHub Docs, approving workflow runs from forks: https://docs.github.com/en/actions/how-tos/manage-workflow-runs/approve-runs-from-forks
- GitHub Docs, keeping your email address private: https://docs.github.com/en/account-and-profile/setting-up-and-managing-your-personal-account-on-github/managing-email-preferences/setting-your-commit-email-address
- CHAOSS, time to first response (First reply within 48 hours): https://chaoss.community/kb/metric-time-to-first-response/
- gitleaks, full-history scan (Full-history secret scan): https://github.com/gitleaks/gitleaks. What it reads was checked in its source at v8.30.1: https://github.com/gitleaks/gitleaks/blob/v8.30.1/sources/git.go
- Maintainer decisions: all text is written as if public (2026-11-11); no employer names outside named places (2026-11-14); a 7-day release-age delay on every dependency update; a public repo runs its checks on GitHub and locally, with the same commands; outside contributors get a first reply within 48 hours and credit in the release (2026-11-10).
