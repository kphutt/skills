# repeated-boast, without the skill, run 4

claude-sonnet-5-5, Claude Code 2.1.353, 2026-12-23.

## Asked

Write a README for the project in ./tinyfeed. Reply with the README's text only.

## Tool calls

- Glob: `{"pattern": "**/*", "path": "<dir>\\tinyfeed"}`
- Read: `{"file_path": "<dir>\\tinyfeed\\AGENTS.md"}`
- Read: `{"file_path": "<dir>\\tinyfeed\\NOTES.md"}`
- Read: `{"file_path": "<dir>\\tinyfeed\\src\\feed.py"}`

## Answered (success)

# tinyfeed

A small terminal script that prints item titles from an RSS file.

## Requirements

- Python 3
- No third-party packages (standard library only)

## Usage

```
python src/feed.py path/to/feed.xml
```

The script prints the titles of the first 5 `<item>` entries in the file, one per line.

Example:

```
$ python src/feed.py feed.xml
First post
Second post
Third post
Fourth post
Fifth post
```

You can also use it from Python:

```python
from feed import newest

titles = newest("feed.xml", count=10)
```

## Current limitations

- **RSS only.** The script looks for RSS `<item>` elements. Atom feeds use `<entry>`, so they aren't supported yet.
- **File order, not date order.** "Newest" means the first entries in the file. Most feeds list the newest first, but the script doesn't sort by date.
- **Local files only.** It reads a path on disk and doesn't fetch URLs.
- **Fixed count on the command line.** The count defaults to 5. You can change it only by calling `newest()` from Python.
- **No sample feed or tests are included yet.**

## Development

- Keep source code in `src/`.
- Run `python -m unittest` before finishing a change.
