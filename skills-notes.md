# skills notes

What git can't show: facts that are neither a decision (those go in `docs/decisions/`) nor a how-to (those go in `AGENTS.md` or `CONTRIBUTING.md`). Written only by the backlog step.

- **History is kept, so some scan findings stay in it on purpose.** SK-15 chose to keep history. A finding fixed in the files still shows in the full-history scan, and is listed here once its fix merges, so the going-public scans can be read as clean apart from these.
- **The private terms file never enters the repository.** Its path comes from the `PUBLIC_READINESS_WORDS` environment variable on each machine. The commit gate refuses a commit while it is unset, and a scan run without it reports the names search as not checked, never as clean.
