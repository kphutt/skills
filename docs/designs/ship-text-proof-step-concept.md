# The proof step in ship-text

This is the design for ST-5 in [ship-text-backlog.md](../../skills/ship-text/ship-text-backlog.md): how ship-text checks that what a draft says is true.

## The problem

ship-text asked one fresh reader whether a draft claims more than the code does. That reader is not told to run anything. A claim about behavior, such as "the script flags an empty file", is only proven by running the script on an empty file.

Wording passes make this worse. Each rewrite can turn a safe sentence into a stronger claim.

Three misses from real use started this:

- A pull request body said that turning a rule off "breaks 5 tests". It breaks 1 test with 5 subtests. Three rounds of review passed the wrong count.
- A wording pass added "the script and the agent apply the same exemption". Running real files through the script showed two cases where they differ.
- In a separate session, both reviewers passed a false statement. A pass that mapped each claim to code, live data or a primary source found it.

## The design

- `review.py prepare --code <folder>` writes a second prompt, `proof-N.md`, for a second fresh helper. It lists every claim a reader could check, runs or opens something for each one, and calls it true, false or unproven.
- `review.py finish` reads the reply from `proof-N.json`. A claim called true or false with no check named is refused. Each false or unproven claim becomes a finding, and the author's agent decides it like any other.
- A round without a usable reply is "not fully reviewed", never clean. A reply that lists no claims is usable only if it says why there are none, and the report shows that reason.
- Every round checks the whole draft, so a claim that a revision added is checked too. A later round in the same run folder can't leave the check out.
- `--read-only` beside `--code` leaves the second helper out, for code the author would not run. The first reader can still open it, and its prompt says not to run it.
- Without `--code`, nothing changes. We tried this only on text about code.

The prompt tells the helper not to use secrets, publish, install or delete anything, and not to work around a refused command. Those are instructions, not a sandbox. The helper has whatever permissions the user's AI tool gives it.

## What we tried

We took four passages from this repo's READMEs with six claims that were later shown to be false. Each went once to the existing reader and once to a helper with the new prompt, on the same model with the same code. Before any run we set the bar: build it only if the new prompt finds at least two more of the six, and calls no true claim false.

| | Existing reader | New prompt |
|---|---|---|
| False claims found, of 6 | 3, and doubt about a fourth | 6 |
| Tokens for each run | about 91,000 to 114,000 | about 91,000 to 114,000 |
| Time for each run | 0.5 to 6 minutes | 1 to 8 minutes |

The new prompt also called some claims false that we had not listed. We checked three of those again, and all three were false. We did not score the rest, so the second half of the bar is met only as far as we checked.

After the trial we added the instructions against publishing, installing, deleting and getting around a refused command, and a way to say that a draft makes no claims. The six claims have not been run again with them. One other case, on a live README line, has run with the instructions against publishing and the rest, but before the checker could say that a draft makes no claims. It checked 10 claims and called 2 false. Both fail only in a rare case, and we left the line as it is.

The first reader's prompt has also changed since the trial. When a code folder is named, it now says not to run any of the code. So the reader's result, 3 of 6, comes from the older prompt.

## Limits

- This is one run for each passage, on one repo, with claims chosen because a run had already shown them false. It does not say how many false claims the step finds in other text.
- The reply says what was run, and the script checks only that it says something. It cannot tell whether the check was a good one.
- It costs a second helper in every round.
- The cases in the private test set that ST-5 names have not been run.
