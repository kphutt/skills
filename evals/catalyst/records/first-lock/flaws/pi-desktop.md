A card attached to one past Write or Edit message was built from the current Git working-tree diff. A commit erased the evidence, and a later edit to the same file made an old message show work it never did.

The project's own words later: https://github.com/vastsa/PI-Desktop/blob/e504b4b95a9171249445f5c960f1e4a20acf2539/docs/adr/0043-message-owned-review-snapshots-and-rollback.md

> The previous Review implementation rebuilt each card from the current Git working
> tree, so a commit removed the evidence for an earlier tool message and a later
> edit to the same path could make an old message describe work it never performed.

Where it could be seen that day: A card reflects the current bounded working-tree diff for its path. External
  edits or later edits to the same file therefore update the card together
  with the Review tab; the renderer does not invent a second diff timeline.
