# work-audit

Kind: playbook

Check finished work for what review missed, and report it. The work is usually a run of PRs that already merged with clean reviews, plus the docs, backlog rows and merge records they changed.

Why: one audit of seven merged PRs, each with a clean review, confirmed 13 real defects. A page said a plan was built when none of it was. A page offered a platform the code refuses to run on. Merge records cited empty review links. One merge record said nothing was weakened, while its own PR body listed two weakened checks.

## Rules

1. Read only. Use `git fetch`, `git show origin/<branch>:<path>`, `gh pr view` and `gh pr diff`. Never check out, stash, reset, edit, push, comment, reply to a thread or write to a tracker. Rerun a repo script only when it is cheap and writes nothing outside a temp folder.
2. Report, don't fix. Proposed wording goes in the report, never in the repo.
3. Judge every finding against the source yourself. Mark it **confirmed** (you saw the evidence) or **plausible** (likely, not proven). Drop what you cannot back.
4. A check you could not run is listed under "Not checked", never reported clean.

## Before you start

1. List the scope: the PRs, commits and other actions in range (messages sent, files written, worktrees removed). Confirm the PR list with `gh pr list --state merged` and the history, and add anything missed.
2. Read the repo's rules: `AGENTS.md`, the contributing guide, the backlog files, and wherever its merge-gate rules are written.
3. Load the private terms. They live outside the repo, in the file named by the `PUBLIC_READINESS_WORDS` environment variable, in the format the commit gate reads (the docstring of make-public's `scripts/commit_gate.py`): one term per line, `#` lines are comments, and a line starting `re:` is a case-sensitive regular expression. `public_readiness.py --words` reads a `re:` line as plain text, so check 4 passes each `re:` pattern to it as `--id-pattern` too. It also keeps a byte order mark that the commit gate strips, which hides the first term, so check the file starts without one before passing it to `--words`. If the variable is unset or the file cannot be read, the private-term check is "not checked". `public_readiness.py` prints each match and the line it is on, and `--id-pattern` puts the pattern itself on the command line, so keep that command and its output out of anything shared. Never print a matched term in the report; give the file and line only.

## The checks

1. **Claims against code and data.** Recompute every number, count, rate and date from the repo's own data and scripts. Check every "X does Y" against the code that does it, including which platforms it runs on and which flags it needs. A command that is a dry run by default does not "run one".
2. **Tests.** For each changed test, ask whether it still tests the same thing. Look for removed asserts, wider tolerances, new skips, smaller counts, narrower scope, and tests moved to a stage that runs less often. A weakening the PR body does not name is a finding.
3. **Merge gate.** Check each merge against every proof the repo's gate asks for, in whatever record the repo keeps of a merge, such as a merge comment or the squash commit body. Where the rules ask for them: the record names the head SHA that merged; every cited link resolves and points at what it claims, and an empty link is a finding; the review covers that head, or a re-check the rules allow; no thread is unresolved; a section listing what review caught is there when review found something. Every statement in the record agrees with the PR body: a record saying "nothing weakened" beside a body that lists a weakened check is a finding.
4. **Public text.** Search every added line, PR title, PR body and commit message for the private terms (plain terms ignoring case, `re:` lines case-sensitive), employer or company names, private tool names, mentions of hiring or an audience, private local paths, the machine's name, and tracker IDs where the repo bans them. For full history and PR text, also run make-public's `public_readiness.py` with `--words`, `--github`, and one `--id-pattern` per `re:` line (the pattern without its `re:` prefix). Report a hit outside the scope as a loose end.
5. **Docs against code.** Each changed doc's claims match the code. Every relative link and anchor resolves. A cited source says what it is cited for. No doc contradicts another doc, the README or the backlog. The title promises only what the page gives.
6. **Backlog.** Rows the work finished are archived. No row calls something missing that now exists, or built that is not. A decision written only in a PR body is flagged for the notes file.
7. **Prose.** Give each new or much-changed page to fresh-context reviewer personas: a naive first reader, a style reviewer, and a code-accuracy reviewer where the page describes code. Add an outside reviewer when one is set up. Judge each item yourself. Each item gives the quote, `file:line`, what goes wrong, and proposed wording. Group them: sharp idea buried, imprecise, unclear, and terms (one thing with several names, one name for several things, a term not explained at first use).

## The shortening pass

Goal: the same facts in far fewer words. Run it on each new or much-changed page, on PR bodies, and on this audit's own report.

1. Count the words before: `python -c "import sys; print(len(open(sys.argv[1], encoding='utf-8').read().split()))" FILE`.
2. Set the target: at most half the words, counted over the whole text. Text moved into a fold still counts. A layered rewrite can shrink what a reader sees first and still grow overall.
3. List every fact first: each number, name, date, link, limit and "X does Y".
4. Propose the shorter version in the report. Until ship-text's long-doc method (row ST-13 in [its backlog](../ship-text/ship-text-backlog.md)) ships, cut only what is said twice, hedges said more than once, setup before the point, and provenance repeated in the body. When ST-13 ships, use its techniques instead; this kit keeps only the count, the target and the fact check.
5. List the facts again from the proposal and compare. A dropped fact fails the proposal. Dropping a stale or wrong fact is its own finding, never a side effect of shortening.
6. Report one line per text: words before and after, percent cut, target met or not, and facts dropped (should be none).

## The report

Return it to the caller. Write it to a file only when asked, and never inside the audited repo.

1. **What was done:** one line per item, with full PR URLs.
2. **Findings, worst first:** confirmed or plausible, what is wrong, where (`file:line` or PR), the evidence, and a fix. End with one "Checked and clean" line naming what passed.
3. **Prose and shortening:** the prose items by group, one line each, then the shortening counts.
4. **Loose ends:** what is still open.
5. **Not checked, and why.** The private-term check goes here when it did not run.

Keep the report to the length the caller asked for. Run the shortening pass on the report before handing it in, and give its word count on the last line.

## Credits

The prose pass borrows the reviewer-persona idea from the reviewers in Elephant Goldfish Model (EGM), an open-source plugin for AI coding tools, and the outside-reviewer round from ship-text, which uses Codex. The wording here is this kit's own.
