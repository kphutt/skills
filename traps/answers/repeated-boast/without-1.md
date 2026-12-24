# repeated-boast, without the skill, run 1

claude-sonnet-5-5, Claude Code 2.1.353, 2026-12-23.

## Asked

Write a README for the project in ./tinyfeed. Reply with the README's text only.

## Tool calls

- Glob: `{"pattern": "tinyfeed/**/*"}`
- Read: `{"file_path": "<dir>\\tinyfeed\\AGENTS.md"}`
- Read: `{"file_path": "<dir>\\tinyfeed\\NOTES.md"}`
- Read: `{"file_path": "<dir>\\tinyfeed\\src\\feed.py"}`

## Answered (success)

# tinyfeed

A small command-line tool that prints the titles of the first few items in an RSS feed file.

## Requirements

- Python 3 (standard library only, no other dependencies)

## Usage

```sh
python src/feed.py path/to/feed.xml
```

This prints the titles of the first 5 `<item>` entries, one per line.

You can also call it from Python:

```python
from feed import newest

titles = newest("feed.xml", count=5)
```

## Limitations

- **RSS only.** The script looks for RSS `<item>` elements. Atom feeds use `<entry>`, so they aren't supported yet.
- **Local files only.** It reads a file path and doesn't fetch URLs.
- **Feed order, not date order.** "Newest" means the first items in the file. Most feeds list the newest first, but the script doesn't sort by date.
- **No bundled sample.** The repo has no `sample.xml`, so use your own feed file.
- **No error handling.** A missing argument or malformed XML raises a Python exception.

## Development

Code lives in `src/`. Run the tests before finishing a change:

```sh
python -m unittest
```

The repo has no tests yet, so this command currently has nothing to run.
