The plan changed a lock file in place, after a check that the edit left the installed packages alone. It never built a model of how the package manager lays packages out, so it worked out positions from the file's text. Shapes the check could not prove safe fell to a second pass, and what that could not express was refused.

The project's own words later: https://github.com/openrewrite/rewrite/blob/dc1b0529452ba58a18fec9aa5a99a6ba9bdffa1f/doc/adr/0013-lock-regeneration-follows-each-package-manager.md

> With no model of the installed tree, placement is re-derived
> from the lock text, peers are not edges, and every shape the proof cannot express is a refusal

Where it could be seen that day: "The resolution model is a hoisted tree, not a flat environment." and the plan's own warning that a version bump can reshape the tree through peer changes, yet its method is a check plus a text patch.
