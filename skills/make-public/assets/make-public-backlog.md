# make-public backlog rows

Rows to copy into a repository's `<project>-backlog.md`, in the format from the [backlogs](../../backlogs/README.md) kit. The backlog step assigns each row a real ID when it copies it, so `<ID>` stays a placeholder here. Delete a row that does not apply, and say why in the pull request.

Each row is one component from the [README](../README.md). Pick the rows you want, in any combination. Rows in the going-public set go in Ready to build, except the switch, which is Blocked until the maintainer says go. Other rows go in Needs definition, or Ready to build once their Needs are met.

Each Done when is a command or a criterion anyone can run. Where an AI tool can do the work, it is named after the plain check, as one way to run it.

## The going-public set

| # | Item | Who | Description | Next step | Done when |
|---|---|---|---|---|---|
| `<ID>` | Bring the README to the standard format | agent | Title, one-line description, what it is, quick start, limits, and the license last, as the readme-format kit sets out. | Rewrite the README | Every required section from the readme-format kit is present, in its order |
| `<ID>` | Choose and add the license | maintainer | Record the choice and the reason in a decision record. The choice is still open (MIT or Apache-2.0). | Write the decision record | `gh api repos/OWNER/REPO/license --jq .license.spdx_id` prints the chosen ID, and the README's License section names it |
| `<ID>` | Scan all of history for secrets | agent | Every commit on every ref, not just the current tree. Fetch the pull request refs first: `git fetch origin '+refs/pull/*/head:refs/remotes/pull/*'`. Revoke and replace anything found. | Run the scan | `gitleaks git --log-opts="--all" .` exits 0 |
| `<ID>` | Remove personal email from commit metadata | maintainer | A `.mailmap` file does not change what GitHub shows. A rewrite is possible only before the switch, and does not reach pull request commits. | Fetch the pull request refs (`git fetch origin '+refs/pull/*/head:refs/remotes/pull/*'`), run the check and decide: rewrite, or accept and record why | `public_readiness.py` reports `[personal email scrub] clean`, or a decision record accepts each listed address |
| `<ID>` | Remove personal data and private names | agent | Covers files, commit messages and every ref. The list of private terms lives outside the repository. | Write the terms file, fetch the pull request refs (`git fetch origin '+refs/pull/*/head:refs/remotes/pull/*'`), then run the check | `public_readiness.py --words FILE` reports `[personal data and employer-name scrub] clean` |
| `<ID>` | Remove employer names | agent | Put them on the same terms file. Describe the work, not where it was done. | Add the names to the terms file, fetch the pull request refs (`git fetch origin '+refs/pull/*/head:refs/remotes/pull/*'`), then run the check | `public_readiness.py --words FILE` reports `[personal data and employer-name scrub] clean` |
| `<ID>` | Remove private local paths | agent | Home-folder paths in files, messages and every ref. | Fetch the pull request refs (`git fetch origin '+refs/pull/*/head:refs/remotes/pull/*'`), then run the check | `public_readiness.py` reports `[private path scrub] clean` |
| `<ID>` | Remove private tracker IDs | agent | Write the fact out instead of citing a private ticket. | Fetch the pull request refs (`git fetch origin '+refs/pull/*/head:refs/remotes/pull/*'`), then run the check with the tracker's ID pattern | `public_readiness.py --id-pattern REGEX` reports `[tracker ID scrub] clean` |
| `<ID>` | Make pull requests, issues and releases public-safe | agent | The switch publishes their titles, bodies and comments, so edit or delete what fails. Read the release notes, any wiki pages and the logs of past workflow runs yourself, or delete those runs, since their logs go public too. | Run the check | `public_readiness.py --github OWNER/REPO` reports `[PR and issue text review] clean`, and the release notes, the wiki and the logs of every remaining workflow run have been read |
| `<ID>` | Decide on history | maintainer | Keep it, rewrite it, or republish as a new repository with fresh history. | Write the decision record | A decision record states the choice and why |

## Other components

| # | Item | Who | Description | Next step | Done when |
|---|---|---|---|---|---|
| `<ID>` | Make the repository public, with its guards | maintainer | Visibility public, then on the same day: secret scanning and push protection on, fork PR workflows need approval. | Waiting on: the maintainer's go-ahead after every going-public row is done | The repo is public and each of the three settings reads back as set |
| `<ID>` | Write CONTRIBUTING.md | agent | The one command that runs every required check, how to propose work, and the `Closes:` line. | Write the file | CONTRIBUTING names the check command, says to open an issue first, and shows the `Closes:` format |
| `<ID>` | Run CI on GitHub | agent | The same commands as the local checks. `pull_request` trigger, read-only token, SHA-pinned actions, full-history secret scan. | Add the workflow | A test PR runs every check, and the workflow file passes a workflow linter (for example zizmor) |
| `<ID>` | Require the CI checks before merge | maintainer | Needs CI, with a first run already reported. A required check that never reports blocks every PR. | Waiting on: the first CI run | `gh api repos/OWNER/REPO/branches/main/protection --jq .required_status_checks.contexts` lists the CI check names |
| `<ID>` | Add dependency updates | agent | Every ecosystem in the repo, GitHub Actions included, with a 7-day cooldown. | Add `.github/dependabot.yml` | Every ecosystem in the repo has an entry with `cooldown: default-days: 7` |
| `<ID>` | Add SECURITY.md and turn on private vulnerability reporting | maintainer | Reports go to private reporting, never a public issue. Say which versions are supported. | Write the file, then change the setting | The Security tab offers "Report a vulnerability" to a signed-in user who is not the owner |
| `<ID>` | Add issue forms and a PR template | agent | A bug form, a request form, a `config.yml` that points to SECURITY.md (if there is one), and a PR template with the `Closes:` line. | Write the files | The new-issue page lists both forms, and a new PR starts from the template |
| `<ID>` | Add a code of conduct | maintainer | A standard text and a contact the maintainer is willing to publish. | Pick the contact | `CODE_OF_CONDUCT.md` exists with a working contact, or a decision record says why not |
| `<ID>` | Move the backlog into the repository | agent | The three files from the backlogs kit, with no private content. | Copy the templates | The three files exist and the public-readiness check passes on them |
| `<ID>` | Complete the community profile | agent | Needs the community files above. GitHub scores them. | Fill the gaps the profile lists | `gh api repos/OWNER/REPO/community/profile --jq .health_percentage` prints 100 |
| `<ID>` | Write release notes | agent | One short line per change with its PR link, as the release-notes kit sets out. | At the first tag | Each tag has a release with notes in that format (one way to run it: the `release-notes` skill) |
| `<ID>` | Keep a CHANGELOG | agent | One entry per tag, in the release-notes kit's format. | At the first tag | Each tag has a CHANGELOG entry in that format |
| `<ID>` | Adopt the review and comment norms | agent | Review comments, replies and PR text follow the comments kit. | Link the kit from CONTRIBUTING or the README | The link exists, and the next review comment follows the norms (one way to check: the `ship-text` skill) |
| `<ID>` | Reply to outside contributors within 48 hours | maintainer | A first human reply, and a closing reply that says what happened. | Set up a way to hear about waiting items | No outside issue or PR older than 48 hours is waiting on a first reply |
| `<ID>` | Credit outside contributors | agent | By @handle, in the release that ships their PR. Needs releases. | At each release | Every outside PR merged since the last tag appears with a `thanks @handle` credit |
| `<ID>` | Keep a way in for new contributors | maintainer | An open `good first issue`, or a CONTRIBUTING line that says issues are the best way to help for now. | Label one issue | One open issue has the label, or CONTRIBUTING says why there is none |
