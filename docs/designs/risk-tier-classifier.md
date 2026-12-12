# Requirements: a PR risk-tier classifier

The requirements for SK-45 in the [root backlog](../../skills-backlog.md). SK-46 builds the classifier from them and runs it report-only, SK-47 measures whether its tiers predict review cost, and SK-48 lets one tier at a time change the review. Nothing in this doc changes a gate.

## Why

Every PR passes the same merge gate and gets the same review rounds, whether it moves a backlog row or rewrites a check script. On this repo, 14 of the 58 PRs merged from 2026-11-27 to 2026-12-11 are `chore(backlog):` syncs (count them with `gh pr list --state merged --limit 300 --json title`). The 10 merged from 2026-12-07 on each paid at least one full review round. A classifier sorts each PR into a tier from what its diff touches, so the gate can later spend its effort where the risk is.

## Inputs

All read from git and GitHub, never from the PR's prose:

- The diff against the default branch: each path with its status (added, changed, renamed with both paths, deleted, mode change), its line counts, and, for a manifest or lockfile, which packages changed and how.
- The PR's labels, which may only raise the tier.
- The PR's author: the maintainer, a known bot such as Dependabot, or an outside contributor.
- The tier map: a file in the repo, read from the base commit, never from the PR head. It also says which paths ship.

## Output

One record per head commit: `tier` (T0 to T3); `reasons`, each a path with the rule it matched and that rule's tier; `map_version`; `base_sha`; `head_sha`; and the count of paths no rule matched. Anything that acts on a tier recomputes it from the diff.

## Keeping the reviewer blind

During SK-46 and SK-47 the classifier runs only on merged PRs, and writes nothing an open PR shows: no label, no comment, no line in the PR body. SK-47 measures the pre-merge reviewer's rounds and findings per tier. A reviewer that sees the tier is primed, so the test "T0 PRs get no serious findings" could no longer fail. A "tier too low" finding from the reviewer would also open a thread, and an unresolved thread blocks the merge, so report-only would stop being report-only. After SK-47, the reviewer may gain a raise-only "tier too low" finding.

## Must never

- Lower a tier because of the PR body, title, commit messages, a label or a model's opinion. It judges what the change does, not what the author says about it.
- Let an author pick its own tier. The map comes from the base commit, a PR that edits the map is T2, and nobody applies a tier label by hand.
- Fail open. If it errors or cannot read the diff, the PR is T2.
- Override the rule that a one-way door (a change that cannot be undone, such as a release or a visibility change) needs the maintainer's yes, whatever the tier.

## Tier rules

Each file gets a tier, and **the PR takes the highest tier of any file or signal**. When two rules match one file, the higher tier wins. A file no rule matches is T1. T0 is an allowlist, never a default.

**T3: the maintainer decides.** Signals of a one-way door: visibility or access settings, release or publish workflows and version tags, DNS or CNAME files, infra code that adds a paid resource, secret references, deploy config for a site with no tested rollback, and any diff that removes or narrows one of the merge gate's proofs. Detection is partial; the one-way-door rule covers what it misses.

**T2: the full gate plus a second reader.**
- Checks and gates: CI workflows, `.pre-commit-config.yaml`, git hooks, mutation, coverage and linter config, `.npmrc`.
- Security tools: secret-scanner and dependency-audit config, and the code of any security scanner.
- Merge and review rules: the conventions the gate enforces, the pre-merge reviewer's method and per-repo settings, the merge command's checks, the tier map, `CODEOWNERS`, and the defect-shape section of `AGENTS.md`.
- Self-executing code, which runs on a machine once merged: hooks, setup scripts, committed scripts, and `skills/**`, since a `SKILL.md` is an instruction to an agent. The one exception is the three files (`-backlog.md`, `-archive.md`, `-notes.md`) of each backlog the prefix registry lists, which follow the T0 backlog-only rule; a kit's backlog templates stay T2.
- Anything that ships: the paths the map marks as deployed or published.
- Diff signals: a new direct dependency, a change to the package's own version, an `install` or `postinstall` script, a file made executable, a deleted test or check file, net-removed asserts in tests, and a classifier error. A dependency in table form, such as `[dependencies.serde]`, has a version line that looks like the package's own, so a bump there is T2 as well.

**T0: a lighter gate, only when every file qualifies.**
- Backlog-only: only the backlog, archive and notes files of backlogs the prefix registry lists, from one backlog or several, and the repo's backlog check passes. A repo with no registry but a `<repo>-backlog.md` at its root registers that file and its `-archive.md` and `-notes.md` siblings.
- Doc-only: `*.md` in any folder, and image files under `docs/` (png, jpg, jpeg, gif), but not `AGENTS.md`, `CLAUDE.md`, `SKILL.md`, reviewer prompts, or any file a script parses.
- Dependency bump: only version strings and hashes change, in a manifest, its lockfile or both, for existing packages, within one major version, authored by Dependabot or the maintainer.
- Size cap: more than 300 changed lines raises T0 to T1. The 300 is a starting value for SK-47 to calibrate.

