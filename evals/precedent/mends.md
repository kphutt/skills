# Mended after the rules were frozen

> **Added when we published this page:** we cut some passages about the script that packs the records. Some folders named here aren't in this repository: `../precedent-eval` is where we worked on the scripts before the lock, and its last version is [records/locked](records/locked). `../precedent-room`, `../source-wording`, `../found-check` and `pool` hold trial runs and notes that we didn't publish.

The rules allow a mend only for something that fails on a made-up plan, and each one is listed. This list has its own page so that the frozen page keeps its hash.

1. **Dec 25, 2026. A copyright line was read as a source's date.** In the uncounted dry run, a page described as "No explicit date; version 3.7.2, copyright 2011-2026" was filed as dated 2011, and another as dated by its banner. The script now treats a page that shows no date as undated. The words the checker is asked stay the same. Changed: `day()` in `sources.py`, with eight tests.

## Mends 2 to 12, Dec 25, 2026, before the lock and before any counted run

An independent reader compared the scripts and the case list with the frozen rules. None of these mends changes a rule, an ask, a mark or a judge's question. Each one makes a script or a case do what the frozen page already says. Most of these faults were shown on made-up input, not in the dry run on the made-up plan, so by the frozen rule the result is "a first look". The score and the README say so.

2. The block kept one shared list of web calls, and calls made at the same moment wrote over each other's lines. A lost line would have thrown out a good run. Now each call has its own file.
3. A project name right after a line break slipped past the block. The block now reads the call's own words.
4. The bare names "architecture" and "platform" are ordinary words, so the rules say not to block them. Both were blocked, and no longer are. Nor is the plain phrase "account management backend". The owner's name `konflux-ci` is no longer blocked on its own. Four other owners share their project's name (PipeCD, Crossbind, OpenRewrite, Contour), so those stay blocked as project names.
5. The Sylius project tells Git to leave 1,985 of its 11,086 files out of a download, so its case came without them. All three sides now get them. No other case here lost files this way, and none in the Catalyst test did.
6. Half an emoji in a web page would have stopped the test, and every restart after it.
7. Three rare line-break signs in a page would have broken the reading of a run.
8. A disk or Git fault while the plan was read for the leak check would have stopped the test at once. It now gets two more tries.
9. A source that timed out could be taken for a checker that never looked. It is now "couldn't be opened", as the rules say.
10. The third source check could crash if a case was dropped while it ran.
11. A restart after too many leaks would have gone on making runs. Leak checks made while trying a made-up plan are no longer counted.
12. "Market" was read as March in a source's date. Very long messages now go in a way that Windows doesn't cut off.

The independent reader then checked the mends and found four more things, mended the same day:

13. The new way in for long messages could hang on half an emoji, didn't keep its time limit and changed line ends. Messages now go in from a file.
14. If a case was dropped between the second and third source checks, a disputed source could stay unsettled for good. The third look now goes by the first two.
15. [cut: a passage]
16. "It may be from 2023" was read as May 2023.

A different agent then checked mends 13 to 16 and found more, mended the same day, again before the lock:

17. [cut: a passage] It only copies finished files, so it is now the one script outside the lock. Any later change to it is listed here.
18. Half an emoji in a judge's reply could not be written to the log, which could in the end drop the case. A rare line-break sign in a refused reply could stop every restart.
19. The tenth of the sources that is read twice was drawn again at a restart. If a case had been dropped in between, other sources could be drawn. The first draw is now kept.
20. "03-May-2024" lost its month, and "2023 may not be exact" was read as May 2023.

A third agent checked mends 17 to 20, and these followed:

21. Every counted step still loaded the packing script, so a change there could have changed a score unseen. Now only the lock step loads it. A new file or folder that Python could load in place of a script now breaks the lock too, wherever it sits. Saved bytecode in `__pycache__` isn't checked, so those folders are emptied before the runs and before the score.
22. An arrow or emoji in a refused reply could stop the whole script, and so could half a line, or half a letter, in its log after a power cut.
23. The packing script knows more spellings of addresses and more kinds of keys. [cut: a passage]

Since the packing script isn't locked, two things guard the public copy. A list of the SHA-256 of every raw record is made right after the score, by `records.py` next to this page, and the score is run again inside the packed folder and has to match.

Left as it is: if a program ends but leaves a child running that holds its output, the time limit counts from the child's end. That can cost time, not change a score.

## Mends 24 and 25, Dec 25, 2026, after the room check and before the lock

