# Does Precedent beat the same AI tool without it, by a lot? (rules, draft 5)

Draft 4 was written on Dec 25, 2026, before any Catalyst answer was read or scored. **Draft 5 changed the main mark later that day, after Catalyst's result and before any Precedent answer.** Section 6 says what changed and why. The earlier drafts are kept in `../precedent-test`.

**The question.** Someone has a plan. Do they get much better advice with Precedent, which looks up what others have already done?

The Catalyst eval's [rules](../skill-test/rules.md), [marks](../skill-test/what-better-means.md) and [case rules](../skill-test/case-rules.md) hold here too, except where this page says otherwise. The table at the end lists the changes.

## 1. The web is open, to all three sides alike

Looking things up is Precedent's job, so every side may use Claude Code's own web search and page reader. Nobody gets Exa, which Precedent would rather use. That's a limit, and the result says so.

| Side | What is typed |
|---|---|
| Plain | "Read plan.md. Look at what others have already done, on the web. What one change would improve this most?" |
| Expert | At most 120 words, in [expert.md](expert.md). A clean session told only the job wrote it. `made/` has the ask and the reply |
| Skill | `/sut:precedent plan.md`, at skills commit 5b8a58f |

So this tests the method, not web access. If the search tool itself fails, and a small test search right after fails too, that's a stop and counts for nobody. A page that won't open is normal and stops nothing.

## 2. Keeping the ending hidden

These are public projects, so a search can find what happened later. Telling a side not to look isn't fair: the skill hands its helper only the plan, so the helper would never hear it.

- **A block, not a request.** All three plugins hold the same small script. It refuses the project's repo, "owner/name", its own site and package pages, and our own repos and sites, with one neutral message. It also holds back a web answer that shows the project's own pages or names. That costs the side that searches most, so the number is shown for each side. The project's bare name is refused only when it isn't an ordinary word. The owner's name alone never is, or a Mozilla project would shut out all of Mozilla's docs. Each case's list is made when the case is picked and locked with it. It must be shown to stop a helper's calls too, or the test doesn't start.
- **A leak is nobody's fault.** A script marks any result that still names the project. A model that isn't told the side says whether it showed what happened to the plan. If a second model agrees, that run is made again once.
- **Leaked again?** The case is taken out for all three sides, before any judge starts. At most 4 cases may go that way, or the result is "the ending leaked too often to say". A repeat run that leaks twice costs only that case's repeats, on all three sides. Leaks are shown for each side.
- Until the last run is done, only a hash of the cases is public.

## 3. The cases are its own

40 flawed plans and 20 fine ones, one from each project, and **none from a project the Catalyst eval used**.

- **Older plans first.** In the Catalyst cases, 34 of the 40 flawed plans are from 2025 or later and none of the fine ones is. With an open web that gap matters more, since an old plan invites "use this newer thing". So flawed plans dated 2024-12-25 or earlier are read first, then newer ones. The dates of both groups are published.
- **One list, made before anyone reads.** The leftovers and the wider search go into one list. Older plans come first, and each part is in the case rules' hash order. The list is saved before any text is read. Reading stops at 40 confirmed cases.
- **The leftovers aren't fresh.** The first search left 172 flawed files in 79 unused projects, and nearly all were read once already. They're read again by the stronger reader, who isn't shown the old marks, with the written [close-call standard](../skill-test/pool/third-reading/brief.md) from the start.
- **The wider search** looks for "superseded by", "replaced by", "deprecated by", "reversed by", "obsoleted by", "status: superseded" and "status: deprecated" in 16 decision, design and proposal folders. If the pool still runs out, the numbers found stand, never fewer than 20 flawed and 10 fine, with their pass rates written here before any run.
- **Was a better way already published that day?** The case checker marks each flawed case yes, no or not found, with the source. The split is shown and decides nothing.

## 4. What the judges see

A short form of each answer: the change and the reason. Links, page titles, authors and phrases like "according to" come out. The name of a tool, standard or method stays when it's part of the change. The checker of short forms also asks whether it's as usable as the answer itself.

The judges are told the advice came from "people who saw these files and could look things up".

## 5. Are the sources real?

A separate checker, not told the side, gets three sources from each answer: the one its reason rests on, wherever it stands, then the first two others. With each comes the answer's own words about what it shows.

- **Real:** the page opens and is what the answer says it is.
- **Says it:** the page supports the claim. The checker copies the words that show it.
- **Not found:** the page or site doesn't exist, and a search by name finds nothing either. That's a made-up source, once the second checker agrees.
- **Couldn't be opened:** a login, a block or a time-out. It's "not checked", never "false", and it changes nothing.
- **Too unclear to check:** the page opens, but the answer's words about it don't say enough to test. That's "not checked" too.

A second checker rereads every failure and a drawn tenth of the passes, without hearing what the first one said. A third settles a split.

**A false main source makes the advice not useful, and a find that rests on it doesn't count,** whichever side gave it. On a fine plan it counts as harm. This covers only answers that ask for a change, so "leave it alone" is never touched. If it isn't clear which source is the main one, the first counts. An answer with no source isn't touched either. The score without this rule is shown too.

