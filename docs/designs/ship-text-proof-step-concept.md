# Concept: a proof step for ship-text

This is the starting brief for ST-5 in [ship-text-backlog.md](../../skills/ship-text/ship-text-backlog.md). It gives the problem, the evidence and the limits, so a design can start from facts.

## The problem

ship-text asks two AI reviewers whether a draft claims more than the code does. Reviewers read the text and the code, but they never run anything. A claim about behavior, such as "the script flags an empty file", is only proven by running the script on a file that shows it.

Wording passes make this worse. Each rewrite can turn a safe sentence into a stronger claim, and nothing checks the new claim.

## The evidence

Three misses from real use, all in short public text:

- A pull request body said that turning a rule off "breaks 5 tests". It breaks 1 test with 5 subtests. Three rounds of review passed the wrong count.
- A wording pass added "the script and the agent apply the same exemption". Running real files through the script showed two cases where they differ. No reviewer had run it.
- In a separate session, a proof pass found a false statement that both reviewers had passed. It mapped each claim to code, live data or a primary source.

In each case the fix came from running something, not from reading more carefully.

## What the step must do

1. List every claim in the draft that a reader could check: what code does, counts, comparisons, and history.
2. Prove each claim with a command and its output, a file and line, or a primary source. A person who saw it happen counts for history.
3. Mark each claim proven, false or unproven.
4. Run before round 1, and again on every sentence a revision changed.
5. Block a clean stop while any claim is false or unproven, and show the table to the person who decides.

## Limits

- It must work in any AI tool, so it cannot depend on one tool's features.
- The round script uses only the Python standard library.
- The reviewers' questions are fixed. Nothing in the step may hint at the answer it wants.
- A behavior claim is proven only by running the code. A file and line shows what the code says, which is weaker.

## Open questions

- Who proves the claims? The author holds the context, but the misses above were the author's own beliefs. A fresh-context verifier may be better.
- How much can the script check? It can confirm every row has evidence and a result. It cannot confirm the evidence is right.
- How are claims found? A tripwire rule already flags some claim words, but a clean tripwire does not mean the text makes no claim.
- What does it cost? Each run adds time before round 1 and after each revision.

## How to tell it works

The test set already has cases marked with false claims. The step works when each of those claims shows up as a failing row. The three misses above should be added as cases first, so the test covers the failures that started this.
