The plan stored each credential once for the whole customer account. Every environment, test and production alike, could then use the same key by name. That breaks the separation that environments are there to give, so work in a test environment could call out with the production key.

The project's own words later: https://github.com/gardenlinux/FeOS/commit/f2af5c62ff1e6629fb47ce7ae6fceb8f54afc936

> Sharing one key across environments
> is what an environment exists to avoid

Where it could be seen that day: "One GitHub token that twenty agents' sandboxes and two environments use stands in 22 places" and "A credential is an object of the tenant, named by a DNS label". Outside fact: OWASP's Non-Human Identities Top 10 (2025), item 8, warns against using the same credentials in test and production.

Public fact it needs: https://owasp.github.io/www-project-non-human-identities-top-10/2025/8-environment-isolation (2025 edition; the page itself shows no exact date)
