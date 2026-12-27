The plan dropped any newer record that broke a rule and went on serving the old one, with nothing but a line in the server's own log. The token's owner and the wallets reading the service could not tell that an update had been refused, or why. [cut: a passage]

The project's own words later: https://github.com/cardano-foundation/cf-token-metadata-registry/blob/34032cacf1e680639420c9241423d2c912be589e/adr/019-validation-errors-reported-not-enforced.md

> A dropped token is invisible. Its owner cannot tell why it doesn't show, and a wallet cannot decide for itself.

Where it could be seen that day: "rejected datum is logged with a WARN and not stored" and "Rejected datums are missing required fields, so they have nothing usable to serve."
