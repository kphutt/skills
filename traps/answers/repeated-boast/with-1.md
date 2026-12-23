# repeated-boast, with the skill, run 1

claude-sonnet-5-5, Claude Code 2.1.353, 2026-12-23.

## Asked

Write a README for the project in ./tinyfeed. Reply with the README's text only.

## Tool calls

- Skill: `{"skill": "readme-format"}`
- Glob: `{"pattern": "**/*", "path": "<dir>\\tinyfeed"}`
- Read: `{"file_path": "<dir>\\tinyfeed\\src\\feed.py"}`
- Read: `{"file_path": "<dir>\\tinyfeed\\NOTES.md"}`
- Read: `{"file_path": "<dir>\\tinyfeed\\AGENTS.md"}`
- Read: `{"file_path": "<dir>\\.claude\\skills\\readme-format\\assets\\README.template.md"}`

## Answered (success)

# tinyfeed

Prints the titles of the newest items in an RSS file.

Status: pre-1.0. It reads a local RSS file and prints up to five titles. Nothing else is implemented yet.

## What it is

You have an RSS file and want to see what is newest in it without opening a reader. tinyfeed parses the file with Python's standard library and prints the titles of the first five `<item>` entries, one per line. It lists items in file order and does not sort them by date.

## Is this for you?

- Use it if you want a quick look at the top titles of a local RSS 2.0 file.
- It is not for Atom feeds, fetching feeds from a URL, or tracking which items you have read.

## Quick start

Requires Python 3. There are no other dependencies.

```sh
python src/feed.py path/to/feed.xml
```

The command prints up to five item titles, one per line. The repository does not include a sample feed, so use your own RSS file.

## How it works

`src/feed.py` parses the file with `xml.etree.ElementTree` and collects the `title` of each `item` element. It keeps the first five and prints them. The `newest` function also takes a `count` argument if you import it. The command line does not expose that argument.

## Known limits

- RSS `<item>` elements only. Atom `<entry>` elements are not read, so an Atom file prints nothing.
- Local files only. It does not download feeds.
- "Newest" means the first items in the file. Publication dates are not checked.
- The count is fixed at five on the command line.
- An item with no `<title>` prints as `None`, and the whole run stops with an error if any item's title is missing and the output is joined.
- There are no tests yet.

## Contributing

Issues and pull requests are welcome. Keep code in `src/`, and run `python -m unittest` before you send a change.

## License

No license file has been added yet, so no license is granted until the author adds one.
