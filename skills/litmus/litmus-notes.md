<!-- backlog-format: 3 -->
# litmus notes

What git can't show: facts that are neither a decision (those go in `docs/decisions/`) nor a how-to (those go in `AGENTS.md` or `CONTRIBUTING.md`). Written only by the backlog step.

- **The method was about 9,900 words in its private home on 2026-11-29.** About 2,500 were general, 5,000 were examples that cite private details and 2,500 were private. A public copy would be about 3,000 to 3,500 words, mostly the review steps and the replay runbook. The lessons file was the largest part, about 4,400 words, mostly incident history.
- **In the 150 most recent reviewed PRs, 82% of findings were acted on.** That sample, from 2026-11-28 to 2026-11-30, held 376 inline findings: 3 P1 (all acted on), 100 P2 (90%) and 273 P3 (80%). Another 8.5% were deferred, mostly because the review hit its round cap. 13 PRs had no findings. Of 10 dismissed findings, none was clearly a false positive. Counted on 2026-11-29 from about 1,000 reviewed PRs in total.
- **Acted on does not mean right, and misses were not measured.** The fixes came from agents that tend to apply every finding, and the sample is not random. Measuring misses needs a replay of past PRs with known defects planted in them.
