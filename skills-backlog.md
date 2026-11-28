<!-- backlog-format: 3 -->
# skills backlog

Open work for skills. Closed work is in [skills-archive.md](skills-archive.md). Facts git can't show are in [skills-notes.md](skills-notes.md). The rules for this file are at the [bottom](#how-this-file-works).

## Links

- Repo: https://github.com/kphutt/skills
- Board: this file
- Plan for the first release: [ship-text v0.1](docs/plans/ship-text-v0.1-release.md)
- Ask for work: [open an issue](https://github.com/kphutt/skills/issues/new/choose)

Next ID: SK-37

## In progress

| # | Item | Who | Description | Next step | Done when |
|---|---|---|---|---|---|
| SK-1 | Start the backlog | agent | The three files, seeded with the open work from the old all-skills and ship-text boards. | Merge the seeding PR | The three files exist and the check script exits 0 on `main` |
| SK-2 | Add a commit gate to the make-public kit, and run it on this repo | agent | It scans the staged changes and the commit message for secrets, private paths, personal addresses and private terms, so history meets the public bar from now on. The terms file's path comes from `PUBLIC_READINESS_WORDS`, and the gate refuses a commit while it is unset. | Fix the open review findings, then merge. Blocks SK-4, SK-11, SK-14 | A commit that adds a private path, a personal email or a test secret is refused, and so is one made with `PUBLIC_READINESS_WORDS` unset |

## Blocked

| # | Item | Who | Description | Next step | Done when | Since |
|---|---|---|---|---|---|---|
| | Nothing blocked | | | Waiting on: ... | | YYYY-MM-DD |

## Ready to build

| # | Item | Who | Description | Next step | Done when |
|---|---|---|---|---|---|
| SK-3 | Write the four specs the v0.1 plan needs before any build work | agent | The skill checklist, one version number, the skipped-reviewer report and the always-public check each need a short spec first ([v0.1 plan](docs/plans/ship-text-v0.1-release.md), step 1). | Write the specs in `docs/designs/`. Blocks SK-15, SK-16, SK-17, SK-18 | Each spec is in `docs/designs/`, and none of SK-15 to SK-18 still waits on a spec |
| SK-36 | Write the repo README in the readme-format order | agent | There is no README yet, so the repo page has nothing to show. The readme-format kit sets the sections and their order. | Write it from the readme-format template | Every required section from the readme-format kit is present, in its order, and every command in it has been run |
| SK-4 | Move ship-text's skill files into this repo | agent | Its `SKILL.md`, its round script and its lint styles, with private paths, incident references and tracker IDs removed (v0.1 plan, step 7). The test set stays out until each case is rewritten. | Move the files once the commit gate is on `main`. Blocked by SK-2 | The files are here, and the readiness script and the secret scan are clean on full history |
| SK-5 | Package once, install anywhere | agent | One folder per skill in the open Agent Skills format, the version in its `metadata` field, and a format check on every push (v0.1 plan, step 2). Any kit already here can be the trial folder, so the trial does not wait for SK-4. | Run the plan's trial: load one unchanged, valid folder in two AI tools and run it | One kit installs with one command in two AI tools |
| SK-6 | Run ship-text's reviewers inside the user's own AI tool | agent | Two fresh-context reviews with no outside tools installed, and no outside-reviewer code in the public copy (v0.1 plan, step 3). | First run the plan's dev-split comparison of the in-tool pair against the outside pair; if the in-tool pair catches about 20% fewer fix cases or blocks more keep cases, the maintainer picks the next step | A run with no outside tools installed still gets two reviews |
| SK-7 | Give readme-format, backlogs, comments and release-notes the component shape make-public uses | agent | Each whole kit is one component, with one Needs, Adds, Check and When to use it block near the top. One shape lets every kit be checked the same way. | Add the block to each of the four READMEs | Each of the four READMEs has that block |
| SK-8 | Store every text file with LF line endings | agent | Add a `.gitattributes`. Two make-public files are stored with CRLF and one with mixed endings today (`git ls-files --eol`, 2026-11-28). | Add the file and renormalize | `git ls-files --eol` shows `i/lf` for every text file |
| SK-9 | Make the backlogs kit agree with itself on columns | agent | Its rules say every open table has the same columns, but its Blocked table adds a Since column. | Reword the rule or the template so they match | The rule and the template say the same thing |
| SK-10 | Reword make-public's license text as advice to the reader | agent | "The choice is still open" reads as if the kit's author has not decided, when the kit means the reader should pick. | Reword the three places it appears: `skills/make-public/README.md` lines 38 and 292, and `skills/make-public/assets/make-public-backlog.md` line 14 | The LICENSE component, "Choosing the license" and the license row in `assets/make-public-backlog.md` each tell the reader to pick one and record why |
| SK-11 | Fold the fixes from make-public's first real run into the kit | agent | Running the kit on this repo showed missing steps and wrong Done when lines in its README and its backlog rows. The list is in the Done when. | Apply them, with the Commit gate component describing SK-2's script. Blocked by SK-2 | The kit has a Commit gate and a Repository page component; the tracker-ID scrub says to list real prefixes, not a generic pattern; with history kept, a scrub closes when every remaining finding is history-only and accepted; the employer-name row's Who is `maintainer`; rows the repo already meets go straight to the archive; and the going-public checklist stays out of the repository |
| SK-12 | Use `<PREFIX>` for every example ID in the backlogs kit | agent | One example in the input table of HOW-TO-START's Check section breaks the kit's own rule to never borrow a real prefix for an example ID. | Replace it with a `<PREFIX>` ID | `git grep -nE '\b[A-Z]{2,3}-[0-9]+\b' -- 'skills/backlogs/*.md'` prints only names that are not IDs, such as `UTF-8`. The test file's made-up prefixes are out of scope |
| SK-13 | Name no hosted tracker product in the backlogs skill's description | agent | The `description` in `skills/backlogs/SKILL.md` names one product where "another tracker" says the same thing. | Reword the description | The description names no tracker product |
| SK-35 | Add `CONTRIBUTING.md` and a PR template that show the `Closes:` line | agent | The backlogs kit's setup Check wants the `Closes:` format in both, and neither file exists yet. | Write both files | `git grep -n 'Closes:' CONTRIBUTING.md .github/pull_request_template.md` finds the line in both |
| SK-14 | Run the backlog check in this repo's commit gate | agent | `python skills/backlogs/scripts/check_backlog.py skills SK .` should fail a commit that breaks the board, not only a review. | Add the hook to the gate's config. Blocked by SK-2 | A commit that breaks `skills-backlog.md` is refused |

## Needs definition

| # | Item | Who | Description | Next step | Done when |
|---|---|---|---|---|---|
| SK-15 | Write the checklist every skill must pass | agent | A README that opens with a before and after, a status line, tests, a measured result and a license. | Build it from its spec. Blocked by SK-3 | The checklist exists and ship-text passes it |
| SK-16 | Keep one version number per skill | agent | Fail a test when any file that states the version differs from it. | Build it from its spec. Blocked by SK-3 | A mismatched version fails the test suite |
| SK-17 | Report a skipped reviewer in the first line of ship-text's report | agent | A run that lost a reviewer must not open with a clean summary (v0.1 plan, step 4). | Build it from its spec. Blocked by SK-3 | A run with a missing reviewer cannot open with a clean summary |
| SK-18 | Treat every ship-text draft as public | agent | An always-on check that flags personal email addresses, other personal data, private paths, tracker references and the names of private people (v0.1 plan, step 5). The one exception is the maintainer's own content in a repo the maintainer has marked private by design. | Build it from its spec. Blocked by SK-3 | Each kind of leak in a test draft is flagged, and the exception case passes |
| SK-19 | Prove every fact in a ship-text draft | agent | Before round 1 and after each revision, list every number, name, date, link, version and "X does Y" statement with the command, file and line, or source that proves it. In real use, every false sentence that got through was a claim nobody had run against the code. | Write the spec from the [proof-step concept](docs/designs/ship-text-proof-step-concept.md) | Every false fact in the train and dev drafts shows up as a false row, and no keep draft is blocked |
| SK-20 | Write commit messages that report what was done, what could not be done, what comes next and the version | agent | Typed commits such as `feat:` and `fix:`. The release-notes kit already sends commit messages to a `/commit-message` skill that this repo does not have yet. | Write a spec | The commit check rejects a message missing any of the four |
| SK-21 | Keep ship-text's output short, with the context its reader needs | agent | The `first-read` and `flow` questions ask about both failures, too terse to follow and padded, so an expert and a newcomer can both read it. | Write a spec and golden cases for both failures | The terse cases and the padded cases in train and dev each fail, and the keep cases pass |
| SK-22 | Review the edits ship-text makes after its last round | agent | A late edit is never reviewed today. | Write a spec | The report shows a review of each late edit, or lists it as unreviewed |
| SK-23 | Set a length budget for each kind of text | agent | A release note and a PR body need different limits. | Write a spec | The lint flags a draft over its budget |
| SK-24 | Decide whether a code-blind reviewer's unchecked claims count as findings | maintainer | Recommended: no, because the proof step (SK-19) checks those claims instead. | The maintainer decides | A round with only unchecked claims can end clean, and the claims appear in the proof table |
| SK-25 | Decide whether to merge ship-text's playbook rules into fewer | maintainer | The old ship-text board recorded 53 rules. Recommended: merge them, because a reviser applies only the rules it remembers. | The maintainer decides | The playbook is shorter and every test case still scores the same or better |
| SK-26 | Score ship-text against its bars | agent | A published score needs more cases first. The old ship-text board set the bar at 20 fix and 15 keep cases per scoring set, from 8 or more threads. | Add cases until each scoring set has enough | A scored result is published with the test set it used |
| SK-27 | Measure each skill against no skill at all | agent | Run the train and dev cases with and without the skill, and tune its description so it starts when it should. Anthropic's open-source skill-creator already runs each case with and without the skill (`skills/skill-creator/SKILL.md:169-185` in anthropics/skills at e4bb5d9), and this repo uses it during development only, so users never need it. | Write a spec once SK-26 has enough cases | A report shows each skill's score with and without it, and how often it started on the prompts that should start it, and a test fails if any published skill file depends on the benchmark tool |
| SK-28 | Flag a stale backlog | agent | The old boards had a Reviewed date to check; the three-file format has none, so stale needs a new definition. | Write a spec that says what stale means here | A check that runs on every push fails a stale backlog |
| SK-29 | Run every check on every push | agent | Lint, tests and a full-history secret scan, locally and in CI, because the repo will be public (v0.1 plan, step 8). | Add the workflow with the switch to public | A failing check blocks a merge |
| SK-30 | Publish ship-text | agent | It installs with one command, in the layout SK-5 sets. | Write a spec once SK-5 is done | ship-text installs with one command |
| SK-31 | Make the repo public | maintainer | The last step of the v0.1 plan, after a full-history secret scan. | The maintainer gives the go-ahead | The repo page shows the README and this board |

## Not doing

- A separate copy of a skill for each AI tool. One folder in the shared format.
- A hosted service. The skills run on the user's own machine, inside their AI tool.
- ship-text posting the text. A person always makes the final call.
- A switch to skip ship-text's lint. A skip switch is a bypass.

## How this file works

<!-- backlog-rules v2. -->

- One writer. Only the maintainer's backlog-sync PRs (titled `chore(backlog):`) edit this file, the archive and the notes. The backlog step runs from `main` after merges, as its own small PR, one at a time. Feature PRs, contributor PRs included, never edit these three files.
- Closing. A PR names the item it finishes with a `Closes: SK-12` line in its body, or `Closes: none`. After merge, the backlog step moves the row to the archive with the PR, the commit and, once a release contains it, the version.
- IDs. Every item has a permanent ID that is never reused. The `SK-` prefix keeps GitHub from reading it as an issue or PR number. Only the backlog step assigns IDs, from the `Next ID` line near the top of this file, and raises it in the same commit.
- Order. A row's position is its order. The next item is the top row of In progress, or else the top row of Ready to build.
- Sections are status. In progress: one of our own open PRs, draft allowed, carries the item's `Closes:` line. Blocked: waiting on something named in Next step, since the date in Since. A row that reads "blocked, then only if X" is a decision, not a wait: it goes in Needs definition with Who set to the person who decides. Ready to build: defined, with a Done when. Needs definition: not yet ready to build.
- Work with no PR, such as a settings change, stays in Ready to build until the backlog step archives it. A settings row closes only after the setting is read back.
- Who. Whoever must act now. `agent`: any agent may pick it up. `maintainer`: it needs the maintainer, for example a secret, an account setting or a call on taste. A row set to `maintainer` only for a policy decision goes back to `agent` once that decision is written down, for example in AGENTS.md.
- Row bar. A Description is at most two sentences: what the item is and why it matters. Detail goes in the linked issue or decision record, or in the notes file when the row has neither. A Next step names the condition to check, not a snapshot of today: "update the branch if it conflicts with main", not "it is behind main".
- Public. This file is public. It never holds an unfixed security issue, a private link, personal data or a local path. People appear only by @handle.
- Seeding. A backlog PR from `main` may add or re-plan many rows at once. It follows every other rule here.
- Asking for work. Open a GitHub issue. Accepted issues become rows that cite the issue number. The board holds planned work: ours, plus accepted issues.
- Outside pull requests. An outside PR never edits a row while it is open. At merge, the maintainer's squash message adds `Closes: SK-12`, and the next backlog step archives the row with the PR and credits the @handle. Before starting a row, check for an open PR that links its issue, and review that PR instead. Open PRs are reviewed before the board's next item.
