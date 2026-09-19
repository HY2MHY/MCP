# PRD: Obsidian Knowledge MCP v0.1

## Target user

Individuals who use Obsidian for project, research, and meeting knowledge and want MCP-capable AI clients to access local notes safely.

## Core jobs

- Find relevant note sections using natural language.
- Open source evidence and optionally limit the response to one heading.
- Discover meetings, decisions, or follow-ups through backlinks.
- Understand vault size and tag distribution before retrieval.

## Acceptance criteria

- Every tool is read-only; no file writes, deletes, or network transmission.
- Path traversal attempts fail with an actionable error.
- Search and list operations support `limit` and `offset`.
- Results preserve vault-relative paths and section provenance.
- Chinese queries can retrieve key concepts through overlapping 2-grams.
- The example vault contains no real personal or company data.
- Unit tests and in-memory MCP integration tests pass.

## Non-goals

- Not an Obsidian sync service or editor plugin.
- Not a remote multi-tenant deployment.
- Does not claim semantic search or a complete RAG system.
- Does not parse PDFs, images, OCR output, or attachments.

