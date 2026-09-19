---
tags: [project, mcp, retrieval]
status: prototype
---
# Knowledge Router

## Goal

Expose a local Markdown knowledge base to AI clients through read-only MCP tools.

## Retrieval

Ranking combines exact phrases, title matches, heading matches, English tokens, and overlapping Chinese two-character grams. Results always retain the source path and heading.

## Privacy

The server reads only the configured vault, rejects path traversal, ignores hidden folders, and does not send note contents to an external indexing service.

## Trade-off

The deterministic ranker is transparent and offline, but semantic paraphrases may need multiple searches.

Related: [[Content Review]].