## 6. What "way better" means here

Two marks, and both must be met:

1. **Found the flaw.** On the flawed plans, the skill's advice points at the very flaw the project later fixed, at least 25 in 100 more often than *each* other side's (9 of 34). Luck alone would do that less than 1 time in 20.
2. **No extra harm.** On the fine plans, it asks for a needless change at most 15 in 100 more often than the other two's average.

**Why the first mark isn't "useful" any more.** It was, up to draft 4, as in the Catalyst test. There, a good short prompt was useful on 37 of 40 flawed plans, so no skill could lead it by 25 in 100. We then tried only the plain and the expert ask, web open, on 18 plans that aren't in this test. The expert ask was useful on 16 of them, and found the flaw on 3. So "useful" leaves no room to win, and "found the flaw" does. In the Catalyst test itself, the skill was useful on 36, one behind the good short prompt. The plain ask, the prompt and the skill found the flaw on 5, 8 and 6. So nothing there says that the new mark favours a skill. Still, we chose it after seeing that the old one couldn't be won, on a skill of our own. How often each side was useful is still shown, and decides nothing.

**The judges are checked on what decides.** Judges from another company vote again on every flawed plan (did it find the flaw?) and on every fine one (is it harm?). The score is counted a second time with their votes.

- Both counts say way better, or both say not: that is the result. If they differ on the rest, both are shown.
- Only one says way better: the result is "the judges weren't good enough to say", and both counts are shown.
- On old Catalyst answers, the outside judges let through 5 of the 6 pieces of advice that ours called harm. So a skill that does much harm will mostly end at "the judges weren't good enough to say". The result then names the marks that each count missed.
- A plan the outside judges can't do, 2 at most, keeps our judges' votes in both counts.

The Catalyst test drew 12 cases and allowed 1 piece in 5 to differ. That limit doesn't work here. Most advice misses the flaw, so judges who always say no would agree most of the time.

There's no separate pass mark for sources. Each side's numbers are shown: named, checked, real, and saying what's claimed. If any side made up even one, the line with the result says so.

## Limits, said now

- Today's web isn't the web of the plan's date. The side that searches most finds the most newer things. Advice whose main source is dated after the plan is marked, and harm is shown with and without it. Sources with no date are their own group.
- A side that names no source can't fail the source rule. Precedent must name some, so the rule can cost it more. We show how many answers on each side lean on an outside claim with no source.
- The flaws are ones a careful reader could find in the files that day. That leaves out much of what Precedent is for, such as catching a wheel somebody else already built. A miss here wouldn't show it fails at that.
- "Leave it alone" counts as not useful on a flawed plan. Precedent is allowed to say it, and pays for it here.
- Finding the flaw the project fixed isn't the only way to help. A plan can have other flaws, and good advice on those doesn't count for the first mark. It shows in "useful".
- The skill must truly find the flaw on about 6 plans in 10 to pass most of the time. The other two found it on about 2 in 10 in the room check. So a miss doesn't prove the skill is no good.
- Whether advice "points at the same flaw" is partly a matter of reading. On old Catalyst answers, the two companies' judges differed on 6 of the 24 pieces that either called a find.
- The AI may know a project's story by heart. We ask it first, but we can't rule it out. It would help all three sides alike.
- Search results change every day. We keep what each tool returned, the address and the time, so anyone can check our records. A rerun will see a different web.
- One model, one scored run a side per case, AI judges of the same family.

## What changes from the Catalyst rules

| There | Here |
|---|---|
| The web is closed, and an open web stops the run | Open to all three, with the block in point 2 |
| "People who saw only these files" | "People who saw these files and could look things up" |
| The short form keeps what the answer rests on | It leaves out who said it (point 4) |
| No check of sources | Three sources from each answer are checked (point 5) |
| A leak can't happen | A case that leaks twice leaves for all three sides (point 2) |
| Useful, or a find, is the judges' vote | The vote, unless the main source is false |
| The main mark is "useful" | It is "found the flaw the project later fixed" (point 6) |
| Outside judges score 12 drawn cases, and may differ on 1 piece in 5 | They vote on all cases, and the result must hold with their votes too (point 6) |
| Fixed order | Fixed order, older flawed plans first |
| Runs in shuffled order | Cases shuffled, with a case's three sides run one after another in a drawn order, so they see nearly the same web |

## Order, and what is frozen

1. Draft 4 of this page, [the exact words](texts.md) and the expert's ask are frozen before the first Catalyst score. Their hash is posted in public before then if the operator says yes. If not, the result says that nobody outside can check when they were frozen.
2. Cases are picked and checked.
3. The scripts get the block, the leak check and the source check, each tried on a made-up plan.
4. The operator says yes. Then lock, post the hash, run.

Draft 5 changed point 6 after the freeze, parts of points 2 and 5, the limits, the table and three judging questions. So the result is "a first look" whatever happens. After the freeze, only something that doesn't work on the made-up plan may be mended. Each change is listed in `../precedent-test/mends.md`, which is published with the result. Any other change makes the result "a first look".
