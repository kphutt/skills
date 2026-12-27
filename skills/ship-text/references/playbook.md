# The ship-text playbook

How public text should read. It covers commit messages, pull request titles and bodies, review comments, release notes, tickets, and docs such as a README or a guide. The skill revises a draft against these rules.

Write for a capable reader who was not there. The reader shapes the words, and the evidence shapes the claims.

These rules are one maintainer's taste. "Author" below means the person whose name the text goes out under. To change a rule, edit it here and in `vale/` together.

## How a rule is checked

Each rule has an ID, so a review can name the rule that a draft breaks. The numbers have no order. Each carries one tag:

- **Countable:** a program can check it. The rule names the check, one of the `ShipText` Vale rules in `vale/`. Those rules can't judge meaning, so a clean lint is not proof that the text is good.
- **Taste:** it needs judgment. The reviewer and the author check it.

## Proof

- **PROSE-1.** Proving and saying are separate jobs. Keep the evidence in your own files. The text carries only what helps the reader act. Why: pasted proof buries the point. Taste.
- **PROSE-2.** Prove every claim before it ships. A proof is a code path, a run and its output, or a CI log line. A test counts only if it fails without the fix. Cut what isn't proved, and list it for the author with the command that would prove it. Why: a wrong public claim needs a public correction. Taste.
- **PROSE-3.** Check a claim against what the code does today, not what it was meant to do. Why: a README can promise a gentler failure than the code delivers. Taste.
- **PROSE-27.** Write each identifier exactly as typed, in code font, and copy it from the source rather than an earlier draft. Why: a wrong flag name becomes a wrong command. Taste.
- **PROSE-53.** Before calling code unused, search every reader of the name, in other branches and in overrides too. Then check that removing it breaks nothing. Why: "nothing reads this" is easy to write and often wrong. Taste.
- **PROSE-28.** The text stands alone. Never write "see the ticket" or "as discussed". Link an issue to show where the work came from, but the text must work without the link. Why: the reader has no chat log. Countable (`Standalone`).

## Order

- **PROSE-4.** Problem, then context, then ask, with one idea in each sentence. The asks in a review comment are the exception (PROSE-42). Why: an ask before its reason is jarring. Taste.
- **PROSE-5.** Lead with the outcome. A title says what the person affected would notice, not the mechanism. Example: "smoke tests now work on pull requests from forks". Why: the first line is often the only one read. Taste.
- **PROSE-6.** Anchor in what the reader sees: the report, the error, the output. When a term points at part of some output, show a real example. Why: "the `at:` line" means nothing to someone who never saw the report. Taste.
- **PROSE-7.** Each item makes sense read alone, and its problem and its ask agree. Why: an item can complain about an error that the fix it asks for would keep. Taste.
- **PROSE-8.** Give each part only the length its job needs. Prefer a table or short bullets to a long paragraph. Open questions go last, numbered, each answerable in a word. Why: a reader should not have to dig for the decision. Taste.

## Length

A cap is a signal to rewrite, never to trim words until the count passes. A cut that drops a fact the reader needs is still wrong (PROSE-14).

- **PROSE-29.** A sentence runs 25 words at most, and a list item about 60. Code blocks, tables, headings and blockquotes are not counted. Why: the maintainer flagged long sentences while reviewing real drafts, and accepted rewrites of up to 23 words. Countable in part: `Counts` checks list items only, and a reader checks sentences.
- **PROSE-31.** At most one code identifier in a prose sentence and two in a list item. Lists and tables of exact names are exempt, and a flag does not count in a list item. Why: a sentence full of names is hard to read. Countable in part: `Counts` checks list items only, and a reader checks sentences.

## Words

