# Contributing

Thanks for helping. This page covers how to propose a change, run the checks and write the pull request.

## Propose a change

Open an [issue](https://github.com/kphutt/skills/issues/new) first, for a bug or for an idea. An accepted issue becomes a row in a backlog, so you know the change is wanted before you write it. A typo or a broken link can go straight to a pull request.

## Run the checks

You need Python 3.13, the version CI uses, and [pre-commit](https://pre-commit.com/#install) 3.2 or later. Set up the hooks once per clone:

```
pre-commit install
```

From then on the file checks run on each commit. The tests take a few minutes, so they run on GitHub, on your pull request. To run the file checks and then the tests by hand:

```
pre-commit run --all-files
pre-commit run --all-files --hook-stage manual
```

One check refuses a commit made with a personal email address, because the address would be public for good. Use your [GitHub noreply address](https://docs.github.com/en/account-and-profile/how-tos/email-preferences/setting-your-commit-email-address) in this clone:

```
git config user.email "ID+USERNAME@users.noreply.github.com"
```

The commit check also reads a list of private terms from the file that `PUBLIC_READINESS_WORDS` names, and refuses a commit while that variable is unset. A contributor has no such list, so set it to `none` in the shell you commit from. That skips only the private-terms check, and every other check still runs:

```
export PUBLIC_READINESS_WORDS=none
```

CI runs the same checks on your pull request, except the ones that read the commit being made, and also scans the whole history for secrets.

## Write the pull request

Say what changed and why. The last line names the backlog items the pull request finishes:

```
Closes: SK-99, ST-99
```

If it finishes none, give the reason on the same line. The template starts you with this one, and you can leave it as it is:

```
Closes: none, no backlog item
```

To close a GitHub issue as well, put `Closes #123`, with no colon, on its own line higher up, with a blank line between the two.

Leave the backlog files alone: `*-backlog.md`, `*-archive.md` and `*-notes.md`. Only the maintainer's backlog-sync pull requests, titled `chore(backlog):`, edit them. The templates with such names under an `assets/` folder are part of a kit, so you can change those. The full rules are in [AGENTS.md](AGENTS.md#backlog).