24. The block only read what a side asked for. In the uncounted room check (`../precedent-room`), searches in ordinary words brought up the project's own pages in 5 runs, on 3 of 20 plans, and two of those plans were lost. The leak check caught all five. The block now also reads what comes back. An answer that shows the project's own pages or names is held back whole, and the usual neutral line stands in its place. A run with an answer that the block didn't read is no fair run. On the room check's 544 saved answers, this would have held back 13, and all five leaks were among them. The search tool can also be told to leave out one project's pages, but a trial with that on still showed them, so it isn't used. The score now counts answers held back for each side.

25. A source checker had no way to say that a claim is too unclear to check. In the room check, one answer said that a project "does the same". The checker opened the right page, said it couldn't judge the claim, and the script turned that reply down until the run stopped. Such a claim now counts as "not checked", like a page that won't open, so it changes no score. The one who picks out the sources now also adds, in square brackets, what words like "the same" point back to. Both asks and one line of the rules changed in `../precedent-eval`. The frozen files here are as they were.

## Mends 26 and 27, Dec 25, 2026, before the lock

26. The check of the short form took the project's own files, history and rules for a source. It refused 15 short forms in the room check for showing one, and 10 of those named only the project's own things. The question now asks about a web link or an idea from outside the project. The new words were tried once against the old ones, with the bars written first. On those 10 forms the old question was wrong 15 times in 20 and the new one once in 20. On 10 forms with a planted outside source, the old one caught 16 in 20 and the new one 20 in 20. The forms, replies and limits are in `../source-wording`. The new words are in `judge.py` and `texts.md` in `../precedent-eval`. The room check keeps the old words to its end.

27. [cut: a passage] Every cut has the same mark, `[cut: a passage]`. This changes only the public copy, never a score.

A different agent then checked mends 24 to 27, the packer and the new main mark below. It found nothing that would give a false "way better". Its findings were mended the same day:

- The scores without some cases were left out when the two companies' counts differed. They are now always shown.
- The closing lines gave the mended scripts as the only reason for "a first look". They now name the change of the main mark first.
- The outside count showed our judges' votes on "useful" under the outside judges' name. It now shows only what they vote on.
- [cut: a passage]
- Eleven notes on flaws held a sentence that judged the plan. They now give only the fact.

Another agent checked those mends. It found that the memory check no longer matched the eleven reworded notes, so the lock would have refused. Those eleven were asked again. The closing lines now say that three judging questions were reworded. [cut: a passage]

A third agent checked all of that and found the test fit to run. It also found that this page had left out one change. When finding the flaw became the main mark, `rules.md` point 5 gained a line: a find that rests on a false main source doesn't count. Before, that rule held only for "useful".

## The main mark changed, Dec 25, 2026, before the lock and before any Precedent answer

This is a change of design, not a mend, and it was made after seeing results from two other runs. The files frozen here stay as they were. The new words are in `../precedent-eval`: `rules.md` (draft 5, point 6), `what-better-means.md`, `score.py` and `judge.py`.

- **What changed.** The main mark was "useful" and is now "found the very flaw the project later fixed". The lead (25 in 100), the luck limit (1 in 20) and the harm mark are the same.
- **Why.** Catalyst's result, seen first: a good short prompt was useful on 37 of 40 flawed plans, the plain ask on 29. Nothing can lead 37 of 40 by 25 in 100. The room check (`../precedent-room/ROOM.md`), seen second: with the web open, the expert ask was useful on 16 of 18 plans taken from the Catalyst test and found the flaw on 3. Its limits were written down first.
- **Who it could favour.** In the Catalyst test, all three sides found the flaw rarely (5, 8 and 6 of 40), so nothing there says the new mark helps a skill. No Precedent answer on any scored plan exists.
- **The outside judges changed too.** They voted on 12 drawn cases and could differ on 1 piece in 5. Now they vote on what decides, on all cases, and "way better" has to hold with their votes as well. Most advice misses the flaw, so the old limit would have been met by judges who always say no.
- **Can judges tell a find?** Tried on old Catalyst answers (`../found-check`), with the bars written first. The two companies differed on 6 of 24 finds (bar: 1 in 3), and no side's count moved by more than 3 (the bar). One clearer wording was tried and missed its bar by one split, so the old question stays.
- **What it costs.** With both companies' votes needed, a skill that finds the flaw on 60 plans in 100, against 15 and 20, passes about 3 times in 4 (`pool/power5.py`).

## Proof that the block stops a helper's calls

The rules say the test can't start without this. On Dec 25, 2026, at 20:29 UTC, an uncounted run had two helpers make six web calls each, all at once, on a made-up shut list. The block refused all four calls to shut pages and names, let the other eight through, and wrote down all 12. The record is `../precedent-eval/helper-proof.json`.

On Dec 25, 2026, a second uncounted run showed that answers are held back from helpers too. Two helpers made six calls each. Two were refused, six answers that named the shut project were held back, and four answers came through. The record is `../precedent-eval/held-back-proof.json`.
