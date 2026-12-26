The approval card was built by adding each new edit's own change onto the card carried from the earlier task, and nothing ever recomputed it from the entity. A wrong carried card stayed wrong, an edit that started no workflow run never appeared, and with two open tasks the carried card was an arbitrary one.

The project's own words later: https://github.com/open-metadata/OpenMetadata/blob/c125a15625495bb801c0a8b0fdd84a6d5c65fe67/docs/decisions/2026-11-26-an-approval-preview-lists-the-change-since-its-cycle-began.md

> Nothing ever recomputed it, so it went wrong in three ways that persisted for the rest of
> the cycle:

Where it could be seen that day: An approval task's Proposed Changes card is a running merge: each edit in an approval cycle supersedes the open task, and the new task folds that edit's own hop
