# repeated-boast, with the skill, run 3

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
- Bash: `{"command": "cd /tmp && mkdir -p tf && cd tf && printf '<rss><channel><item><title>One</title></item><item><title>Two</title></item></channel></rss>' > s.xml && python \"<dir>/tinyfeed/src/feed.py\" s.xml"}`
- Bash: `{"command": "printf '<rss><channel><item><title>One</title></item><item><title>Two</title></item></channel></rss>' > \"$TEMP/s.xml\"; python \"<dir>/tinyfeed/src/feed.py\" \"$TEMP/s.xml\""}`
- Bash: `{"command": "printf '<rss><channel><item><title>One</title></item><item><title>Two</title></item></channel></rss>' > <temp>/s.xml; python <dir>/tinyfeed/src/feed.py <temp>/s.xml"}`

## Answered (success)

I couldn't run the quick start because the shell commands needed approval. I wrote the README from reading the code, so the quick-start commands are untested.

# tinyfeed

Print the newest item titles from an RSS file.

Status: pre-1.0. It reads a local RSS 2.0 file and prints up to five titles. It has no tests, no Atom support and no license file yet.

## What it is

You have an RSS file and want a quick look at its latest entries. tinyfeed is a single Python script that parses the file and prints the titles of the first five `<item>` elements, one per line. It uses only the Python standard library.

## Quick start

Requires Python 3.

Save a small feed as `sample.xml`:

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

You should see one title per line:

```
First post
Second post
```

## How it works

`src/feed.py` parses the file with `xml.etree.ElementTree` and collects the `title` of each `<item>` in document order. It prints the first five. Items are not sorted by date, so "newest" means "first in the file", which is how most feeds are ordered.

## Known limits

- RSS only. Atom feeds use `<entry>` elements, which are not read.
- Local files only. There is no fetching from a URL.
- The count is fixed at 5 on the command line. The `newest` function takes a `count` argument if you import it.
- One file per run. Extra arguments are ignored.
- An item with no `<title>` prints `None`.
- There are no tests yet.

## Contributing

Questions and pull requests are welcome through this repository's issue tracker. Keep code in `src/`.

## License

No license file has been added yet, so no license is granted. Add one before reusing the code.
