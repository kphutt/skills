# catalyst

Kind: playbook

Runs the Catalyst method on a plan, idea or doc: it pictures the ideal version, measures the gap to it, and commits to the single best move, or says plainly that there is none.

- Needs: An AI you can chat with. If it can also open files and web pages, it can check more of what your plan says.
- Heads up: If your AI can search the web, it may use that to check what your plan claims and the outside sources it cites. That can send parts of your plan to outside search and fetch services, so do not point it at anything you would not want leaving your machine.
- Adds: Nothing if you paste it. One folder if you install it.
- Check: The reply names one move, argues against it and gives a test that would drop it, or says that no move clears the bar.
- When to use it: Before you build from a plan or ship a doc, to make it better without making it worse.

Status: a draft. On 2026-12-26 we ran the example below once with each of three models, from three companies, and got a full answer each time. Nothing here shows it finds more than simply asking an AI tool to improve your plan: we [tested an earlier version on 60 plans](../../evals/catalyst/README.md), and our judges weren't good enough to say whether it helps.

## Use it

Put this folder where your AI tool looks for skills, and start a new session. If you don't know where that is, ask the tool. Then say: "use the catalyst skill on plan.md", with your own file's name. It worked if the answer has five numbered parts, and the last one argues against its own advice. If no change is worth the risk, it says so instead.

No skills folder? Open a new chat and paste the text of [SKILL.md](SKILL.md) with your plan under it, in one message.

Only if you installed Catalyst before 2026-12-27: it had a second file, `catalyst.md`, that went into an agents folder. Delete that one.

## Before and after

Input, a short plan in a file:

```text
Plan: add a settings page with 14 options so users can tune everything. Ship in one release.
```

Output, from the run with Opus 5.6. The other two models were GPT-6.3 Astra and Gemini 4 Neon. This output is shortened: `[...]` marks each cut, and heading, bold and list marks are left out.

```text
1. The ideal
[...] Every setting on the page is named and tied to a real difference between users: two groups
who need different values, where no single default serves both.
Everything else is a good default that users never have to see. [...]

2. The gap
[...] "14 options": this is a count, not a list. None of the 14 is named, so nobody can judge,
build or prioritize them. [...]

3. Verdict: structural
[...] The plan has no test for whether an option should exist, because "tune everything" lets
them all in.

4. The one move
Replace "tune everything" with an entry test, and ship only the options that pass it. [...]

5. Case against, and the check
[...] Tuning may be the product. For a power-user tool, broad control can be the reason people
choose it, and cutting would weaken it. [...]
The falsifiable check: list the 14 options and mark each one that has evidence of differing user
needs or is a required setting. If 12 or more qualify, drop this move [...]
```

## How it works

Your AI finds the plan and works through four steps:

1. Backcast the ideal: describe what the plan would be if it fully met its own goal.
2. Measure the gap between the plan and that ideal.
3. Decide whether the gap is structural or only a matter of framing.
4. Commit to the single move that closes the most gap without making anything worse, or to honest silence when no move is worth making.

If your tool can start a helper agent that hasn't seen your chat and can open the same files and web pages, that helper does the work. If it can't, the same AI does the work in the chat.

## Files

- `SKILL.md`: the whole skill. This one file is enough to use it.
- `docs/catalyst-vs-precedent.html`: a page that compares Catalyst with [precedent](../precedent/README.md).
- `design/`: the design history, with the concept and research, the first version of the prompt, and a later brief for revising it. It is kept as a record, not as instructions.
