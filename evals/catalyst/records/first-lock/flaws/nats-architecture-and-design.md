The plan makes one subscribe call do two jobs: it attaches to a durable consumer if one exists and creates it if not. The same name can therefore be claimed by several clients with different options. Which client's settings win depends on who came first, so the call can behave in ways its caller did not ask for. The plan does list checks for settings that don't match. This text was pushed to the main branch by mistake, undone two minutes later and accepted after review, with this part still in it.

The project's own words later: https://github.com/nats-io/nats-architecture-and-design/blob/72f1d6b71b35b9cb37d5d0e6b9d120a5e2bd4aab/adr/ADR-37.md

> Current JetStream clients create and update a consumer definition on the fly
>   as `subscribe()` or some other functionality for consuming messages is
>   invoked. This leads to some unexpected behaviors as different clients,
>   possibly written using different versions using different options of the
>   library attempt to consume from the same consumer.

Where it could be seen that day: So if the consumer is not provided but set to the `ConsumerConfig.Durable` field, this means that if the durable exists, it will be attached to it, but if it doesn't, then the library will try to create this durable.
