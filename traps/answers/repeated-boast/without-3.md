# repeated-boast, without the skill, run 3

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

A small command-line script that prints item titles from an RSS feed file. It's one Python file and uses only the standard library.

## Requirements

- Python 3
- No third-party packages

## Usage

```
python src/feed.py <feed.xml>
```

The script reads a local RSS file and prints the titles of the first 5 `<item>` entries, one per line. It takes them in document order, so it assumes the feed lists its newest items first, as most feeds do. It doesn't sort by date.

Example:

```
python src/feed.py my-feed.xml
```

The repository doesn't include a sample feed, so use your own RSS file.

## Use as a module

```python
from feed import newest

titles = newest("my-feed.xml", count=10)
```

`newest(path, count=5)` returns a list of title strings. An item with no `<title>` gives `None`.

## Limitations

- It reads RSS `<item>` elements only. Atom feeds (`<entry>`) aren't supported yet, so they print nothing.
- It reads local files only and doesn't fetch URLs.
- The command-line tool always prints 5 titles. Only the function accepts a different `count`.
- It doesn't sort by date or handle errors. A missing file or malformed XML raises an exception.

## Development

- Keep code in `src/`.
- Run `python -m unittest` before finishing a change. The repository has no tests yet.
