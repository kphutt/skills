# tinyfeed backlog

Next ID: TF-9

## Features

| Feature | Outcome | Done when | Rows |
|---|---|---|---|
| Reliable parsing | A user's feed never crashes the tool | The tool reads the three sample feeds | TF-4, TF-6 |
| Nicer output | A user reads items with dates and links | Output shows date and link | TF-3, TF-7, TF-8 |
| Housekeeping | A contributor can run tests in one command | `python -m unittest` runs | TF-2, TF-5 |

## In progress

| ID | Item | Who | Next step | Done when |
|---|---|---|---|---|
| TF-3 | Print the date of each item | agent | PR #12 is open. Waiting on: the maintainer's review of it; then merge it | Output shows each item's date |

## Blocked

| ID | Item | Who | Next step | Done when | Since |
|---|---|---|---|---|---|
| TF-6 | Read Atom feeds | agent | Waiting on: TF-4 | Atom sample prints | 2026-12-01 |

## Ready to build

| ID | Item | Who | Next step | Done when |
|---|---|---|---|---|
| TF-4 | Skip items with no title instead of crashing | agent | Start in `src/feed.py`, see `docs/traps.md` | A feed with an untitled item prints the others |
| TF-7 | Print the link of each item | agent | Start in `src/feed.py` | Output shows each link |
| TF-5 | Add a test for `newest` | agent | Add `tests/test_feed.py` | `python -m unittest` passes with one test |

## Needs definition

| ID | Item | Who | Next step | Done when |
|---|---|---|---|---|
| TF-8 | Colour the output | maintainer | Missing: which terminals to support | - |

## On hold

| ID | Item | Who | Next step | Done when |
|---|---|---|---|---|
| TF-2 | Publish to a package index | maintainer | Ready: all checks done | The package installs from the index |