- **PROSE-9.** Use plain words for ideas, and exact code names only to point at a place in the code. Why: a sentence full of code names reads like a stack trace. Taste.
- **PROSE-10.** Plain means no project jargon. It doesn't mean avoiding words every developer knows, such as "worker" or "Windows line endings". Explain an idea in place rather than coin a label, and explain a term only your project uses once. Why: an over-explained text reads as talking down, and a label only the author knows means nothing. Taste.
- **PROSE-11.** Read each sentence for a second meaning. No word carries two meanings. Write "in A but not B", since "in A, not B" can read as "instead of B". Use "good" for an opinion, since "right" can read as "correct". Why: the author knows the intended meaning, and the reader doesn't. Taste, except "the right call", which is countable (`RightCall`).
- **PROSE-32.** No bare adjective without a number or a named condition. Not "more robust", but what changed and by how much. Why: an adjective with nothing behind it is filler. Countable in part (`BareAdjectives`, a word list).
- **PROSE-33.** No hedges. Not "may potentially affect some runs", but "only runs with timeouts are affected". Why: a hedge is weaker than the fact it hides. Countable (`Hedges`).
- **PROSE-34.** No slang and no chat shorthand, such as "imo" or "fwiw". Countable (`Slang`).

## Asks

- **PROSE-12.** Ask for the outcome, not the implementation. Name a fix only when the obvious one has a trap that the code doesn't show. Then name just the trap. Why: a recipe reads as condescending. Taste.
- **PROSE-13.** A hint is not an ask. End an item with a direct request or question. Why: "this can be done with X" leaves the reader unsure what is wanted. Taste.

## Cutting

- **PROSE-14.** Ask "what can go?" of everything. Cut what adds nothing, but never make a cut that leaves the text harder to understand. Taste.
- **PROSE-15.** No needless claims, even true ones: no superlatives, no claim to be first, no comparisons with other tools. Say what did not change only when the reader needs that fact, as in an upgrade note. Why: a needless claim invites doubt. Countable in part (`Claims`, which catches a few shapes).
- **PROSE-16.** No boilerplate labels, and no summary that repeats the items. The labels include Next, Gap, Fix and nit, each followed by a colon. A field a program reads, such as a commit trailer, is exempt. Why: it reads as a filled-in form. Countable (`Labels`).
- **PROSE-17.** Put a claim only where it applies, and a caveat inside the example it changes. Why: a reader copies the example and never reaches the caveat two paragraphs later. Taste.
- **PROSE-35.** Say a thing once. No apology, thanks or phrase repeated in one text. Countable in part (`Apology` and `Thanks`).

## Tone

- **PROSE-18.** Review comments are casual, peer to peer. Commits, pull request bodies, release notes and tickets are plain and neutral. Casual never means vague. Why: a review is a conversation, and a commit is a permanent record. Taste.
- **PROSE-19.** At most one compliment, specific and true. Why: stacked praise reads as a template. Taste.
- **PROSE-20.** Take back your own wrong advice plainly, once, and say it was yours. Example: "I suggested X, but that won't work." Why: otherwise it reads as criticism of the contributor. Taste.
- **PROSE-21.** No deadlines or timelines, such as "within two days" or "by" a date. Why: a date in a contributor's thread reads as pressure. Keep a real date the reader must act by, such as the end of support in a release note. The lint can't tell the two apart, so keep its finding and say why. Countable (`Deadlines`).
- **PROSE-36.** Own a defect plainly, with no apology and no spin. Why: the reader should finish sure that you know what broke. Taste.
- **PROSE-37.** Never accuse a contributor of using AI or ask whether they did. Check their claims the same as anyone's. Taste.

## Marks and phrases

- **PROSE-22.** No em dashes, en dashes, semicolons, or a spaced double hyphen used as a dash. Vary the replacement: a full stop, comma, colon or parentheses. Why: a sentence these marks hold together is often two, and two short ones are easier to read. Countable (`Punctuation`).
- **PROSE-23.** No bold, except a real "you could lose work" warning. Where bold carried structure, use headings or lists. A doc may also use bold where it helps a reader scan, as this page does for its IDs. Why: when much of a text is bold, nothing stands out. Countable (`Bold`, which flags all bold, so in a doc you decide).
- **PROSE-24.** Never write `by hand`. Say what was done: "I ran it", "approved the run". Countable (`ByHand`).
- **PROSE-25.** Never edit inside a fenced code block, even to fix the marks above. Why: quoted output is evidence, and "fixing" it makes it false. The lint does not read code blocks. Taste.
- **PROSE-38.** No exclamation marks. Countable (`Exclamation`).

## Leaks and attribution

