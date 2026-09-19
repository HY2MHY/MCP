# Architecture

## Boundary

The server is a local, single-user, read-only adapter between an MCP client and one configured Obsidian vault. It does not sync, mutate, embed, or upload notes.

```text
MCP client
  -> typed MCP tool schema and read-only annotations
  -> server.py (transport + validation)
  -> engine.py (safe paths + parsing + ranking + pagination)
  -> local Markdown files
```

## Retrieval pipeline

1. Enumerate `.md` files while excluding hidden and operational directories.
2. Read UTF-8 with replacement for malformed bytes.
3. Extract title, front-matter/inline tags, headings, and wiki links.
4. Split notes at Markdown headings, with a 4,000-character chunk ceiling.
5. Rank chunks with explicit phrase, title, heading, token, and Chinese 2-gram weights.
6. Return a bounded excerpt plus source path, heading, tags, score, and pagination metadata.
7. Read a selected note or section only when the client needs full evidence.

## Why lexical first

The original use case required privacy, inspectable decisions, Chinese support, and zero external infrastructure. Lexical retrieval is reproducible and easy to debug. Embeddings are a proposed baseline comparison, not an implemented claim.

## Trust and permission model

- The OS user launching the process already has access to the vault.
- Every tool is `read_only_hint=True` and `open_world_hint=False`.
- Resolved paths must remain below the configured root.
- Absolute host paths are never returned.
- No shell command, network request, note write, or delete capability is exposed.

Annotations are UX hints, not authorization. The path resolver is the security control.

## Context controls

- Result counts are bounded at the schema level.
- Lists and searches expose `has_more` and `next_offset`.
- Search excerpts are limited to 700 characters.
- Reads accept a heading and `max_chars` up to 25,000.
- Markdown rendering has a final 25,000-character ceiling.

