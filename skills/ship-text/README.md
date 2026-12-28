# ship-text

Kind: playbook

Status: version 0.1.0, a draft. It has not been shown to find more than simply asking an AI tool for a review ([Known limits](#known-limits)). The example below is one real run.

ship-text reviews a draft of public text before you post it: a commit message, a pull request body, a review comment, release notes, a ticket or a doc. It runs up to three rounds, and each round has these parts:

- **A lint.** [Vale](https://vale.sh), a prose checker, runs 18 rules on the draft, such as no semicolons and a 60-word limit for a list item.
- **A check for private details.** It flags home folder paths and email addresses, in code blocks too, and your tool asks you about each before a reader sees the draft. If you keep [a list of private names](#keep-a-list-of-private-names), a draft that holds one stops the round before anything else runs.
- **One fresh reader.** A helper agent that has not seen your conversation answers four questions. Is any phrase stiff, padded or vague? Does it make sense on first read? Does it flow? Does it claim more than the code does?
- **A claim check, when the draft talks about code.** A second fresh helper lists the draft's claims and runs each one, or opens its source. A claim it finds false or can't prove becomes a finding.

Your AI tool weighs each point, revises the draft and shows you the result. Text that is true and clear stays as it is, so a review that changes nothing is a good result. It never posts. The goal is clear text, not text that passes as human.

This folder is a kit: a skill your AI tool can follow, the scripts it runs, and [the playbook](references/playbook.md), which is the list of writing rules it revises by.

## Before and after

Two lines from [the make-public kit](../make-public/README.md) here, which tell a maintainer what each scan reads before a repo goes public. This is the text as it first stood in [a pull request](https://github.com/kphutt/skills/pull/131):

```text
- `gitleaks git --log-opts="--all" .` reads the lines each commit adds to files.
- `scripts/public_readiness.py` reads those lines too, plus commit messages and author and
  committer addresses. With `--github`, it also reads the titles, bodies, comments and review
  summaries of pull requests and issues.
```

After two rounds of ship-text on 2026-12-22, on the passage they come from:

```text
- `gitleaks git --log-opts="--all" .` reads the lines each commit adds to files.
- `scripts/public_readiness.py` searches the lines each commit adds, and the commit messages,
  for private paths. With `--words` it also searches for terms from your private list, and with
  `--id-prefix` for tracker IDs. It flags author and committer addresses that are not GitHub
  noreply addresses. With `--github` it searches the titles, bodies, comments and review
  summaries of pull requests and issues, but not inline review comments. It does not look for
  secrets.
```

We picked this text because a separate automated review of that pull request had already found two false claims in it. The two readers were not told, so we can say what they caught and what they missed:

- Caught: the script [didn't read inline review comments](https://github.com/kphutt/skills/pull/131#discussion_r5026410316), which also go public. It reads them now. A maintainer who trusted the first version would not have known to read them.
- Missed: neither scan [read the lines a merge commit adds](https://github.com/kphutt/skills/pull/131#discussion_r5026410294), and `gitleaks` skips some files too. The script reads those lines now, and `gitleaks` still doesn't. So "the lines each commit adds" was still wrong after both rounds.

The make-public kit's own page has since been corrected on both points.

The readers raised ten points in all, and all ten were applied. The lint found nothing in either round. In the final text it flags the second bullet as too long, and we kept that. We stopped after two rounds, so no reader has seen the last changes.

## What you need

- Python 3.10 or later. The scripts use its standard library only. On a Mac or a Linux system with no `python` command, use `python3` instead.
- [Vale](https://vale.sh/docs/install) 3.26.0 or later on your PATH. Without it the skill stops and says so. There is no switch to skip the lint.
- An AI coding tool that reads `SKILL.md` files and can start a helper agent with a fresh context: one that sees only its own prompt and none of your conversation.

## Use it

Copy this folder into your tool's skills folder, as the [repo's quick start](../../README.md#quick-start) shows. Then ask: "ship-text this draft, the reader is a new contributor."

The lint also works alone. Run it from your project's root, and put the path to the folder you copied in place of `path/to/ship-text`:

```sh
python path/to/ship-text/scripts/lint.py draft.md              # a file
python path/to/ship-text/scripts/lint.py --commit-msg FILE     # a commit message
python path/to/ship-text/scripts/lint.py --stdin < draft.md
```

`--commit-msg` is made for a commit-msg hook, a script that git runs on each new commit message.

The lint exits 0 when clean, 1 when it found something and 2 when it could not check.

## How it works

The script named here is in this folder, and your tool runs it for you.

1. `scripts/review.py prepare` looks for the names on your private list, if you keep one, and stops if it finds one. Then it lints the draft, looks for other private details and writes a prompt. The prompt is fixed, asks the four questions, and gives no hint of the answer you hope for.
2. Your tool gives that prompt to a new helper agent and saves the reply. If you named a code folder and did not ask for a read-only review, a second prompt goes to a second helper, which runs the claims.
3. `scripts/review.py finish` checks that the reply is there and in the right shape. If it isn't, the script exits 2, so a failed reader never counts as a clean round.
4. Your tool applies or declines each finding with a reason. The next round can't start until each has one.
5. After the last round, `scripts/review.py report` lists what happened, each declined finding and any late change nobody reviewed.

The review stops after the first round that turns up no wrong claim and no sentence a reader could get wrong, so a round whose only fixes were lint findings or plainer words is the last one. It stops after three rounds at most, and a new run folder beside the old one doesn't give the same draft more. The script reads the folders next to the run folder and counts the rounds of the last week on any draft that shares most of its long words with this one. A text with less than half as many different long words as the other counts as a different draft.

## Keep a list of private names

You can list the names that must never go out, such as a client or an unreleased project. Save them in a UTF-8 text file, one a line, and set the environment variable `PUBLIC_READINESS_WORDS` to its path. Keep the file outside your repository and outside any folder you pass to `--code`. [The make-public kit](../make-public/README.md) reads the same file.

- A plain name matches in any case, but not inside a longer word: `Acme` matches `acme` and not `Acmeville`. Between its words, spaces, hyphens and underscores count as the same, so `Acme Boats` also matches `acme-boats`.
- A line that starts with `re:` is a Python regular expression, where capitals count unless you say otherwise. To catch the ticket numbers of a private tracker, such as `ABC-12`, add a line like `re:(?i)(?<![^\W_])ABC-\d+`.
- A line that starts with `#` is a comment.

Every `scripts/review.py` command then looks for those names in its options and in each file whose words can end up in a prompt or a message, before it uses that text. The draft is checked before it is linted. When the script finds a name, it stops with a message like this:

```text
STOPPED: the draft, line 4: a name from your private list
```

The message never shows the name. It says where the name is, as closely as it can.

| Where the name is | What to do |
|---|---|
| The draft, the context file or the reader phrase | Take it out and prepare the round again, or take it off the list if it may be public. |
| A folder or file path | Rename it, or use a path without the name. Your account name is often in the path of your home folder, so if you list it, keep the run folder somewhere else. |
| A helper's reply | Look for the name in the draft and the context file first, since one split over two lines is missed there. If it's there, take it out, delete that round's `answer-N.json`, `proof-N.json` and `round-N.json`, whichever exist, and prepare the same round again. If not, ask a new helper once more and save its reply over the old one. If that reply has the name too, delete it and finish the round, which then counts as not fully reviewed. |
| A `prepared-N.json`, `round-N.json` or `decisions-N.json` file, or `final.md` | Take the name out of that file and run the command again. If it's a common word, such as "flow", take it off the list instead, since it may match the script's own text. |
| A prompt, or "this output is left out" | A common word on your list may match the script's own text. Take that word off the list. If you listed your account name, the hidden text may be an error that gives a path in your home folder, such as an old Vale's: `vale --version` must say 3.26.0 or later. If `finish` then says the round is already finished, delete that `round-N.json` and run it again. |

When `prepare` stops at a name in the draft, it saves nothing. It also deletes the prompts of that round if no helper has answered them, and tells you if it can't.

If the variable is set and the file can't be used, every command stops. If it is not set, the first line of each command says private names were not checked, and the rest runs as usual.

## Turn a rule off

Some lint rules are style choices, not mistakes in your text: no bold, no semicolons, and the caps on list items. On the description of one [pull request here](https://github.com/kphutt/skills/pull/130), 9 of the lint's 15 findings were bold or semicolons. Three more were false alarms, and those are now fixed.

To turn a rule off, add a line at the end of `vale/.vale.ini` with the rule's name from the finding, such as `ShipText.Bold = NO`. To change one, see [vale/README.md](vale/README.md).

## Known limits

- It has not been shown to find more than simply asking an AI tool to review your text. In one trial, on one pull request description with one run each, a plain request raised 9 points and this kit's reader raised 6. Two of the reader's points matched one of the plain request's. We did not score which points were more useful. The reader's first question has been reworded since that trial. What the kit adds is a fixed prompt, the exact words each point is about, and a log of what was decided.
- The claim check costs a second helper in every round. On six false claims from this repo's READMEs, with one run each, it found all six. The reader found three and doubted a fourth. After that trial the claim check's prompt gained the rules against publishing, installing, deleting and getting around a refused command, and the reader's prompt now says not to run the code. We picked those claims because they were known to be false, so expect less on other text. It also flags claims that fail only in a rare case, and your tool has to sort those out. [The design page](../../docs/designs/ship-text-proof-step-concept.md) has the details.
- The claim check runs commands with the permissions your AI tool gives its helpers. Its prompt forbids publishing, installing and deleting, but nothing enforces that. For code you would not run yourself, such as a stranger's pull request, ask for a read-only review. The first reader can then still open the code, but its prompt says not to run it, and there is no claim check. That too is an instruction, not a lock.
- We can't say how many problems it catches, or how often it raises a false one.
- A fresh reader can keep finding small points. That is why the rounds stop at three and your tool may decline a point.
- The round count sees only run folders that sit side by side. A run folder kept elsewhere starts a new count. Two different texts with most of their words in common share one count. Once it reaches three, the script stops and names the folders.
- The helpers use the same model provider as your tool, so they may share the blind spots of whatever wrote the draft.
- The rules are English only, and they are one maintainer's taste.
- The check for home folder paths and email addresses reads only the draft and the final text. The first helper also gets the context file and the reader phrase, and both helpers get the full path of the code folder. Those are checked only for the names on your private list.
- The check finds home folder paths and email addresses in their usual form. It misses one written another way, such as "name at site", an address with `%40` for the `@`, or a folder name such as `C--Users-ana`. A path that starts with `~/` gets an ordinary lint finding, unless the next name starts with a dot. Inside fenced code it gets none, since it names nobody. The check does not look for phone numbers, street addresses or secrets, or for a name or a tracker ID that your list doesn't cover. Check all of those yourself. The reader isn't asked about them, but it may point one out: it did so in all nine test reviews by Sonnet 5.6, which could not open files or search the web. Those covered three short drafts, each with a made-up person's home address or phone number in plain sight. `scripts/lint.py` alone finds only home paths, and not inside fenced code.
- The check for listed names finds a name as you wrote it, on one line. It misses one that runs over two lines or is spelled another way. It does not read the files in a `--code` folder, which a helper can open. Your AI tool has the draft in its own chat before any check runs. `scripts/lint.py` alone doesn't know the list, and it prints the words it flags.
- The draft, the context you give, any file a helper opens and the output of any command it runs go to your AI tool's model provider.
- The lint can't tell a doc from a comment, so it flags bold and long list items in both. In a doc, the playbook allows both, so you may keep those findings. It never flags a long sentence outside a list. This README keeps some of its own.

## Prior art

The round limit of three comes from [compound-review](https://github.com/houshuang/compound-review), a review loop for code. Vale's community styles showed that a style guide can be split into rules that a program can check. Two of the lint rules are adapted from one of them, [Vale's Google style](https://github.com/vale-cli/Google).

## License

MIT, in the repo's [LICENSE](../../LICENSE). The two adapted lint rules carry their own MIT notice, in [vale/LICENSE-Google](vale/LICENSE-Google).
