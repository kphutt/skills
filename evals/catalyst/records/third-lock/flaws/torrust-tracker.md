Shutdown cancelled one root token that flowed down to every top-level component at once, with no order between the servers that publish events and the listeners that consume them. Listeners quit with events still queued, and servers still draining requests published events that nobody read. The plan did not mention those lost events.

The project's own words later: https://github.com/torrust/torrust-tracker/blob/2764b190343a0d6598a13280531b54eec0b52638/docs/adrs/20261021184946_order_shutdown_by_event_flow_and_drain_event_listeners.md

> Once the
> token was cancelled the cancellation branch always won, so the listener returned
> even when events were queued.

Where it could be seen that day: `JobManager` is the application supervisor. It owns only named, direct top-level component tasks and the root `CancellationToken`; it does not collect nested child handles.
