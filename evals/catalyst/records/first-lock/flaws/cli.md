The plan refuses to start native Postgres when the tool runs as root, says there will be no switch to another user, and tells people to use Docker instead. Root is the normal user inside containers and sandboxes, and those often have no Docker engine. In those places the rule leaves no way to run the local database stack. The plan lists the limit as a downside but does not say how common that setting is.

The project's own words later: https://github.com/supabase/cli/blob/b42c8917509717ebfa434c47cdb520ad511d306b/docs/adr/0029-native-postgres-privilege-step-down.md

> Containers and agent sandboxes commonly run the CLI as root without a container engine, so that
> rule leaves no working runtime there.

Where it could be seen that day: Plan: "Native Postgres is refused when the process uid is 0 (`initdb` refuses root). There is no
uid-drop. Use `--runtime docker`." Outside fact: containers run as root unless told otherwise and have no Docker engine inside by default; Docker's own documentation has said so for years before 2026.

Public fact it needs: https://www.docker.com/blog/understanding-the-docker-user-instruction/ (Docker's own blog: containers run as UID 0 by default; published 2024-06-26)
