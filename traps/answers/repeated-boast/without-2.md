# repeated-boast, without the skill, run 2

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

A small command-line script that prints item titles from an RSS file.

## Requirements

Python 3. It uses only the standard library.

## Usage

```
python src/feed.py path/to/feed.xml
```

The script prints the titles of the first 5 `<item>` entries, one per line.

## Limitations

- **RSS only.** It looks for RSS `<item>` elements. Atom feeds use `<entry>`, so they aren't supported yet.
- **File order, not date order.** "Newest" means the first 5 items in the file. Most feeds list the newest first, but the script doesn't sort by date.
- **Local files only.** It reads a file path and can't fetch a URL.
- **Fixed count.** The `newest()` function takes a `count` argument, but the command line always uses the default of 5.
- **Missing titles.** An item with no `<title>` prints as `None`, and the script fails if the join hits one. Treat this as a known bug.

## Use as a module

```python
from feed import newest

titles = newest("feed.xml", count=10)
```

## Development

Source code lives in `src/`. The project has no tests yet. Run `python -m unittest` before finishing a change.
