# Case study: from an internal summer retrieval module to a public MCP project

## Context

A real need emerged during a summer automation project: before an agent executed a workflow, it needed to query local business knowledge and skill instructions, then trace source material when evidence was required. The first implementation validated the value of topic routing, concise snippets, and source retention. However, it was tightly coupled to internal directories, people, and production context, so publishing it directly would have been inappropriate.

## My ownership

- Abstracted the internal requirement into a general Obsidian retrieval use case.
- Defined the public boundary and removed company data, chat records, platform identifiers, and personal information.
- Rebuilt the tool interface, validation, and read-only annotations for MCP Python SDK 2.x.
- Added Chinese retrieval, pagination, backlinks, path safety, and synthetic examples.
- Wrote unit tests, protocol integration tests, a frozen evaluation set, and failure analysis.

## Key decisions

1. **Workflow tools instead of a file API:** the tools follow “search → read evidence → traverse links,” rather than merely wrapping `read_file`.
2. **Local lexical retrieval first:** v0.1 avoids an external vector store to preserve explainability, zero credentials, and a clear privacy boundary.
3. **Section-level results:** search does not return whole notes. The client reads full evidence only after confirming relevance.
4. **Public reconstruction, not a code dump:** the reusable design is preserved, while synthetic data replaces proprietary context.

## Current result

The repository is a runnable prototype with five read-only tools, a synthetic vault, automated tests, and public-safe documentation. It has not yet been benchmarked on a large real vault or compared against semantic retrieval, so it does not claim production readiness or superior retrieval accuracy.

