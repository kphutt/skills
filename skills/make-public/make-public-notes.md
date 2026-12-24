<!-- backlog-format: 4 -->
# make-public notes

What git can't show: facts, and dated decisions, that are not a how-to (those go in `AGENTS.md` or `CONTRIBUTING.md`). A design decision with long reasoning still gets its own decision record, and its line here links to it. Only the maintainer's backlog-sync PRs (titled `chore(backlog):`) edit this file.

- **This backlog started on 2026-11-28 with rows moved from the root backlog.** The old-to-new IDs are listed in the [root notes](../../skills-notes.md#ids-moved-on-2026-11-28).

## Decisions

- 2026-12-24. Decision: the Ready to build order is MP-2, MP-11. Data: MP-2 is steps that someone taking a repo public would miss, and MP-11 is a wrong exit code on input that is already broken. Cost accepted: a script that reads exit codes can take a bad pattern for a finding until MP-11 merges. Revisit: when a row above them is added.
- 2026-12-24. Decision: in [#183](https://github.com/kphutt/skills/pull/183), a second command, not a new check in the readiness script. Data: `gitleaks stdin` already reads piped text with the same rules, and found the test phrase. Cost accepted: people run two commands. Revisit: when `gitleaks git` reads messages itself.
- 2026-12-24. Decision: in [#181](https://github.com/kphutt/skills/pull/181), with no slash after the name, the scan counts a home folder only where a path can start. Data: without that limit, 39 more lines in ionic-team/starters and 59 more in home-assistant/frontend were findings. With it, 0 and 16. Cost accepted: page addresses that start with `/home/` or `/Users/` are now findings. Revisit: when someone reports too many.
- 2026-12-24. Decision: in [#181](https://github.com/kphutt/skills/pull/181), four system folders, such as `/var`, count as places where such a path can start. Data: they added no findings in 12 public repos. Cost accepted: a home folder kept anywhere else is found only with a slash after the name. Revisit: when someone reports one.
- 2026-12-24. Decision: in [#181](https://github.com/kphutt/skills/pull/181), a drive followed by a backslash counts anywhere. Data: two lists of flags missed a real one, and this finds no more in 12 public repos. Cost accepted: with forward slashes, a path all in lower case or all in capitals right after a flag is still missed. Revisit: when someone reports one.
- 2026-12-24. Decision: in [#181](https://github.com/kphutt/skills/pull/181), the commit gate keeps its simpler rule, which has no such limit. Data: it already refused a home folder with no slash before this change. Cost accepted: an import from an app's `home` folder can be refused. Revisit: when someone reports that.
- 2026-12-24. Decision: in [#179](https://github.com/kphutt/skills/pull/179), decide the word edge from each end of the term, not with a new setting. Data: the three marked terms in the tests were all missed before, and this repo's report did not change. Cost accepted: a term such as `zorb-` now also matches `zorb-widgets`. Revisit: when someone reports a false alarm from a marked term.
- 2026-12-24. Decision: in [#178](https://github.com/kphutt/skills/pull/178), make the fetch its own component, not a line in each scan. Data: [#122](https://github.com/kphutt/skills/pull/122) repeated the command in every scan's row, and its reviews kept finding a place that lacked it. Cost accepted: someone who copies one scan row alone must also copy this one. Revisit: when a reader runs a scan without the fetch.
- 2026-12-23. Decision: in [#177](https://github.com/kphutt/skills/pull/177), print the fetch command, don't run it. Data: it adds a ref to the user's clone for every pull request, 174 here. Cost accepted: a second run. Revisit: if users ask for it.
- 2026-12-23. Decision: in [#177](https://github.com/kphutt/skills/pull/177), check only the last commit of each pull request. Data: GitHub lists that commit for each pull request, and fetching it brings its whole history with it. Cost accepted: commits that a force-push replaced are not checked. Revisit: if GitHub lists them in one call.
- 2026-12-24. Decision: the Ready to build order is MP-8, MP-10, MP-2, MP-11, MP-12, and MP-7 waits until a second repo trips on it. Data: MP-8 unblocks MP-9 and is half done; MP-10 is a private term that passed as clean in a test on 2026-12-24, and MP-11 a wrong exit code in the same test; MP-2 is about steps someone must follow. Cost accepted: a secret in a commit message is not searched for until MP-12, and the reasons MP-7 asks for stay missing. Revisit: closed, MP-8, MP-10 and MP-12 merged, and the order is now MP-2, MP-11.
- 2026-12-23. Decision: in [#173](https://github.com/kphutt/skills/pull/173), read these places here and not count on other scanners. Data: [gitleaks 8.30.1](https://github.com/gitleaks/gitleaks/blob/v8.30.1/sources/git.go) reads only the lines commits add to files, and [GitHub's page on secret scanning](https://docs.github.com/en/code-security/secret-scanning/introduction/about-secret-scanning) does not say whether it reads commit or tag messages. Neither looks for a private name on a list of your own. Cost accepted: six passes over the history where there were two. Revisit: when a run takes more than a few minutes.
- 2026-12-23. Decision: in [#173](https://github.com/kphutt/skills/pull/173), a shallow clone exits 2 and scans nothing. Data: the older commits are not in the clone, so no result about them is possible. Cost accepted: the user fetches the rest first. Revisit: no.
- 2026-12-23. Decision: in [#173](https://github.com/kphutt/skills/pull/173), an address given to `--allow-email` is not searched for private terms. Data: the user has said it may be public. Cost accepted: a term inside it is not reported. Revisit: if that hides a real one.
- 2026-12-23. Decision: in [#173](https://github.com/kphutt/skills/pull/173), `--allow-path` clears only the path given, in upper or lower case, and any other path on the same line is still a finding, even one that starts inside the allowed one. Data: a source folder named `home` with a folder inside it is a finding with no way to clear it, so the scan could never pass on such a repo. Cost accepted: someone can allow a path that is private. Revisit: if that happens.
- 2026-12-23. Decision: in [#173](https://github.com/kphutt/skills/pull/173), the commit gate does not report a file name that starts with `home/`. Data: [Wagtail's project template](https://github.com/wagtail/wagtail/tree/main/wagtail/project_template/home) puts an app in a top folder named `home`, and the gate would refuse each commit that adds a file there. Cost accepted: a private home folder committed at the top of the repo is found by the scan, not by the gate. Revisit: if the gate gets a way to allow a path.
- 2026-12-23. Decision: in [#171](https://github.com/kphutt/skills/pull/171), a term after any whole code counts, even when the code stands for a letter, such as `%c3%a9` (é). Data: the scan doesn't decode the code, and the count on this repo's history didn't change. Cost accepted: a folder name that starts with one of the letters `abfnrtv`, then the term, after a backslash (`C:\tZorbcorp`) is reported too. Revisit: when someone reports a false alarm from it.
- 2026-12-23. Decision: in [#156](https://github.com/kphutt/skills/pull/156), a finding names the line of the terms file, not a hash of the term. Data: a short hash of a guessable name can be checked against a list of names, and a line number tells the owner which term it is without that. Cost accepted: the number changes when the file is edited. Revisit: if someone needs to compare findings between two versions of the file.
- 2026-12-23. Decision: in [#156](https://github.com/kphutt/skills/pull/156), a `#` after a term stops the run. Data: `commit_gate.py` in this kit already refuses it, and both scripts read the same file. Cost accepted: a file with such a line must be edited once. Revisit: if the commit gate's format changes.
- 2026-12-23. Decision: in [#131](https://github.com/kphutt/skills/pull/131), the kit lists what the scans read, not what they miss. Data: three pull requests that listed the gaps (#112, #119 and #122) each used up their review rounds, because each round found one more gap. Cost accepted: a reader must work out for themselves what is left to look at. Revisit: closed, [#173](https://github.com/kphutt/skills/pull/173) made the script print what it read, so the rule stays: the kit points at that output.
- 2026-12-23. Decision: stop at three PRs for the pull request scan text, and fix the script first (MP-8, then MP-9). Data: [#112](https://github.com/kphutt/skills/pull/112), [#119](https://github.com/kphutt/skills/pull/119) and [#122](https://github.com/kphutt/skills/pull/122) each used all three review rounds, and the last one still found places the scans miss. Cost accepted: until MP-9 merges, the kit does not tell a reader to fetch pull request commits or read run logs. Revisit: closed, MP-8 merged, and MP-9's text followed in [#178](https://github.com/kphutt/skills/pull/178).
- 2026-12-22. Decision: MP-4 goes at the top of Ready to build, above MP-3. Data: a readiness run on 2026-12-21 echoed a private term into an agent's tool output, and `report` in `public_readiness.py` prints both the matched text and the line snippet; until MP-4 lands, every run must be wrapped to print counts only. Cost accepted: MP-3, MP-1 and MP-2 each wait one row longer. Revisit: closed, MP-4 and MP-3 merged in [#156](https://github.com/kphutt/skills/pull/156).

## Precedent passes

### Precedent pass 2026-12-22: make-public

What the kit does: a set of components for taking a GitHub repository from private to public, with the checks that cannot be undone first.

Opened:
- GitHub Docs, removing sensitive data: https://docs.github.com/en/authentication/keeping-your-account-and-data-secure/removing-sensitive-data-from-a-repository
- GitHub Docs, checking out pull requests locally: https://docs.github.com/en/pull-requests/collaborating-with-pull-requests/reviewing-changes-in-pull-requests/checking-out-pull-requests-locally
- GitHub Docs, setting repository visibility: https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/managing-repository-settings/setting-repository-visibility
- GitHub Docs, downloading workflow artifacts: https://docs.github.com/en/actions/how-tos/manage-workflow-runs/download-workflow-artifacts
- GitHub Docs, deleting a workflow run: https://docs.github.com/en/actions/how-tos/manage-workflow-runs/delete-a-workflow-run
- Open Source Guides, starting a project: https://opensource.guide/starting-a-project/
- OpenSSF Scorecard checks, up to Code-Review: https://github.com/ossf/scorecard/blob/main/docs/checks.md

Adopted:
- Fetch the pull request commits before any scan. GitHub's docs say a push "will fail to push any refs starting with `refs/pull/`, since GitHub marks those as read-only", so rewriting history does not reach them either. A rewrite changes only your local copies, so the kit says to fetch again before you trust a clean scan.
- Read or delete past workflow runs. GitHub's docs: "Actions history and logs will be visible to everyone." Artifacts take only read access to download, so the step covers them too.

Two ideas from the pass are already built. The readiness script reads text typed while resolving a merge conflict, and it reports NOT CHECKED when the clone lacks pull request commits ([#177](https://github.com/kphutt/skills/pull/177)).

Declined:
- A name and trademark check, a launch plan, two admins (Open Source Guides). Useful for a launch, but not a leak.
- Stricter branch protection and required human review (Scorecard). The kit already offers required checks, and a project with one maintainer has nobody else to review.

Left for a later pass:
- The readiness script could list every commit that holds a finding, not only the first.
- A check that you have the right to publish the work (Open Source Guides).
- GitHub turns off push rulesets when a repository goes public.
