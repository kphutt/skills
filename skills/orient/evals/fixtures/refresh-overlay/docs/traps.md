# Known traps

- Some feeds use `<published>` and some use `<pubDate>`. Handle both.
- A feed can be empty. `newest` must return an empty list, not fail.
