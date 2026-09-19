from pathlib import Path

import pytest
from mcp import Client

from obsidian_knowledge_mcp.server import mcp


@pytest.fixture()
def anyio_backend():
    return "asyncio"


@pytest.fixture()
async def client(monkeypatch: pytest.MonkeyPatch):
    sample = Path(__file__).parents[1] / "examples" / "sample_vault"
    monkeypatch.setenv("OBSIDIAN_VAULT_PATH", str(sample))
    async with Client(mcp, raise_exceptions=True) as connected:
        yield connected


@pytest.mark.anyio
async def test_tools_are_discoverable(client: Client) -> None:
    result = await client.list_tools()
    names = {tool.name for tool in result.tools}
    assert names == {
        "obsidian_search_notes",
        "obsidian_read_note",
        "obsidian_list_notes",
        "obsidian_find_backlinks",
        "obsidian_vault_stats",
    }


@pytest.mark.anyio
async def test_search_tool_returns_structured_content(client: Client) -> None:
    result = await client.call_tool(
        "obsidian_search_notes",
        {"query": "human review", "response_format": "json"},
    )
    assert result.is_error is False
    payload = result.structured_content["result"]
    assert payload["total"] >= 1
    assert payload["items"][0]["path"] == "Projects/Content Review.md"
