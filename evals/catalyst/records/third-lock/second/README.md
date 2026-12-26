# Does the tool change the advice?

Written Dec 24, 2026, before any run here was compared. These runs never count toward the score.

**What runs.** The first three of the ten repeated cases, in name order, each side once, through promptfoo with the same asks, model and files. `second.py` makes the runs. Sharing and usage reports are off.

**What is compared.** For each of the nine pieces, a judge says whether promptfoo's main change is the same as in counted run 1. The same judge says the same of counted runs 1 and 2, so we know how often one tool agrees with itself. `compare.py` does this, after the short forms are made.

**What it means.** If promptfoo matches run 1 on at least three fewer pieces than run 2 does, we say the tool may matter. If not, promptfoo added nothing and is dropped.

**If one can't be compared.** When one of the three cases was dropped, lost its repeats or broke, there is no comparison, and we say so.

**Known limit.** promptfoo doesn't show what Claude Code loaded, so the check for a clean session can't be made here.
