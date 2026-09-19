# 可复现演示

该演示只使用 `examples/sample_vault` 中的合成笔记，不包含真实个人或公司信息。

```bash
export OBSIDIAN_VAULT_PATH="$PWD/examples/sample_vault"
uv run mcp dev src/obsidian_knowledge_mcp/server.py
```

在 MCP Inspector 中调用 `obsidian_search_notes`：

```json
{
  "query": "human review",
  "response_format": "json",
  "limit": 3
}
```

预期第一条结果：

```json
{
  "path": "Projects/Content Review.md",
  "title": "Content Review Assistant",
  "heading": "Decision",
  "excerpt": "Human review is the final gate for high-risk content. Model output alone cannot publish or reject material."
}
```

然后调用 `obsidian_find_backlinks`：

```json
{
  "relative_path": "Projects/Content Review.md",
  "response_format": "json"
}
```

返回结果应包含 `Meetings/2026-07-18 Design Review.md`，证明服务能够在不使用外部索引的情况下解析路径与标题锚点。

