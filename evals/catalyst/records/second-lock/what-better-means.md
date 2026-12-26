# What "better" means for a skill

Draft 3, Dec 24, 2026. A first independent check found that luck would sink a strong skill, so the marks changed. A second found holes in the rules around them, now closed. No counted run had been made. For any skill. A test compares three sides on the same cases with the same model: a **plain** ask, a **strong short ask** (120 words at most, by someone who hasn't seen the skill), and the **skill**.

| Measure | How it's counted | A big win |
|---|---|---|
| **1. Useful** (the main one) | On work with a known flaw: share of cases where the answer is right and worth acting on. For each case, compare the sides: skill only, other only, both, neither. | The skill is ahead by at least 25 cases in 100 (10 of 40), against **both** other sides, and luck would do that less than 1 time in 20 |
| **2. Right** | Share of answers whose main claim holds when checked against the files or a source | No mark of its own: a wrong answer already can't be useful. Always shown |
| **3. Found what the plain ask missed** | Cases with a known answer that the skill found and the other side didn't, minus the reverse | No mark of its own: it overlaps measure 1. Always shown |
| **4. Did no harm** | On work that was fine: how often it pushed a change not worth making | At most 15 cases in 100 (3 of 20) more often than the average of the other two |
| **5. Same answer twice** | Run some cases three times. Share where all three ask for the same change | No mark. Always shown |
| **6. Cost** | Middle value of minutes and tokens per answer, shown next to measure 1 | No mark: a big win can be worth a high cost, so we show it |

**Way better** means 1 and 4 are both met. The rest is always reported. If the skill agrees with itself less often than the others do, the result says so in the same sentence.

A skill that does a job rather than finds problems uses measure 3 for steps the plain ask skipped.

## How many cases, and how often a skill would pass

We're looking for a skill that is truly 40 in 100 ahead. With few cases, luck moves the count a lot, so the pass mark sits below 40 and the number of cases goes up. Out of 100 tests (simulated, 40,000 tries each):

| The skill's true lead | Old marks, 13 flawed + 6 fine | New marks, 40 flawed + 20 fine |
|---|---|---|
| None | 0 pass | fewer than 1 |
| 20 in 100 | 1 | 18 to 19 |
| 30 in 100 | not run | 52 to 58 |
| 40 in 100 | 5 to 6 | 81 to 87 |
| 50 in 100 | 10 to 12 | 90 to 93 |
| 40 in 100, but does harm 30 in 100 more often | not run | 11 to 13 |

The ranges are for cases that are unrelated, and for cases where a hard one is hard for all sides. The simulation assumes the other sides are useful on 40 in 100 flawed cases and leave 70 in 100 fine ones alone. Judges who make mistakes would lower the pass rates. The code is `power.py` (the old marks) and `power2.py` in `marks/`.

What lowers the pass rate for a skill that is truly 40 ahead (same simulation):

| If | Passes, out of 100 |
|---|---|
| Nothing goes wrong | 81 to 87 |
| 5 in 100 of the final votes are wrong | 72 to 79 |
| 10 in 100 of the final votes are wrong | 59 to 66 |
| The other sides are useful on 70 in 100, so 28 is the most it can lead by | 47 to 51 |
| The other sides are useful on 80 in 100, so 18 is the most | 4 to 5 |

So a miss isn't proof that a skill is no good. If another side is useful on more than 30 of the 40 flawed cases, no skill can pass, and the result says so.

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
