The plan stored version and message type on the tree although both can be read from the message header at any time. That made a second copy that edits to the tree would not update, while the plan claimed there were no sync concerns.

The project's own words later: https://github.com/rethinkhealth/glion/blob/7abbaa2899194812272fafa1a4f5d453aec3b6b0/docs/adr/0014-file-data-vs-node-data.md

> **Derivable data stored as if it were enrichment.** Delimiters and message info can be re-derived from the tree at any time

Where it could be seen that day: We will store message metadata in **`Root.data.messageInfo`** only, following the same pattern as delimiter storage (`Root.data.delimiters`). Also: 'No synchronization concerns'.
