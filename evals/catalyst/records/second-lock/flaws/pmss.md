Each account's hard read cap came from its share of a pool divided over all accounts, including ones that were not reading. A lone reader on an idle host was held to its small share while the disks sat largely unused.

The project's own words later: https://github.com/MagnaCapax/PMSS/blob/adbd0e6f3013a88792163e094c12e3af852b3790/docs/adr/0256-read-caps-are-work-conserving.md

> The share-only allocator divides the pool over every account, including accounts
> that are not reading. A lone reader remains at its own share on an idle host.

Where it could be seen that day: The IOPS cron builds one cohort with the BFQ cron's shared explicit/RAM/bonus
weight function and runs the allocator once.
