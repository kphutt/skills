---
name: ship-text
description: Review a draft of public text in up to three rounds, so it reads plainly, makes sense to its reader and claims nothing the code does not do. Each round runs a prose lint (Vale) and one fresh helper agent that has not seen the conversation, plus a second one that runs the draft's claims when there is code. Use when asked to ship-text, review, tighten or check a review comment, PR body, release note, ticket, README or guide before it goes out. It never posts. Not for writing the first draft.
license: MIT
metadata:
  version: "0.1.0"
---

Review one draft, revise it, and show the author the result. Never post, commit or push it.

You need Python 3.10 or later, [Vale](https://vale.sh/docs/install) 3.26.0 or later on PATH, and a way to start a helper agent with a fresh context, one that sees none of this conversation. If one is missing, stop and say which. If `python` is not found, try `python3` before you call it missing, and use it in every command below. There is no way to skip the lint or the reader.

Leave good text alone. Text that is true, and that its reader understands, stays as it is. A review that changes nothing is a good result.

## Before round 1

1. Save the draft as a file. Get the reader in a phrase, such as "a contributor who wrote the PR", and ask for it if you can't tell.
2. If the reader knows things the draft leaves out, put those in a context file. It describes the reader and is never proof, so keep your own verdict and "already checked" out of it.
3. Read [references/playbook.md](references/playbook.md). You revise against it.
4. Make a run folder outside the repo, next to any earlier ones, and use its absolute path.

Keep secrets and other people's personal details out of all of these. The helper agent's model provider receives them.

If the author keeps a file of names that must never go out, the environment variable `PUBLIC_READINESS_WORDS` holds its path. Every `review.py` command then stops when it is given one of those names. Never print that file, and never point `--code` at a folder that holds it.

## Each round

1. `python <this folder>/scripts/review.py prepare --draft <file> --reader "<reader>" --run-dir <run folder> --round <N>`, with `--context <file>` if you have one and `--code <folder>` if the draft talks about code and makes at least one claim about it. Pass the same options in every round. With `--code`, a helper runs commands from that folder, so add `--read-only` for code the author would not run on this machine, and ask if you can't tell. The reader can then still open the code, and its prompt says not to run it. On exit 2, stop and report why. If the message starts with `STOPPED`, a name from the author's private list was found, so send no prompt. Tell the author where it is, and follow the table under "Keep a list of private names" in [README.md](README.md). Only the author takes a name off the list. Don't run `lint.py` on that text, since it prints the words it flags. If the first line says private names were not checked, tell the author that once and go on. If a line says `PRIVATE`, don't start the helper: it would send that detail to its model provider. Ask the author. If it is private, take it out and prepare the same round again. If it is meant to be public, go on, keep that finding, and don't ask about it again.
2. Start one new helper agent. Its whole task is the text of `prompt-N.md`, unchanged, with nothing added about what you think of the draft or hope to hear. Save its reply, unchanged, as `answer-N.json`. If `prepare` also wrote `proof-N.md`, start a second new helper with that text in the same way, and save its reply as `proof-N.json`. It checks each claim by running it.
3. `python <this folder>/scripts/review.py finish --run-dir <run folder> --round <N>`. If the first helper never answered, add `--no-answer timeout` or `--no-answer failed`. Exit 0 means no findings, and exit 1 means there are some to work through. If the message starts with `STOPPED`, follow the same table in [README.md](README.md) before you ask any helper again. On exit 2 for a reply that is missing or unusable, ask a new helper once more and finish again. If that fails too, stop and report the gap. For any other exit 2, stop and report why.
4. Decide each finding in `decisions-N.json` in the run folder, as `{"A-1": {"action": "applied", "reason": "..."}}`. The action is `applied` or `declined`.
   - For a finding about what the code does, open the code first and cite what you found. The helper's word is not proof, and neither is yours.
   - A `B-` finding is a claim the second helper found false or could not prove. Correct a false one. For an unproven one, find the proof, ask the author, or take the claim out. Decline it only with the proof, with the author's word that they saw it happen, or, for a claim that fails only in a case its reader won't meet, with that case named.
   - Decline a finding that is wrong, that breaks a playbook rule (name it), or that is only a preference. "Shorter" and "clearer" are preferences unless you can say where a reader gets stuck.
   - If the text is already live or approved, apply a finding only when it shows something wrong or a place where a reader got stuck. The same goes for lint findings.
5. Fix every lint finding except these, which you keep and report with the reason: a `PRIVATE` one the author said is meant to be public, one that step 4 rules out on live or approved text, a `Counts` finding in a doc, a `Bold` finding in a doc where the bold helps a reader scan, and a fix that would drop a fact the reader needs.
6. Write the revision to a new file in the run folder. Change only what a finding touches, and nothing inside a code fence.

Stop after the first round that turned up no wrong claim and no real misread, or after round 3. Otherwise run the next round on the revision. A wrong claim is a `claim` or `B-` finding you applied, and a real misread is a `first-read` or `flow` finding you applied. A lint fix or a plainer word alone doesn't need another round. Reread every change you make after the last round, since no helper will review it.

A draft gets three rounds in all, however many run folders it has had. If `prepare` says the draft already had its rounds, stop and tell the author. Don't reword the draft, or move or delete a run folder, to get another round. Only the author can decide on more, and then the new run folder goes in a different parent folder.

## Show the author

Save the text as `final.md` in the run folder, and run `python <this folder>/scripts/review.py report --run-dir <run folder>`. Then show:

1. The final text in full, in a code block.
2. The report: each round, any change nobody reviewed, and each declined finding with your reason.
3. The lint findings you kept, and any claim you could not check.

Then stop and wait for the author.
