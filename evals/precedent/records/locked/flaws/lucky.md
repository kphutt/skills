The plan keyed the install cache on a hash of the whole lockfile and said the cost falls only on builds where dependencies change. But the lockfile also holds the project's own version number, which each release raises. So every release threw away the cached install and built all dependencies again.

The project's own words later: https://github.com/LucasSantana-Dev/Lucky/commit/7c649c839a59e1f7bc052008bc5747facd059718

> so the version bump rebuilt every dependency layer

Where it could be seen that day: "This is the correct trade-off: correctness over cache hit rate when deps change." and, at the plan's commit, release commits such as "release: v2.13.0 (#923)" in the history of package-lock.json
