The plan left the shared build cache as a line each developer adds to their own shell. It also says worktrees there are often made by tools. A tool never reads the guide or sets that line, so in the common case the cache was simply not used and every new worktree built everything again. [cut: a passage]

The project's own words later: https://github.com/dgopsq/netgrep/blob/8cd4dbdc9793bf6eef00d37f26874f57b5fd49bc/docs/decisions/0014-sccache-not-a-shared-target-dir.md

> 0012 listed this as a cost; it turned out to be the common path.

Where it could be seen that day: "The cache is opt-in and per-machine, so it is invisible to anyone who clones and does not read `CONTRIBUTING.md`." and "is inherited by subprocesses and agent-spawned worktrees for free"
