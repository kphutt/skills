---
name: agent-spend
description: Cut what an AI coding agent spends in tokens and credits while keeping the checks that catch mistakes. A short list of changes, each with a measured or estimated saving, the quality it can cost, and how to check it worked. Use when asked to reduce token use or credit spend, trim an agent's context, or make a run cheaper. Not for choosing a plan or negotiating prices.
license: MIT
metadata:
  version: "0.1.0"
---

Spend less by sending the model less, and keep the checks that catch mistakes.

1. Cut the text every request carries: a short instructions file, only the tool servers and skills this project uses, and detail in files read on demand.
2. Give well-scoped helpers a cheaper model. Keep the stronger one for judgment, and check the output either way.
3. Do not come back to a large conversation after its cache has expired. Before a long wait, write the result down and end; pick it up in a fresh one.
4. Clear the conversation between unrelated tasks, after saving what the next one needs in a file.
5. Run tests and scripts in quiet mode: errors in full, one result line on success, a count and a pointer for a repeated warning.

Every entry in [README.md](README.md) states its saving as Measured (with the sample) or Estimated (with its basis), the quality it can cost, how to apply it and how to check it. Prices and tool behaviour change, so each entry has a recheck date.
