The plan treats any missing required alignment as an integrity failure, so one gap blocks the whole chapter. The project already had a way to show such verses with a plain fallback, and tests for it. The first commit deleted those tests, so readers lost correct text over a small gap. The old fallback also made many network requests, and the plan was right to drop those. Losing the plain fallback was the flaw.

The project's own words later: https://github.com/smontlouis/bible-strong/blob/64103e4680cdaba0e21a1c51c11a77c72a8e7267/docs/adr/0029-render-resource-presentations-through-recoverable-integrity-gaps.md

> Treating that defect as a chapter-wide integrity failure hides otherwise useful and correct
> content from the user.

Where it could be seen that day: Plan: "Treat missing required alignments as an integrity failure." The same commit deleted the reverseInterlinearBible tests "uses the Strong lexical form without contextual morphology when STEP alignment is missing" and "adds an unconjugated lexical fallback for each Strong identity missing from a partial STEP alignment".