- **PROSE-39.** No private path, internal tracker ID, internal tool name, secret or third party's personal detail. Repo paths are relative, with forward slashes. A tracker ID may stay in a ticket body. Why: what is public once can be copied for good. Countable in part (`Leaks`, which knows private paths only).
- **PROSE-40.** No AI attribution: no trailer that names an AI, and no "Generated with" footer. Why: the author answers for the text, whatever helped write it. This is a default. Where a project or employer asks for disclosure, disclose it and turn the rule off in `vale/.vale.ini`. Countable in part (`Attribution`, which knows a short list). A reader checks the rest.

## Process

- **PROSE-26.** Show what you did with each suggested edit: the suggestion, kept or not, and a one-line reason. Then show the final text in full. Why: an edit can improve accuracy and still cost clarity. Taste.
- **PROSE-30.** The author sees the final text before it goes out. Why: it carries their name. Taste.
- **PROSE-51.** Before the author sees it, a fresh reader checks it. Give that reader the text and what the audience already knows, with no hint of the answer you expect. Weigh each point, then lint again. Why: a text can pass every countable rule and still read as disjointed. Taste.
- **PROSE-52.** A rule says what to do in plain words first, and names the tool after. Why: the rule outlives a change of tool. Taste.
- **PROSE-41.** A correction becomes a rule or an example. When the author rewrites the text, record the draft, the fix and a one-line reason. A countable one becomes a Vale rule with a test. Why: the same correction should not be needed twice. Taste.

## By kind

### Review comments

The [comments kit](https://github.com/kphutt/skills/blob/main/skills/comments/README.md) has the shape of a review comment and what to prove first. These are the rules for its words.

- **PROSE-42.** Open with thanks and a verdict. Say "Looks good" when that is true, never `LGTM`. Otherwise say plainly that the change doesn't do its job yet. One sentence says what the change does for users. Then come the asks, numbered when there are two or more, each saying what to change first. Countable in part (`LGTM`).
- **PROSE-43.** Post one comment, never a review followed by a string of corrections. A later round says in a sentence what is done, and numbers only what is still open. Taste.
- **PROSE-44.** Fold a bot's finding into your own comment if it holds up, and drop it if it doesn't. Taste.
- **PROSE-45.** Every finding is an ask that blocks merge, never "optional" and never a `nit:`. If a point isn't worth asking for, drop it. Taste.
- **PROSE-46.** Don't ask for the obvious, such as a rebase. Taste.
- **PROSE-47.** Each ask says what to change and where, with just enough of what that code does for someone who never read it. Taste.
- **PROSE-48.** Each ask gives one short, plain why: what goes wrong otherwise. It goes in the same sentence or the next. Taste.
- **PROSE-49.** Turn an open question into a concrete ask, usually for a test that settles it. Taste.
- **PROSE-50.** Match the depth and proof of your earlier comments to that contributor, such as a concrete input and its wrong output. Taste.

### Release notes

Each entry is one list item, so the 60-word cap applies. Design reasoning stays out, behind a link. A figure appears only when it decides an action. Never invent a credit or a thank-you.

### Docs

A README, decision page or guide follows every rule here, but the caps in PROSE-29 and PROSE-31 are a guide there. `Counts` still flags a list item that goes over them, so in a doc you decide. It may use bold where that helps a reader scan (PROSE-23). A doc that reports a run also follows [reporting-experiments.md](reporting-experiments.md), and one that defines terms follows [glossaries.md](glossaries.md).

## Claims and limits

A limit is a fact stated once, beside the claim it limits. It is not a hedge (PROSE-33).

| Part | Applies when | Skip when | How to adapt |
|---|---|---|---|
| A claim carries its limits | The text states a result, or says what something can do. | It only says how to run something, or names a mechanical change such as a rename. | Short text: the limit rides in the same sentence. README: a "Known limits" section. Results page: N of M, and what was not shown. |
| No praise of your own work, no talking it down | You describe your own work. | You thank someone else (PROSE-19), or own a defect (PROSE-36). | In a bio: no adjective about yourself without a number or a named condition. |
| The reader shapes the words, never the claims | Everywhere. | Never. | In a proposal, the reader also shapes which true facts you show, and in what order. Each still keeps its limit. |
| Verbs with no motive | The text says what a person, model or tool did. | A direct quote, or a motive that was itself measured. | An essay about your own motives is yours to tell. |
