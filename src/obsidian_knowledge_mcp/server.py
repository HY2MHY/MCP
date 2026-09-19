"""MCP 2.x adapter for the local Obsidian search engine."""

from __future__ import annotations

import os
from typing import Annotated, Literal

from mcp.server import MCPServer
from mcp.types import ToolAnnotations
from pydantic import Field

from .engine import VaultIndex, format_response

SERVER_NAME = "obsidian_knowledge_mcp"
VAULT_ENV_VAR = "OBSIDIAN_VAULT_PATH"

mcp = MCPServer(
    SERVER_NAME,
    instructions=(
        "Read-only local Obsidian retrieval. Start with obsidian_search_notes for a topic, "
        "use obsidian_read_note for evidence, and use obsidian_find_backlinks to follow the graph."
    ),
)

READ_ONLY = ToolAnnotations(read_only_hint=True, open_world_hint=False)
ResponseFormat = Literal["json", "markdown"]


def _vault() -> VaultIndex:
    root = os.environ.get(VAULT_ENV_VAR, "").strip()
    if not root:
        raise ValueError(
            f"{VAULT_ENV_VAR} is not set. "
            "Point it at your Obsidian vault directory and restart the server."
        )
    return VaultIndex(root)


@mcp.tool(title="Search Obsidian notes", annotations=READ_ONLY)
def obsidian_search_notes(
    query: Annotated[
        str,
        Field(
            min_length=1, max_length=500, description="Topic, phrase, or question to search for."
        ),
    ],
    prefix: Annotated[
        str, Field(max_length=300, description="Optional vault-relative folder prefix.")
    ] = "",
    tag: Annotated[
        str | None, Field(max_length=100, description="Optional tag, with or without #.")
    ] = None,
    limit: Annotated[int, Field(ge=1, le=50, description="Maximum chunks to return.")] = 8,
    offset: Annotated[int, Field(ge=0, description="Pagination offset.")] = 0,
    response_format: ResponseFormat = "markdown",
) -> str | dict:
    """Search Markdown notes using deterministic phrase, token, and Chinese 2-gram ranking.

    Use this first for topical discovery or paraphrased questions. Results include vault-relative
    paths, headings, excerpts, tags, scores, and pagination metadata. The tool is local and
    read-only.
    If results are broad, add `prefix` or `tag`; if `has_more` is true, request `next_offset`.
    """
    data = _vault().search(query, prefix=prefix, tag=tag, limit=limit, offset=offset)
    return format_response(data, response_format)


@mcp.tool(title="Read an Obsidian note", annotations=READ_ONLY)
def obsidian_read_note(
    relative_path: Annotated[
        str, Field(min_length=1, max_length=500, description="Vault-relative Markdown path.")
    ],
    heading: Annotated[
        str | None, Field(max_length=300, description="Optional exact heading to read.")
    ] = None,
    max_chars: Annotated[
        int, Field(ge=500, le=25_000, description="Maximum returned characters.")
    ] = 12_000,
) -> dict:
    """Read one note or one heading after discovering its path.

    Paths are resolved inside the configured vault, and traversal outside it is rejected. Use an
    exact heading to keep long notes concise. Returns content, tags, truncation state, and source
    path.
    """
    return _vault().read_note(relative_path, heading=heading, max_chars=max_chars)


@mcp.tool(title="List Obsidian notes", annotations=READ_ONLY)
def obsidian_list_notes(
    prefix: Annotated[
        str, Field(max_length=300, description="Optional vault-relative folder prefix.")
    ] = "",
    tag: Annotated[str | None, Field(max_length=100, description="Optional tag filter.")] = None,
    limit: Annotated[int, Field(ge=1, le=100, description="Maximum notes to return.")] = 20,
    offset: Annotated[int, Field(ge=0, description="Pagination offset.")] = 0,
    response_format: ResponseFormat = "markdown",
) -> str | dict:
    """Browse note titles and paths with optional folder and tag filters.

    Use when you know the folder or tag but not the exact note name. Results are sorted by path and
    paginated; continue with `next_offset` when `has_more` is true.
    """
    data = _vault().list_notes(prefix=prefix, tag=tag, limit=limit, offset=offset)
    return format_response(data, response_format)


@mcp.tool(title="Find Obsidian backlinks", annotations=READ_ONLY)
def obsidian_find_backlinks(
    relative_path: Annotated[
        str, Field(min_length=1, max_length=500, description="Target vault-relative note path.")
    ],
    limit: Annotated[int, Field(ge=1, le=100, description="Maximum backlinks to return.")] = 20,
    offset: Annotated[int, Field(ge=0, description="Pagination offset.")] = 0,
    response_format: ResponseFormat = "markdown",
) -> str | dict:
    """Find notes that link to a target through Obsidian `[[wikilinks]]`.

    Use after reading a note to discover related decisions, meetings, or follow-up pages. Matching
    supports note names, vault-relative paths, aliases, and heading anchors. It never edits the
    graph.
    """
    data = _vault().backlinks(relative_path, limit=limit, offset=offset)
    return format_response(data, response_format)


@mcp.tool(title="Summarize Obsidian vault", annotations=READ_ONLY)
def obsidian_vault_stats() -> dict:
    """Return a compact health snapshot of the configured vault.

    The response includes note count, wikilink count, distinct tag count, and top tags. Use it to
    understand vault size before browsing; do not use it for note content retrieval.
    """
    return _vault().stats()


def main() -> None:
    """Run the server over stdio."""
    mcp.run()


if __name__ == "__main__":
    main()
