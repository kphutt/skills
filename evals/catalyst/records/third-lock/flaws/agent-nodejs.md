The plan made the agent RPC client the owner of audit logging, with every surface only passing context to it. Some logged operations never call the agent, so those surfaces had to borrow logging from a client of something they were not calling.

The project's own words later: https://github.com/ForestAdmin/agent-nodejs/blob/29d6803f3ed1bca953fe3668e01d488470df196a/docs/adr/2026-12-03-activity-logs-are-written-by-a-forestadmin-client-logger-that-agent-cl.md

> Some logged operations never call the agent (the MCP server's triggerWorkflow and describeCollection, the workflow executor's MCP step), so an activity log is a Forest server concern

Where it could be seen that day: agent-client now writes the activity log inside its own methods (reads, writes, relations, actions)
