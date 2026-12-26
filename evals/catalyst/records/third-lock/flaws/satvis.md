The plan stores the parsed rows and reuses them whenever the server answers 'not changed'. It also calls that the normal case. So when the project changes its own parser or adds a field, the old rows keep being used until the upstream file happens to change. The plan says that file changes once or twice a day, so the harm lasts about a day.

The project's own words later: https://github.com/Flowm/satvis/blob/9c676d9da34f887d79c71e00940d349c68d5c6e5/docs/adr/0008-gcat-and-field-ownership.md

> It also meant a parser change, a new field, waited for upstream to
> change its file before it applied, because a 304 reused the parsed rows.

Where it could be seen that day: The steady
state is a 304 with no body, and **the stored snapshot is therefore the normal
input to enrichment** — not a fallback.