**T1: everything else.** Today's gate.

## Failure modes and how each is caught

1. **Splitting a change to land it in T0.** The diff is measured against the default branch, so a stack is judged on its whole change, and T0 paths cannot hold code. A split only works if the risky part sits in a T0-looking file, which is failure 2. A weekly replay also classifies the combined diff of each repo's T0 merges from the last 7 days, and alerts on anything above T0. The weekly cadence and the 7-day window are starting values for SK-47 to calibrate.
2. **A mis-tiered file**, such as a markdown file a script parses or a prompt a routine reads. Caught by the T0 allowlist and its exclusions, by a hand check in SK-46, and in SK-47 by tracing every `fix:` PR to the tier of the PR it repairs. A T0 cause is a map bug, fixed through a T2 PR.
3. **Drift.** The map goes stale as folders and tools appear. Each record carries `map_version` and its unmatched-path count. A map check fails when a T2 pattern matches no file in the repo, unless the map marks it as a path a later PR may add (such as `CODEOWNERS` or `.npmrc`), so a renamed or missing part fails rather than being skipped. A monthly replay re-tiers the last 30 merges with the current map and lists each whose tier changed. The monthly cadence and the 30 merges are starting values for SK-47 to calibrate.
4. **Self-tiering.** Covered by Must never.
5. **A classifier bug.** Tests and a mutation run, as for any code, and an error fails closed to T2.

## Prior art

- **Claude Approvals** is the closest existing tool. Each rule pairs paths with a verdict, the strictest verdict that applies wins, `mode: observe` shows what the rules would decide before they are enforced, and the policy is read from the default branch. https://code.claude.com/docs/en/approvals-policy
- **GitHub CODEOWNERS** maps paths to reviewers and is read from the PR's base branch, but the last matching pattern wins. https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/customizing-your-repository/about-code-owners. This design takes highest-wins instead, so a later broad rule cannot quietly lower a file.
- **Danger JS** runs per-repo rules over a PR's changed files in CI and posts warnings or failures. Its own example lets `#trivial` in the PR title or body skip a check. https://danger.systems/js/. That is the opening "Must never" closes.
- **Claude Code auto mode** lets safe actions through on an allowlist, sends the rest to a classifier, and strips the agent's own messages from what that classifier sees. https://www.anthropic.com/research/claude-code-auto-mode
- **Research on risk-targeted review.** A randomized trial on over 15,000 diffs in the top 5% by predicted defect risk gave each an extra recommended reviewer. The share of those diffs whose final version fell below the risk threshold rose 9.56%, and review time rose 0.45%. https://dl.acm.org/doi/10.1145/3803437.3805220. This is the evidence for T2's second reader.

**Build or adopt.** Build. Approvals fits in shape, but [its docs](https://code.claude.com/docs/en/approvals) limit it to Team and Enterprise plans and bill it by tokens, and the maintainer's plan is an individual one. The map copies Approvals' shape (path rules, highest wins, an observe mode, a base-branch read), so a later move to it is a translation of one file.

## What the later steps must show

**SK-46, report only.**
- One committed command prints a tier record for every PR merged in the last 30 days on this repo and the two other repos with the most merged PRs in that window.
- A test covers one PR of each tier, and the mutation run leaves no surviving mutant on changed lines.
- No gate decision changes, and every classifier error is filed.
- A hand check by the maintainer or a separate review agent marks each record that looks wrong, and the misses are counted.

**SK-47, did the tier predict the outcome?** The plan is in [risk-tier-measurement.md](risk-tier-measurement.md). Pull the data with `gh pr list --state merged --json number,title,mergedAt,headRefOid,files,author` and the GraphQL `reviewThreads` field, reusing an existing parser of the reviewer's posts where one exists.
- Rounds: full reviews per PR. Findings: reviewer threads by severity, and behaviour versus prose. Fix PRs: each `fix:` PR is linked to the PR it repairs, by the PR or issue it cites, or else by the same files changed within 14 days. The 14 days is a starting value for SK-47 to calibrate.
- The plan is committed before the data is read. Tiers "predict" when T0 has no high-severity behaviour findings and no traced `fix:` PR, and the `fix:` rate rises from T0 to T1 to T2.
- Each tier needs at least 8 PRs, a starting value. A tier that falls short gets a Deferred result, not a verdict. Any T0 miss blocks lightening T0 in SK-48.
- The result is a table of median rounds, findings and fix rate per tier.
