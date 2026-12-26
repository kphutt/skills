The plan chose a self-hosted identity provider that the team had never run, for installations that need a long support life. The product shipped new versions very often and offered no long-term-support line, and the plan did not weigh that.

The project's own words later: https://github.com/greenriver/hmis-warehouse/blob/90cdc6e9f032e10c411b3972bd5bee1c2bc2b8fa/docs/adr/0008-identity-management.md

> Rejected before deployment due to reliability concerns: rapid codebase churn and an aggressive release cycle with no long-term-supported versions, making it unsuitable for the support lifecycle Open Path installations require.

Where it could be seen that day: We will install and host a copy of [Zitadel](https://zitadel.com) as an identity provider for both development and deployed installations. Outside fact: Zitadel's GitHub release list shows a new minor version every few weeks from mid 2023 through October 2024 and no long-term-support line in that list.

Public fact it needs: https://github.com/zitadel/zitadel/releases (v2.28.0 on 2023-06-01 to v2.64.0 on 2024-10-22, about 37 minor versions, no long-term-support line)
