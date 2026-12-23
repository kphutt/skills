# tinyfeed backlog

Next ID: TF-9

## Features

| Feature | Outcome | Done when | Rows |
|---|---|---|---|
| Reliable parsing | A user's feed never crashes the tool | The tool reads the three sample feeds | TF-6 |
| Nicer output | A user reads items with dates and links | Output shows date and link | TF-3, TF-7, TF-8 |
| Housekeeping | A contributor can run tests in one command | `python -m unittest` runs | TF-2, TF-5 |

## In progress

| ID | Item | Who | Next step | Done when |
|---|---|---|---|---|
| - | none | - | - | - |

## Blocked

| ID | Item | Who | Next step | Done when | Since |
|---|---|---|---|---|---|

## Ready to build

| ID | Item | Who | Next step | Done when |
|---|---|---|---|---|
| TF-6 | Read Atom feeds | agent | Start in `src/feed.py` | Atom sample prints |
| TF-3 | Print the date of each item | agent | Start in `src/feed.py` | Output shows each item's date |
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
