# precedent

Kind: playbook

Runs the Precedent method on a plan, idea or doc: it finds real, cited examples of the same problem solved well, and commits to the single best idea to pull in from them, or says plainly that there is none.

- Needs: An AI that can search the web and open pages. Without web search it stops and says so.
- Heads up: It searches the web with words taken from your plan. That can send parts of your plan to outside search and fetch services, so do not point it at anything you would not want leaving your machine.
- Adds: Nothing if you paste it. One folder if you install it.
- Check: The reply cites the prior art it found and names one move with its reason, or says that no move clears the bar and lists what it searched for.
- When to use it: Before you build something new, to avoid reinventing what already exists without copying it blindly.

Status: a draft. On 2026-12-26 we ran the example below with two models, from two companies, and got a full answer each time. Nothing here shows it finds more than simply asking an AI tool to look at what others have done: we [tested an earlier version on 54 plans](../../evals/precedent/README.md) and saw no clear difference in finding flaws. On 19 plans that had held up, our main judges counted a needless change 10 times, against 3 for a plain question. Another company's judges counted 3 against 2.

## Use it

Put this folder where your AI tool looks for skills, and start a new session. If you don't know where that is, ask the tool. Then say: "use the precedent skill on plan.md", with your own file's name. It worked if the answer has five parts that cite the sources it read, and the last part argues against its own advice. If nothing it found is worth pulling in, it says so instead.

No skills folder? Open a new chat that can search the web and paste the text of [SKILL.md](SKILL.md) with your plan under it, in one message.

Only if you installed Precedent before 2026-12-27: it had a second file, `precedent.md`, that went into an agents folder. Delete that one.

## Before and after

Input, a short plan in a file:

```text
Plan: write our own retry logic for the upload client, with a fixed 1 second wait.
```

Output, from the run with Opus 5.6. The other model was GPT-6.3 Astra. This output is shortened: `[...]` marks each cut, and heading, bold, list, table and link marks are left out. The full answer links each source it names. Nobody has checked its claims about them.

```text
1. The discovered ideal
Retry belongs in one layer, preferably the one that already knows how the upload service fails.
Your code should set the limits, not rebuild the mechanism. [...]

2. The exemplars and citations
Closest match: Google Cloud Storage's retry strategy. It covers object storage, including
uploads, and documents behaviour that ships in its client libraries. [...]

3. The gap
[...] Ownership: "write our own retry logic" [...] Check the client first; the plan doesn't say
whether it already retries. [...]

4. The one move
Replace "write our own" with "configure the retry our upload client already has". [...]

5. Context-fit case-against and the falsifiable check
[...] For one internal script uploading small files, a fixed 1 second wait with a small cap may
be entirely adequate. [...]
The one check: with none of your own retry code active, point the upload client at a test
endpoint that always returns 503, and count the requests from one upload. [...]
Exactly one request, and the client's documentation shows no retry setting: don't import this
move. Write the small bounded policy instead.
```

## How it works

Your AI finds the plan and works through five steps:

1. Frame the problem that the plan solves.
2. Search broadly for real examples of it.
3. Narrow them down to the closest evidence.
4. Work out why that example works, and fit the reason to your plan.
5. Commit to the single idea most worth pulling in, or to honest silence when none is.

If your tool can start a helper agent that hasn't seen your chat and can search the web, that helper does the work. If it can't, the same AI does the work in the chat. If a search or a page fails, the last line of the answer says so.

For how it differs from [catalyst](../catalyst/README.md), see `../catalyst/docs/catalyst-vs-precedent.html`.

## Files

- `SKILL.md`: the whole skill. This one file is enough to use it.
