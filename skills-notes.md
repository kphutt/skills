<!-- backlog-format: 4 -->
# skills notes

What git can't show: facts, and dated decisions, that are not a how-to (those go in `AGENTS.md` or `CONTRIBUTING.md`). A design decision with long reasoning still gets its own decision record, and its line here links to it. Only the maintainer's backlog-sync PRs (titled `chore(backlog):`) edit this file.

- **Each skill with open work keeps its own backlog in its folder.** Its three files are `skills/<name>/<name>-backlog.md`, `-archive.md` and `-notes.md`, with the skill's own prefix. A skill with no work yet has no backlog files. This file's backlog holds only work for the whole repo.
- **A moved row leaves a stub in this archive.** The check needs every ID up to the highest to be in this backlog or this archive, so each row moved to a skill's backlog is archived here with a pointer to its new ID. Its work is still open.

## Decisions

- 2026-12-23. Decision: SK-38 moves to Blocked and SK-58 becomes the top Ready to build row, with SK-59 next. Data: of the ten folders under `skills/`, nine have a Precedent record in their notes or in a pull request body, and the tenth, ship-text, waits on ST-1; SK-55 and SK-56 stay at the bottom, as decided on 2026-12-19. Cost accepted: none found. Revisit: when MP-9 or ST-1 closes.
- 2026-12-23. Decision: act-by-default (AD), comments (CM), readme-format (RF) and work-audit (WA) get their own backlogs. Data: SK-38 puts each kit's Precedent record in its notes file, these four have a merged record and had no notes file, and the [#109](https://github.com/kphutt/skills/pull/109) audit found gaps in comments and readme-format. Cost accepted: twelve more files, and act-by-default and work-audit start with no open row. Revisit: if a kit's backlog holds no row for six months.
- 2026-12-23. Decision: SK-58 goes at the bottom of Ready to build. Data: no row above it waits on it, and ST-1 changes the same README lines. Cost accepted: the repository shows no description until then. Revisit: when ST-1 merges.
- 2026-12-22. Decision: run the test suites on GitHub only, on Linux and Windows. Data: [#125](https://github.com/kphutt/skills/pull/125), the maintainer's words, "local can be used for private repos, public repos should use as much github as possible"; 520 seconds of hooks per push here; GitHub's standard runners are free for public repositories (https://docs.github.com/en/billing/concepts/product-billing/github-actions). This replaces, for tests, the part of the 2026-12-11 Decision on the gitleaks scan that says CI mirrors the local checks. Cost accepted: a failing test shows up minutes after the push, not before it. Revisit: if red pull requests caused by skipped tests become common.
- 2026-12-22. Decision: SK-57 goes in the root backlog, at the bottom of Ready to build. Data: a review reply on a public PR in another repo (2026-12-20) took 6 outside-review rounds over 4 drafts with 20 or more findings, of which about 4 mattered (3 wrong claims about the code, 1 real misread); the row spans two kits, comments and ship-text, so no one skill's backlog holds it, and no row above it waits on it. Cost accepted: the next outside-review comment is still written without the template until SK-57 and ST-1 land. Revisit: when SK-57 merges, and again after 10 comments written with it.
- 2026-12-19. Decision: SK-55 and SK-56 go at the bottom of Ready to build, below SK-41. Data: the maintainer asked for both on 2026-12-19 and named no order; neither unblocks a row above it, and SK-38 stays the top row by the 2026-12-13 Decision. Cost accepted: the leftover worktrees stay until the rows above are done or someone picks SK-55 out of order. Revisit: when SK-51's import PR opens, since SK-56 starts with it.
- 2026-12-13. Deferred: whether a lower tier gets a lighter review (SK-48). Reopens: when SK-47's results merge. Collect: the verdict on each pass mark in `docs/designs/risk-tier-measurement.md`.
- 2026-12-13. Decision: SK-47 and SK-15 move to Blocked, which leaves SK-38 as the top Ready to build row. Data: the plan merged in [#88](https://github.com/kphutt/skills/pull/88) bars reading the outcomes before 2026-12-27; [#95](https://github.com/kphutt/skills/pull/95) merged SK-15's script, and the rest needs ship-text's files, which ST-1 has not moved. Cost accepted: none, since neither could be worked today. Revisit: on 2026-12-27 for SK-47, and when ST-1 merges for SK-15.
- 2026-12-12. Decision: remove `scripts/mutation/requirements.in` and keep its rebuild command in the lock file's header. Data: Dependabot v0.408.0 picks pip-compile when a requirement comes from a `.in` file and edits the `.txt` in place when there is none. Cost accepted: the two direct pins are no longer listed apart from the packages they bring in. Revisit: if Dependabot's uv support is used here instead.
- 2026-12-12. Dial (calibrate, then fix): how often Dependabot looks for updates = monthly, one group for actions and one for Python. Lives: `.github/dependabot.yml`. Moves on: how many update pull requests arrive, and how old the pins get between them. Adjusted by: the maintainer. Fixes when: three monthly runs are done.
- 2026-12-12. Decision: read the outcomes once, on or after 2026-12-27. Data: the repair trace looks 14 days ahead, and by the merge dates in the 2026-12-12 report run only 1 of the 110 T0 PRs was that old. Cost accepted: SK-47 and SK-48 wait two weeks. Revisit: never for this sample.
- 2026-12-12. Decision: judge each T0 kind on its own, and leave backlog-only PRs out of the order check. Data: 91 of the 110 T0 PRs are backlog-only, and the same-files trace cannot reach them, so one T0 verdict would mostly rest on PRs whose repairs show up only when cited. 89 of the 91 and 16 of the 18 doc-only PRs have a review to read. Cost accepted: SK-48 may get leave to lighten only one kind. Revisit: when SK-48 is specified.
- 2026-12-12. Decision: only confirmed repairs count, where the requirements say traced ones. Data: the same-files trace blames the last PR to touch a file, whatever the repair fixes, and the requirements call it a fallback. A cited PR may also be cited as background. An agent that sees the pairs of all tiers shuffled, without the tiers, confirms each one, and the results list every answer with its reason. Cost accepted: one judgment sits between the trace and the verdict. Revisit: if the results reject more than half of the traces.
- 2026-12-12. Decision: if the order check fails, a safe T0 kind may still get a lighter review. Data: the requirements ask for both checks before saying the tiers predict risk, but SK-48 starts with T0, and the order check says nothing about T0's own findings. Cost accepted: SK-48 could start on tiers that do not rank T1 and T2 correctly. Revisit: before SK-48 lightens any tier above T0.
- 2026-12-12. Decision: the order check passes on a tie between T0 and T1, fails on one between T1 and T2, and counts only repairs within 14 days of a merge. Data: the sample spans four weeks, so on the read date the oldest PRs have had 43 days to be repaired and the newest 14. T0 has 19 PRs in this check, so 0 repairs at both T0 and T1 is plausible. Cost accepted: a later repair does not count for the order, though it does for the safety checks. Revisit: never for this sample.
- 2026-12-12. Deferred: calibrating the starting values the requirements leave to SK-47. Reopens: when SK-48 is specified. Collect: the days from each PR to its cited repair, and the findings and repairs of PRs that only the size cap raised.
- 2026-12-12. Decision: at most one sync PR per repo per day. Data: `git log` on `main` at afc8397 shows 8 `chore(backlog): sync to` commits in the last 30 days, by UTC date 1 on 2026-12-07, 1 on 2026-12-08 and 6 on 2026-12-11; one a day would have made 3. Cost accepted: the board can lag a merge by up to a day, so a finished row can look open until the next sync. Revisit: when a stale row makes someone start work that is already done.
- 2026-12-12. Decision: leave the 7 records the hand check found too high. Data: the hand check in [#84](https://github.com/kphutt/skills/pull/84): 3 `uv.lock` bumps at T1, 3 workflows with "publish" or "release" in the name at T3, and 1 read-only edit to a settings script at T3. Cost accepted: those PRs get more review than they need. Revisit: when SK-47's results merge.
- 2026-12-12. Decision: treat purnell-maneuver's sandbox and gate code as T2, the stricter reading of "checks and gates". Data: the hand check in [#84](https://github.com/kphutt/skills/pull/84) found the requirements unclear on 11 PRs that touch it. Cost accepted: 17 PRs of the last 30 days move up to T2. Revisit: when SK-47's results merge.
- 2026-12-12. Decision: a bump of a dependency written in table form is T2, the same as a release. Data: the changed lines don't say which table a `version` line is in, and no `Cargo.toml` or `pyproject.toml` on the main branch of the three repos has such a table today. Cost accepted: a bump like that gets a fuller review than it needs. Revisit: when one of the repos adds such a table.
- 2026-12-11. Decision: build the classifier and do not adopt Claude Approvals. Data: https://code.claude.com/docs/en/approvals says Approvals is for Team and Enterprise plans and bills usage credits by tokens; the maintainer's plan is an individual one. Cost accepted: we maintain about 365 lines of Python and a map. Revisit: if Approvals reaches individual plans.
- 2026-12-11. Dial (calibrate, then fix): the labels that raise a tier = `security` to T2 and `one-way-door` to T3. Lives: `[labels]` in `scripts/risk_tier/tier_map.toml`. Moves on: merged PRs whose label and tier disagree in SK-47's data. Adjusted by: the agent doing SK-47. Fixes when: SK-47's results merge.
- 2026-12-11. Decision: take the limit as `--timeout` and, when it passes, print the counts from poodle's progress lines; do not count the mutants up front and fail past a limit. Data: poodle 1.4.0's installed source has no way to list mutants without running them (`cli.py` has no such option, and `core.py`'s `main_process` builds the mutants and runs them in one call), and it writes its JSON report only after every mutant is done (`core.py` calls the reporters after `run_mutant_trails`); but `run.py`'s `run_mutant_trails` prints a `COMPLETED` line with tested, found, not found, timeout and error counts after each mutant, and `core.py` prints `Identified N mutants` before the clean run. Cost accepted: the stopped-run counts are poodle's, so a mutant whose test run broke counts with the killed ones until a full report says otherwise, and the parse depends on poodle's line format, pinned by hash at 1.4.0. Revisit: when the poodle pin moves.
- 2026-12-11. Decision: SK-54 goes at the top of Ready to build, above SK-46. Data: a whole-file mutation run on `check_backlog.py` is 2040 mutants, about 14 hours on 4 workers, against the command's fixed 3600 s limit, so BL-46's measurement cannot report until SK-54 lands; a repo that copies `check_backlog.py` waits on BL-46; SK-46 needs billing data first. Cost accepted: every Ready to build row that was there before it, SK-46 through SK-41, waits one row. Revisit: when SK-54 merges.
- 2026-12-11. Decision: SK-50 moves above SK-46 and is worked next. Data: bulwark#74 and bulwark#76 are held because the command at 67cac76 builds its virtualenv from poodle and pytest only and clears PYTHONPATH, so bulwark's tests fail at collection (bulwark_core not installed, pyyaml missing, the bulwark.adapters entry point needs bulwark-mindustry); this replaces the 2026-12-11 Decision that moved SK-50 below SK-47. Cost accepted: SK-46 waits one row; it needs billing data first anyway. Revisit: when SK-50 merges.
- 2026-12-11. Decision: the mutation command takes `--python`, the target's own interpreter, and runs only the tests with it; it does not install poodle or pytest into the target environment, and does not run `uv sync` itself. Data: poodle 1.4.0's command-line runner (`poodle/runners/command_line.py`) runs any test command and merges a static `command_line_env` into its environment, so only the test command needs the target's packages; bulwark pins `pytest==9.2.0` in its own dev group, the same as this command's lock; a run on bulwark `envelope.py` with `--python .venv/Scripts/python.exe` killed 9 of 9 mutants. Cost accepted: the caller syncs the environment first and it must hold pytest; a module inside a namespace package (no `__init__.py`) gets the wrong import folder, which fails the clean run with a message rather than passing. Revisit: when a second repo needs the option, or one needs a namespace package.
- 2026-12-11. Decision: SK-29 is archived, with the branch setting as its proof. Data: the maintainer said yes in chat on 2026-12-11; `gh api repos/kphutt/skills/branches/main/protection` then read back the required check `verify` (GitHub Actions), with force-pushes and deletion blocked, and no required reviews, since one maintainer cannot approve their own PRs. Cost accepted: admins can still bypass the check; the merge command never does. Revisit: if the repo gains a second maintainer.
- 2026-12-11. Decision: SK-50 moves below SK-47. Data: [bulwark#76](https://github.com/kphutt/bulwark/pull/76) adds its own mutmut 3.10.0 command, `scripts/mutate.py`, run per workspace member, and neither its body nor its comments refer to this repo's command, so no consumer waits on SK-50. Cost accepted: SK-50 stays unbuilt until a consumer asks for it. Revisit: when a repo asks to run this repo's command in its own environment.
- 2026-12-11. Dial (calibrate, then fix): the classifier's T0 size cap = 300 changed lines. Lives: `docs/designs/risk-tier-classifier.md`. Moves on: T0 PRs near the cap that later get a `fix:` PR. Adjusted by: the agent doing SK-47. Fixes when: SK-47's results merge.
- 2026-12-11. Dial (calibrate, then fix): the classifier's minimum PRs per tier = 8. Lives: `docs/designs/risk-tier-classifier.md`. Moves on: the spread of review rounds per tier in SK-47's data. Adjusted by: the agent doing SK-47. Fixes when: SK-47's results merge.
- 2026-12-11. Dial (calibrate, then fix): the classifier's fix-trace window = 14 days. Lives: `docs/designs/risk-tier-classifier.md`. Moves on: the gap between a PR's merge and the `fix:` PR that cites it, across SK-47's PRs. Adjusted by: the agent doing SK-47. Fixes when: SK-47's results merge.
- 2026-12-11. Dial (calibrate, then fix): the classifier's split-detection replay = weekly, over the last 7 days of T0 merges, and its drift replay = monthly, over the last 30 merges. Lives: `docs/designs/risk-tier-classifier.md`. Moves on: alerts and re-tiered PRs per replay. Adjusted by: the agents doing SK-46 and SK-47. Fixes when: SK-47's results merge.
- 2026-12-11. Deferred: where SK-48's review rules live. Reopens: when SK-47's results merge. Collect: which file the T0 change would edit.
- 2026-12-11. Decision: use poodle 1.4.0 (https://poodle.readthedocs.io/en/main/) as the repo's Python mutation tool, behind scripts/mutation/mutate.py. Data: Cosmic Ray made 0 mutants on the PLACE lines #67 changed and ran 27 minutes one mutant at a time on another diff; mutmut needs os.fork, so it does not run natively on Windows (https://mutmut.readthedocs.io/); poodle killed 2 of 2 on the PLACE lines on Windows 11 and on Linux, and gdmutant's ADR 0013 picked it for the same reasons. Cost accepted: poodle is a small project, so its CLI may change; the version is pinned and the command's tests pin how it is called. Revisit: when a poodle release breaks the pinned behaviour, or a repo needs a mutator poodle lacks.
- 2026-12-11. Dial (calibrate, then fix): poodle worker count = 4. Lives: WORKERS in scripts/mutation/mutate.py. Moves on: timeouts or a machine slowed past use during a run. Adjusted by: the agent running the command. Fixes when: 10 runs with no timeout and no reported slowdown.
- 2026-12-11. Decision: CI adds a full-history gitleaks scan that the local hooks do not run. Data: SK-29's row asks for a full-history secret scan; the maintainer's check-placement rule says CI mirrors the local checks plus what only CI can do; a local run took 0.9 s over 243 commits with no leaks. Cost accepted: one CI step with no local twin. Revisit: if a gitleaks pin bump turns old commits red.
- 2026-12-11. Decision: install pre-commit in CI from a hashed, wheels-only list built with uv --exclude-newer 2026-12-04. Data: the hardening baseline (--require-hashes, wheels only, 7-day cooldown); the repo had no lock for pre-commit. Cost accepted: the list is regenerated by hand until Dependabot covers it. Revisit: when Dependabot is added.
- 2026-12-11. Decision: CI runs Python 3.13. Data: the repo states no version; the dev box and scripts/mutation pin 3.13. Cost accepted: older Pythons are untested. Revisit: if the repo states a supported range.
- 2026-12-11. Decision: SK-50 goes at the top of Ready to build, then the classifier rows SK-45 to SK-47, then SK-49, SK-52 and SK-53, all above SK-16. Data: the maintainer asked on 2026-12-11 for a consumer-environment row and for the classifier rows each "right after SK-44", and for the cheaper-sync row right after the classifier; SK-50 comes first because [bulwark#76](https://github.com/kphutt/bulwark/pull/76) is open and waits on it; SK-52 is a maintainer request of 2026-12-11, made after #71's Linux proof log first omitted its commit; SK-53 is the follow-up named in #72's body. Cost accepted: SK-16 to SK-41 each wait seven rows longer, and the classifier waits one row. Revisit: when SK-50 merges.
- 2026-12-11. Decision: the classifier rows SK-45 to SK-48 and the once-a-day sync row SK-49 go in the root backlog. Data: the classifier spans repos and has no skill folder yet; SK-49's PR edits the root `AGENTS.md`, which puts it in the root backlog. Cost accepted: if SK-46 creates a skill folder, SK-47 and SK-48 move to its backlog; a change to the backlogs standard lives outside that kit's backlog. Revisit: when SK-46 merges.
- 2026-12-11. Decision: SK-51 (Catalyst and Precedent kits) sits in Needs definition with Who `maintainer`. Data: no written record yet allows publishing the two methods under MIT. Cost accepted: the kits wait. Revisit: when that record exists.
- 2026-12-11. Decision: SK-31 is archived with no PR, and SK-29 moves to Blocked. Data: `gh api repos/kphutt/skills` read back `"visibility": "public"` on 2026-12-11, which is SK-31's Done when; #72's `Closes:` line keeps SK-29 open until `verify` is a required check, and `gh api repos/kphutt/skills/branches/main/protection` returned 404 with no ruleset on 2026-12-11. Cost accepted: SK-29 waits on the maintainer. Revisit: when `verify` is required.
- 2026-12-10. Decision: SK-44 goes at the top of Ready to build, above SK-16. Data: #67 merged without the mutation proof the closed-loop merge gate asks for, because the repo has no Python mutation tool or written rule for a hand pass. Cost accepted: SK-16 and SK-15 each wait one row longer. Revisit: when SK-44 merges.
- 2026-12-10. Decision: SK-16 and SK-15 go at the top of Ready to build, SK-16 first. Data: their specs merged in #60; both are steps of the v0.1 plan, the first release this board links; SK-15's Done when needs ship-text's files, which ST-1 has not moved yet, and SK-16's needs nothing. Cost accepted: SK-7 to SK-41 each wait two rows longer. Revisit: when ST-1 merges or the v0.1 plan changes.

## Prefix registry

Every backlog in the repo, with its prefix. A prefix is used by one project only. `python skills/backlogs/scripts/check_all_backlogs.py skills` checks this table against the backlog files in the tree, then checks each backlog.

| Project | Prefix | Backlog |
|---|---|---|
| skills | SK | [skills-backlog.md](skills-backlog.md) |
| act-by-default | AD | [skills/act-by-default/act-by-default-backlog.md](skills/act-by-default/act-by-default-backlog.md) |
| comments | CM | [skills/comments/comments-backlog.md](skills/comments/comments-backlog.md) |
| readme-format | RF | [skills/readme-format/readme-format-backlog.md](skills/readme-format/readme-format-backlog.md) |
| work-audit | WA | [skills/work-audit/work-audit-backlog.md](skills/work-audit/work-audit-backlog.md) |
| ship-text | ST | [skills/ship-text/ship-text-backlog.md](skills/ship-text/ship-text-backlog.md) |
| backlogs | BL | [skills/backlogs/backlogs-backlog.md](skills/backlogs/backlogs-backlog.md) |
| make-public | MP | [skills/make-public/make-public-backlog.md](skills/make-public/make-public-backlog.md) |
| release-notes | RN | [skills/release-notes/release-notes-backlog.md](skills/release-notes/release-notes-backlog.md) |

## SKILL.md front matter evidence

Gathered 2026-11-28 for SK-37, and true on that date only. SK-37 closed with [#127](https://github.com/kphutt/skills/pull/127), whose check now reads every `SKILL.md`.

- **What each current file uses.** All five `SKILL.md` files open with the same three fields, in the same order, and no others:

  | File | `name` | `description` | `license` |
  |---|---|---|---|
  | `skills/backlogs/SKILL.md` | line 2 | line 3 | line 4, `MIT` |
  | `skills/comments/SKILL.md` | line 2 | line 3 | line 4, `MIT` |
  | `skills/make-public/SKILL.md` | line 2 | line 3 | line 4, `MIT` |
  | `skills/readme-format/SKILL.md` | line 2 | line 3 | line 4, `MIT` |
  | `skills/release-notes/SKILL.md` | line 2 | line 3 | line 4, `MIT` |

- **Where they differ.** Only in the description text, whose length runs from 254 to 404 characters. No file has `metadata`, so no skill states a version in front matter, although [the v0.1 plan](docs/plans/ship-text-v0.1-release.md) puts the version there. ship-text has no `SKILL.md` in this repo yet (ST-1 in its backlog).
- **The outside format.** [README.md](README.md) line 9 says each `SKILL.md` is "in the open Agent Skills format". This repo has not yet checked that format's fields against its own source; SK-37 starts with that.

## Backlog templates

Files named like a backlog that are templates a kit ships, not boards.

| Template |
|---|
| [skills/backlogs/assets/project-backlog.md](skills/backlogs/assets/project-backlog.md) |
| [skills/backlogs/assets/quick-backlog.md](skills/backlogs/assets/quick-backlog.md) |
| [skills/make-public/assets/make-public-backlog.md](skills/make-public/assets/make-public-backlog.md) |

## IDs moved on 2026-11-28

Rows that moved from this backlog to a skill's backlog, whole, with a new ID. Each old ID is archived here as a stub that points to the new one.

| Old ID | New ID | Backlog |
|---|---|---|
| SK-4 | ST-1 | ship-text |
| SK-6 | ST-2 | ship-text |
| SK-9 | BL-1 | backlogs |
| SK-10 | MP-1 | make-public |
| SK-11 | MP-2 | make-public |
| SK-12 | BL-2 | backlogs |
| SK-13 | BL-3 | backlogs |
| SK-17 | ST-3 | ship-text |
| SK-18 | ST-4 | ship-text |
| SK-19 | ST-5 | ship-text |
| SK-21 | ST-6 | ship-text |
| SK-22 | ST-7 | ship-text |
| SK-23 | ST-8 | ship-text |
| SK-24 | ST-9 | ship-text |
| SK-25 | ST-10 | ship-text |
| SK-26 | ST-11 | ship-text |
| SK-28 | BL-4 | backlogs |
| SK-30 | ST-12 | ship-text |
