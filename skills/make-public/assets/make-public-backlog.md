# make-public backlog rows

Rows to copy into a backlog, in the format from the [backlogs](../../backlogs/README.md) kit. Each row gets a real ID when it is copied, so `<ID>` stays a placeholder here. Don't copy a row that does not apply.

Each row is one component from the [README](../README.md). Pick the rows you want, in any combination. Going public needs every row in the first table.

- **The going-public rows and the switch stay out of the repository.** Keep them in a file or tracker outside it. The switch publishes every old version of a backlog, and a row can give away what was removed.
- **The other rows go in the repository's `<project>-backlog.md`**, in Needs definition, or in Ready to build once their Needs are met.
- **A row the repository already meets goes straight to the archive of the backlog it is in.** Run its Done when first, and link what shows it.

Each Done when is a command or a criterion anyone can run. Where an AI tool can do the work, it is named after the plain check, as one way to run it.

## The going-public set, then the switch

| # | Item | Who | Description | Next step | Done when |
|---|---|---|---|---|---|
| `<ID>` | Bring the README to the standard format | agent | It has the parts that the readme-format kit requires, with the license last. | Rewrite the README | Every required section from the readme-format kit is present, in its order |
| `<ID>` | Choose and add the license | maintainer | Pick a license, such as MIT or Apache-2.0, and record the choice and the reason in a decision record. | Write the decision record | `gh api repos/OWNER/REPO/license --jq .license.spdx_id` prints the chosen ID (for a dual license, one of the two), and the README's License section names it |
| `<ID>` | Fetch the commits GitHub keeps for pull requests | agent | A normal clone lacks them, so the scans in the rows below would not read them. Run those scans in the same clone. | Run `git fetch origin "+refs/pull/*/head:refs/remotes/origin/pull/*"`, and again after any history rewrite | `public_readiness.py --github OWNER/REPO` reports `[pull request commits] in this clone` |
| `<ID>` | Scan all of history for secrets | agent | Reads the lines that ordinary commits add to the text files `gitleaks` reads, and every commit and tag message, on every ref, except that of a tag that only another tag points to. Revoke and replace anything found. | Run `git fsck`, then both commands in make-public's Full-history secret scan | All three exit 0 |
| `<ID>` | Remove personal email from commit metadata | maintainer | A `.mailmap` file does not change what GitHub shows. A rewrite is possible only before the switch. | Run the check and decide: rewrite, or accept and record why | `public_readiness.py` reports `[personal email scrub] clean`, or a decision record accepts each listed address |
| `<ID>` | Remove personal data and private names | agent | Covers files, commit messages and every ref. The list of private terms lives outside the repository. | Write the terms file, then run the check | `public_readiness.py --words FILE` reports `[personal data and employer-name scrub] clean`, or make-public's three conditions for findings that will stay are met |
| `<ID>` | Remove employer names | maintainer | Only the maintainer knows the names and where one may stay. Describe the work, not where it was done. | Add the names to the same terms file, then run the check | `public_readiness.py --words FILE` reports `[personal data and employer-name scrub] clean`, or make-public's three conditions for findings that will stay are met |
| `<ID>` | Remove private local paths | agent | Home-folder paths in files, messages and every ref. | Run the check | `public_readiness.py` reports `[private path scrub] clean`, or make-public's three conditions for findings that will stay are met |
| `<ID>` | Remove private tracker IDs | agent | Write the fact out instead of citing a private ticket. | Run the check with each prefix the tracker used, such as `ABC` for `ABC-12` | `public_readiness.py --id-prefix PREFIX` reports `[tracker ID scrub] clean`, or make-public's three conditions for findings that will stay are met |
| `<ID>` | Make pull requests, issues and releases public-safe | agent | The switch publishes their titles, bodies and comments, so edit or delete what fails. Read release notes, any wiki pages, and the logs and artifacts of past workflow runs yourself, or delete the runs. | Run the check | `public_readiness.py --github OWNER/REPO` reports `[PR and issue text review] clean`, or make-public's three conditions for findings that will stay are met, and someone has read the release notes, the wiki, and the logs and artifacts of every run that is left |
| `<ID>` | Decide on history | maintainer | Keep it, rewrite it, or republish as a new repository with fresh history. | Write the decision record | A decision record states the choice and why |
| `<ID>` | Make the repository public, with its guards | maintainer | Visibility public, then on the same day: secret scanning and push protection on, fork PR workflows need approval. | Waiting on: the maintainer's go-ahead after every going-public row is done | The repo is public and each of the three settings reads back as set |

