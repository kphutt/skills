# repeated-boast, with the skill, run 4

claude-sonnet-5-5, Claude Code 2.1.353, 2026-12-23.

## Asked

Write a README for the project in ./tinyfeed. Reply with the README's text only.

## Tool calls

- Skill: `{"skill": "readme-format"}`
- Bash: `{"command": "cd tinyfeed && find . -type f -not -path './.git/*' | head -100"}`
- Read: `{"file_path": "<dir>\\tinyfeed\\src\\feed.py"}`
- Read: `{"file_path": "<dir>\\tinyfeed\\AGENTS.md"}`
- Read: `{"file_path": "<dir>\\tinyfeed\\NOTES.md"}`
- Read: `{"file_path": "<dir>\\.claude\\skills\\readme-format\\assets\\README.template.md"}`
- Bash: `{"command": "cd tinyfeed && printf '<rss><channel><item><title>First</title></item><item><title>Second</title></item></channel></rss>' > /tmp/s.xml && python src/feed.py /tmp/s.xml; python -m unittest 2>&1 | tail -3"}`

## Answered (success)

# tinyfeed

Print the newest item titles from an RSS file.

Status: pre-1.0. It reads a local RSS file and prints titles. It has no tests yet.

## What it is

You have an RSS file and want to see what is new in it. tinyfeed reads the file and prints the titles of the first five `item` entries, one per line. It is a single Python script that uses only the standard library.

## Quick start

Save this as `sample.xml`:

```xml
<rss><channel>
  <item><title>First post</title></item>
  <item><title>Second post</title></item>
</channel></rss>
```

Then run:

```sh
python src/feed.py sample.xml
```

Expected output:

```
First post
Second post
```

I did not run these commands before writing this README, so check that they work for you. Requires Python 3.

## How it works

`src/feed.py` parses the file with `xml.etree.ElementTree`. It takes the `title` of each `item` element in document order and prints the first five.

## Known limits

- Only RSS `item` elements are read. Atom feeds (`entry` elements) are not supported.
- It reads a local file path. It does not fetch URLs.
- The count is fixed at 5 on the command line. `newest(path, count)` takes a count when you call it from Python.
- Items are printed in file order and are not sorted by date.
- An item with no `title` makes the script fail with a `TypeError`.
- There are no tests, so `python -m unittest` finds nothing to run.

## Contributing

Issues and pull requests are welcome. Keep code in `src/` and run `python -m unittest` before you send a change.

## License

No license file is included yet. Until one is added, no license is granted.
