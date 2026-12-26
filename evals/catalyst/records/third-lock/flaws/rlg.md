The plan adds `reqwest` with rustls-tls and `tonic` as the next two transports. Those bring in `webpki-roots`, whose licence is not on the project's allow list in deny.toml, and `ring`, which brings duplicate crate versions. The project's own check denies both. The plan talks about the cargo-deny gate but never checks the new dependencies against it.

The project's own words later: https://github.com/sebastienrousseau/rlg/blob/11d39e7559d730cff79aaef0ad6292c3e3daf09d/docs/adr/0015-otlp-local-collector-transport.md

> `cargo deny
> --all-features` failed on them: `webpki-roots` is licensed
> CDLA-Permissive-2.0, outside the allow list, and `ring` pulled
> duplicate `getrandom` (0.2) and `windows-sys` (0.52) versions.

Where it could be seen that day: Plan: "Add `async` feature: `reqwest` (rustls-tls default)". File that day: deny.toml, whose [licenses] allow list has no CDLA-Permissive-2.0 and whose [bans] says multiple-versions = "deny". Outside fact: webpki-roots has been under CDLA-Permissive-2.0 since 0.26.11 and 1.0.0, published on crates.io on 2025-05-06, fourteen months before the plan.

Public fact it needs: https://crates.io/api/v1/crates/webpki-roots/1.0.0 (licence CDLA-Permissive-2.0, published 2025-05-06)
