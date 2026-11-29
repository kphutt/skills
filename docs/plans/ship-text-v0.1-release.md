# Plan: release ship-text v0.1

## Goal

A first public release of ship-text that a stranger can install in their own AI tool and run on a draft. Every claim in the README must be one we can prove. v0.1 is about being portable, honest and safe to publish. It does not try to be complete.

## Where things stand

- The skill (`SKILL.md` and `review.py`) and its Vale styles live in a private toolkit repo. It runs in one AI tool, and it needs two outside AI reviewers installed.
- This repo holds the backlogs and the proof-step concept. It is local only, with nothing pushed.
- The test set is built from real review threads. It may hold other people's words and names.

## In v0.1

Each step names the row it comes from: an `SK-` row in the [root backlog](../../skills-backlog.md) or an `ST-` row in the [ship-text backlog](../../skills/ship-text/ship-text-backlog.md).

0. **Keep the history public-ready from the first commit** (SK-2). The repo goes public with its full git history, never a fresh-history copy. So every commit has to meet the public bar when it is made. A pre-commit hook runs the secret scan and the leak check on each commit.
   The backlogs, this plan and the design docs in `docs/designs/` are public too. The proof-step brief is committed there only after its private paths are removed. They stay public-quality boards, and the backlog step moves each finished row to the archive.
1. **Settle the open decisions and write the missing specs** before any build work, so no agent stops to ask. Decision: run reviewers inside the user's own AI tool. The repo name and the license are settled (SK-34). SK-15, SK-16, ST-3 and ST-4 each need a short spec first (SK-3). The decisions on code-blind reviewers and on merging playbook rules (ST-9 and ST-10) wait for v0.2.
2. **Package once, install anywhere** (SK-5 and SK-16). Ship one folder in the open Agent Skills format (agentskills.io): `SKILL.md` plus `review.py` under `scripts/`. The version goes in the spec's `metadata` field, so there are no per-tool manifests to keep in sync. Add `skills-ref validate` to the push checks. The README lists each tool's skills folder as an install target. The only per-tool work is checking that each tool can start a fresh-context reviewer, since the spec does not cover that. List only the tools that pass as supported. Before adopting this, load one unchanged, valid folder in two tools and run a sample draft. Keep a wrapper only for a tool that fails.
3. **Reviewers inside the user's AI tool** (ST-2). Two fresh-context reviews run with no outside tools installed. The public copy has no code for the outside reviewers: no tool names, flags, default models or tool-specific timeouts. That code stays in the private copy. Before cutting it, run the dev split once with the in-tool pair and once with the outside pair. If the in-tool pair catches about 20% fewer fix cases, or blocks more keep cases, that is a decision for the maintainer: either add a generic "external reviewer command" setting that names no product, or accept the drop.
4. **Report a skipped reviewer in the report's first line** (ST-3). A run that lost a reviewer can't open with a clean summary.
5. **Treat every draft as public** (ST-4). Widen the leak check to cover personal emails, other personal data, private paths, tracker references and private people's names.
6. **Make Vale a stated requirement.** The lint needs the Vale binary. The README says how to install it, and the skill stops with a clear message when Vale is missing. There is no switch to skip the lint.
7. **Move the files into this repo and scrub them** (ST-1). Remove private paths, incident references and tracker IDs from the playbook and the code. The test set does not ship until each case is rewritten so it holds no third-party text or names. Until then the tests that need it stay local.
8. **Meet the repo checklist** (SK-15 and SK-29). The README opens with a before and after and a status line, and makes no quality claim until the skill has been scored. Add a license, tests, and checks on every push: the lint, the tests and a full-history secret scan, run locally and in CI because the repo will be public.
9. **Review the release itself.** Run the README and release notes through ship-text. Set up the pre-merge reviewer for this repo and confirm its trigger fires.
10. **Go public, with the maintainer's explicit go-ahead** (SK-31). Run a full-history secret scan first. Then make the repo public, tag `v0.1.0` and write the release notes.

## Not in v0.1

- The proof step (ST-5). It goes through its formal design next and ships as v0.2. Code-blind reviewer claims (ST-9) wait for it.
- Short-and-flowing checks and length budgets (ST-6 and ST-8), and reviewing late edits (ST-7).
- Merging the playbook rules (ST-10).
- A published score (ST-11). That needs more test cases first.

## Done when

- In each of two AI tools, a clean machine with only that tool and Vale installed can install the skill with one command and get two reviews of a sample draft.
- The repo's full history passes the secret scan. No file and no past commit names a private path, tracker ID, private person or other product.
- Every claim in the README can be proven with a command or a file in the repo.

## Open questions

- Which AI tools load the shared skill format today? Step 2 answers this, and the README lists only the ones that were tested.
- Should the proof step (ST-5) be in v0.1 instead? It needs a formal design and a build first. Leaving it out means v0.1 can ship sooner and proves the install layout that later skills reuse.
