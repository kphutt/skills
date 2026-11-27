# skills archive

Closed work, newest first. Open work is in [skills-backlog.md](skills-backlog.md). Written only by the backlog step.

| # | Closed | Item | What wrapped up | Shipped in | Release |
|---|---|---|---|---|---|
| <a id="sk-15"></a>SK-15 | 2026-11-27 | Decide on history | Keep the full history and go public with it, never a fresh-history copy. Findings that stay in history are listed as accepted in the notes. | Decided in [the v0.1 plan](docs/plans/ship-text-v0.1-release.md), step 0 | Unreleased |
| <a id="sk-14"></a>SK-14 | 2026-11-27 | Make pull requests, issues and releases public-safe | `public_readiness.py --github kphutt/skills` reported the PR and issue text clean. There are no releases, and the wiki has no pages. Run again on the day of the switch (SK-8). | Scan run on 2026-11-27 | Unreleased |
| <a id="sk-13"></a>SK-13 | 2026-11-27 | Remove private local paths | `public_readiness.py` reported `[private path scrub] clean` over all refs. | Scan run on 2026-11-27 | Unreleased |
| <a id="sk-12"></a>SK-12 | 2026-11-27 | Remove personal email from commit metadata | `public_readiness.py` reported `[personal email scrub] clean`: every author and committer address is a GitHub noreply address. | Scan run on 2026-11-27 | Unreleased |
| <a id="sk-11"></a>SK-11 | 2026-11-27 | Scan all of history for secrets | `gitleaks git --log-opts="--all" .` scanned 9 commits and found no leaks. Run again on the day of the switch (SK-8). | Scan run on 2026-11-27 | Unreleased |
