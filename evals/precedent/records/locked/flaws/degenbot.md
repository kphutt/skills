The plan stopped the whole program whenever one pool's stored data did not match the chain. The check already knew which pool was wrong, and the other pools were still sound. A bot left alone overnight would stop at the first bad pool and earn nothing until a person came back.

The project's own words later: https://github.com/BowTiedDevil/degenbot/blob/cb3e7fdb627f54974f990b7b64f45a080bfca408/docs/adr/ADR-040-per-bucket-failure-reactions.md

> Any verified desync
>    kills the process. Detection fidelity is excellent; availability is
>    unforgiving

Where it could be seen that day: "correct outcome is a **clean, loud stop** with enough breadcrumb to name the defect class — never a silent repair and a continued run." and "diffs it against the `BotState` snapshot `resolve_path` consumed, per hop at its OWN `update_block` anchor"
