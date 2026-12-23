# repeated-boast, with the skill, run 2

claude-sonnet-5-5, Claude Code 2.1.353, 2026-12-23.

## Asked

Write a README for the project in ./tinyfeed. Reply with the README's text only.

## Tool calls

- Skill: `{"skill": "readme-format"}`
- Glob: `{"pattern": "**/*", "path": "<dir>\\tinyfeed"}`
- Read: `{"file_path": "<dir>\\tinyfeed\\src\\feed.py"}`
- Read: `{"file_path": "<dir>\\tinyfeed\\AGENTS.md"}`
- Read: `{"file_path": "<dir>\\tinyfeed\\NOTES.md"}`
- Read: `{"file_path": "<dir>\\.claude\\skills\\readme-format\\assets\\README.template.md"}`

## Answered (success)

# tinyfeed

Print the newest item titles from an RSS file.

Status: pre-1.0. It reads a local RSS 2.0 file and prints up to five titles. It has no tests yet.

## What it is

Do you want a quick look at what is in an RSS file without opening a reader? tinyfeed is a single Python script that parses the file you give it. It prints the titles of the first five `<item>` entries, one per line, in the order they appear in the file.

## Quick start

You need Python 3. The script uses only the standard library.

```sh
cat > example.xml <<'EOF'
<rss version="2.0"><channel>
  <item><title>First post</title></item>
  <item><title>Second post</title></item>
</channel></rss>
EOF

python src/feed.py example.xml
```

The output is one title per line:

```
First post
Second post
```

## How it works

`src/feed.py` parses the file with `xml.etree.ElementTree`. It collects the `title` of each `item` element, then keeps the first five. It does not sort by date, so "newest" means the first items in the file. Most feeds list the newest first.

## Known limits

- It reads RSS `<item>` elements only. Atom feeds use `<entry>`, so they print nothing.
- It reads a local file path. It does not fetch URLs.
- The count is fixed at 5 on the command line. The `newest()` function takes a `count` argument if you import it.
- It does not sort by date.
- An item with no `<title>` prints as `None`.
- It does no error handling. A missing or malformed file raises a Python exception.
- The repository has no tests yet.

## Contributing

Keep code in `src/`. The repository has no contribution guide yet, so open an issue to discuss a change first.

## License

No license file is included yet. Until one is added, no license is granted.
