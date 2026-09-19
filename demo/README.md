# Reproducible demo

This demo uses only the synthetic notes under `examples/sample_vault`.

```bash
export OBSIDIAN_VAULT_PATH="$PWD/examples/sample_vault"
uv run mcp dev src/obsidian_knowledge_mcp/server.py
```

In MCP Inspector, call `obsidian_search_notes` with:

```json
{
  "query": "human review",
  "response_format": "json",
  "limit": 3
}
```

Expected first result:

```json
{
  "path": "Projects/Content Review.md",
  "title": "Content Review Assistant",
  "heading": "Decision",
  "excerpt": "Human review is the final gate for high-risk content. Model output alone cannot publish or reject material."
}
```

Then call `obsidian_find_backlinks` with:

```json
{
  "relative_path": "Projects/Content Review.md",
  "response_format": "json"
}
```

The result includes `Meetings/2026-07-18 Design Review.md`, demonstrating path and heading-anchor resolution without exposing an external index.