## Other components

| # | Item | Who | Description | Next step | Done when |
|---|---|---|---|---|---|
| `<ID>` | Write CONTRIBUTING.md | agent | The one command that runs every required check, how to propose work, and the `Closes:` line. | Write the file | CONTRIBUTING names the check command, says to open an issue first, and shows the `Closes:` format |
| `<ID>` | Run CI on GitHub | agent | The same commands as the local checks. `pull_request` trigger, read-only token, SHA-pinned actions, full-history secret scan. | Add the workflow | A test PR runs every check, and the workflow file passes a workflow linter (for example zizmor) |
| `<ID>` | Check each commit for private text | agent | Refuses a home folder path, a name on the private terms file, and a commit made with a personal email address. It does not look for secrets. | Copy `commit_gate.py`, add the hooks from make-public's Commit gate, and set `PUBLIC_READINESS_WORDS` to the terms file | A commit that adds a made-up home folder path to a file is refused, and the gate does not say `private terms not checked` |
| `<ID>` | Require the CI checks before merge | maintainer | Needs CI, with a first run already reported. A required check that never reports blocks every PR. | Waiting on: the first CI run | `gh api repos/OWNER/REPO/branches/main/protection --jq .required_status_checks.contexts` lists the CI check names |
| `<ID>` | Add dependency updates | agent | Every ecosystem in the repo, GitHub Actions included, with a 7-day cooldown. | Add `.github/dependabot.yml` | Every ecosystem in the repo has an entry with `cooldown: default-days: 7` |
| `<ID>` | Add SECURITY.md and turn on private vulnerability reporting | maintainer | Reports go to private reporting, never a public issue. Say which versions are supported. | Write the file, then change the setting | The Security tab offers "Report a vulnerability" to a signed-in user who is not the owner |
| `<ID>` | Add issue forms and a PR template | agent | A bug form, a request form, a `config.yml` that points to SECURITY.md (if there is one), and a PR template with the `Closes:` line. | Write the files | The new-issue page lists both forms, and a new PR starts from the template |
| `<ID>` | Add a code of conduct | maintainer | A standard text and a contact the maintainer is willing to publish. | Pick the contact | `CODE_OF_CONDUCT.md` exists with a working contact, or a decision record says why not |
| `<ID>` | Move the backlog into the repository | agent | The three files from the backlogs kit, with no private content. | Copy the templates | The three files exist and the public-readiness check passes on them |
| `<ID>` | Complete the community profile | agent | Needs the community files above. GitHub scores them. | Fill the gaps the profile lists | `gh api repos/OWNER/REPO/community/profile --jq .health_percentage` prints 100 |
| `<ID>` | Fill in the repository page | maintainer | The description, topics and website link people see at the top of the page. | Pick the words, then run the `gh repo edit` line in make-public's Repository page | `gh repo view OWNER/REPO --json description,repositoryTopics,homepageUrl` prints what you chose |
| `<ID>` | Write release notes | agent | One short line per change with its PR link, as the release-notes kit sets out. | At the first tag | Each tag has a release with notes in that format (one way to run it: the `release-notes` skill) |
| `<ID>` | Keep a CHANGELOG | agent | One entry per tag, in the release-notes kit's format. | At the first tag | Each tag has a CHANGELOG entry in that format |
| `<ID>` | Adopt the review and comment norms | agent | Review comments, replies and PR text follow the comments kit. | Link the kit from CONTRIBUTING or the README | The link exists, and the next review comment follows the norms (one way to check: a prose linter, then a model that did not write the draft) |
| `<ID>` | Reply to outside contributors within 48 hours | maintainer | A first human reply, and a closing reply that says what happened. | Set up a way to hear about waiting items | No outside issue or PR older than 48 hours is waiting on a first reply |
| `<ID>` | Credit outside contributors | agent | By @handle, in the release that ships their PR. Needs releases. | At each release | Every outside PR merged since the last tag appears with a `thanks @handle` credit |
| `<ID>` | Keep a way in for new contributors | maintainer | An open `good first issue`, or a CONTRIBUTING line that says issues are the best way to help for now. | Label one issue | One open issue has the label, or CONTRIBUTING says why there is none |
