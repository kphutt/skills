To spare users a database, the plan stores the control plane's records as plain files in object storage. The project then has to build and keep up what a database gives for free: safe writes, filtering and moving old records. Its own text lists what comes with that: one writer per object, an extra controller to run, and fewer features that can be designed later.

The project's own words later: https://github.com/pipe-cd/pipecd/blob/b6f8b37f5bb21db69e209a25e33297b8802475f8/docs/rfcs/0008-simplify-datastore.md

> The implementation was removed due to maintenance complexity and reliability concerns.

Where it could be seen that day: We have to keep in mind to avoid complex objects which possible be updated by multiple writers, which limits the number of possibilities we can choose when designing the feature.
