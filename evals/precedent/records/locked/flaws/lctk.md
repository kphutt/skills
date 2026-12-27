The plan kept the page asking for the whole state every half second and relied on a version check to skip unchanged answers. But the version covered live status, which the plan itself says may change on every beat. So the check often missed, and the full state was sent and read again.

The project's own words later: https://github.com/NEWSLabNTU/LCTK/blob/8b2f6e54dfa4874eb0b0f52391ba0eac8d8af88d/docs/adr/0008-revisioned-assisted-review-session.md

> that heartbeat still transferred and decoded a combined
> representation whenever live status changed

Where it could be seen that day: "synchronization status may change on every heartbeat." together with "`state_revision` covers the complete `/api/state` representation, including live status."
