The plan sent every cached item, Wagtail's included, to a table in the same PostgreSQL database. [cut: a passage] They also fill the cache's 300 places and push out the values it was set up to share.

The project's own words later: https://github.com/WesternFriend/westernfriend.org/blob/e17abed5e6ec5b22392c4aa107d9df001b49037f/docs/ADRs/0008-rendition-cache-and-site-root-paths.md

> so the cache adds queries instead of saving them

Where it could be seen that day: "every cache lookup is a database query" and "Wagtail's cache-backed features and future application caching also needed a backend shared across workers." Outside fact: Wagtail's docs say rendition lookups go to a cache named "renditions" or else the default one (version 7.1, 2025, and earlier).

Public fact it needs: https://docs.wagtail.org/en/v5.0.2/advanced_topics/performance.html (June 2023)
