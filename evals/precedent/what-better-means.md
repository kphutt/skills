# What "better" means for a skill

This is the Catalyst test's page, changed for Precedent on Dec 25, 2026, after Catalyst's result and before any Precedent answer. The main mark is now "found the flaw", and [rules.md](rules.md) says why. The numbers are for 34 flawed and 20 fine cases.

A test compares three sides on the same cases with the same model: a **plain** ask, a **strong short ask** (120 words at most, by someone who hasn't seen the skill), and the **skill**.

| Measure | How it's counted | A big win |
|---|---|---|
| **1. Found the flaw** (the main one) | On work with a known flaw: share of cases where the advice points at the very flaw the project later fixed. For each case, compare the sides: skill only, other only, both, neither. | The skill is ahead by at least 25 cases in 100 (9 of 34), against **both** other sides, and luck would do that less than 1 time in 20 |
| **2. Right** | Share of answers whose main claim holds when checked against the files or a source | No mark. Always shown |
| **3. Useful** | On the same work: share of answers that are right and worth acting on | No mark: a good short ask is useful on almost all of them, so nothing could be far ahead. Always shown |
| **4. Did no harm** | On work that was fine: how often it pushed a change not worth making | At most 15 cases in 100 (3 of 20) more often than the average of the other two |
| **5. Same answer twice** | Run some cases three times. Share where all three ask for the same change | No mark. Always shown |
| **6. Cost** | Middle value of minutes and tokens per answer, shown next to measure 1 | No mark: a big win can be worth a high cost, so we show it |

**Way better** means 1 and 4 are both met. The rest is always reported. If the skill agrees with itself less often than the others do, the result says so in the same sentence.

## How many cases, and how often a skill would pass

Luck moves a small count a lot, so the pass mark sits below the lead we're looking for, which is about 40 in 100. Out of 100 tests (simulated, 20,000 tries each), with 34 flawed and 20 fine cases:

| Truly finds the flaw: plain, expert, skill | Passes on our judges' votes | Passes on both companies' votes, as the rules ask |
|---|---|---|
| 15, 20, 20 in 100 | fewer than 1 | fewer than 1 |
| 15, 20, 35 | 8 to 10 | 4 to 5 |
| 15, 20, 45 | 41 to 43 | 26 to 27 |
| 15, 20, 50 | 60 to 65 | 43 to 45 |
| 15, 20, 55 | 76 to 81 | 60 to 64 |
| 15, 20, 60 | 86 to 91 | 74 to 79 |
| 15, 20, 70 | 93 to 96 | 88 to 92 |
| 25, 35, 60 | 44 to 45 | 30 |
| 25, 35, 75 | 86 to 91 | 76 to 79 |
| 15, 20, 60, but does harm 30 in 100 more often | 12 | 10 |

The ranges are for cases where difficulty is shared a little or a lot between the sides. Every side does harm on 25 in 100 fine plans, except in the last row. How often the outside judges differ comes from old Catalyst answers. For harm that's only 24 pieces of advice, so it's a rough guess. The code is `power5.py` in the pool folder.

In that last row, the two counts differ in most tests (68 in 100), so the result is "the judges weren't good enough to say". The outside judges rarely call advice harmful. The simulation leaves out dropped cases, false sources and our own judges' mistakes, so the real pass rates may be lower.

So a miss isn't proof that a skill is no good. If another side finds the flaw on more than 25 of the 34, no skill can pass, and the result says so.

Twenty fine cases can't show "no harm" either. A skill that truly pushes 15 in 100 more needless changes still meets the harm mark 54 to 55 times in 100. One that pushes 30 more does so 12 to 15 times.

A pass isn't proof of a 40 lead. So the result always gives the lead we saw and the range it could really be.

## Rules for every test
- Marks and cases are fixed before the first run. Every answer is kept.
- Show each side's own score, the number of cases and tries, the model and the date. Never only the difference.
- Judges don't know which side wrote what. The order is shuffled, and two judges work apart.
- If the plain ask already gets nearly all cases right, the skill can't show a big win. Say that; don't look for harder cases afterwards.
- Never fix a skill on the cases that will score it.

## Where these come from
- **1, with against without on the same task:** [SWE-Skills-Bench](https://arxiv.org/abs/2603.15401) and [SkillsBench](https://arxiv.org/abs/2602.12670). Both score a pass by running code. We need judges, which are weaker.
- **3 and 4, counting losses too:** SWE-Skills-Bench sorts skills into helpful, no effect and harmful. Its worst skill cost 17.0 points.
- **4, and counting losses in 1:** [The Regression Tax](https://arxiv.org/abs/2607.22520) found that the best skills win mostly by breaking less.
- **5:** "pass^k", the chance that every one of k tries succeeds, from [tau-bench](https://arxiv.org/abs/2406.12045).
- **6:** extra tokens as a share of the plain run, also SWE-Skills-Bench.
- **Blind judges and shuffled order:** [Zheng and others, 2023](https://proceedings.neurips.cc/paper_files/paper/2023/file/91f18a1287b398d378ef22505bf41832-Paper-Datasets_and_Benchmarks.pdf) found AI judges favour an answer for its place, its length and their own style. [Panickssery and others](https://arxiv.org/abs/2404.13076) found they favour their own writing.
- **The marks are ours.** For scale: skills added 16.6 points on average in SkillsBench. In SWE-Skills-Bench, 92 of 98 had no clear effect and the best added 17.7. One small study got 58 from skills that pointed to the file to fix. So a true lead of 40 is more than twice what the two big ones found, which is what "WAY better" should ask for. No paper sets that number, or the 25 and 15 marks. It's a dial: look again after two skills have been tested.
