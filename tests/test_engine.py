from pathlib import Path

import pytest

from obsidian_knowledge_mcp.engine import VaultIndex


@pytest.fixture()
def vault(tmp_path: Path) -> VaultIndex:
    (tmp_path / "Projects").mkdir()
    (tmp_path / "Meetings").mkdir()
    (tmp_path / ".obsidian").mkdir()
    (tmp_path / "Projects" / "Atlas.md").write_text(
        "---\ntags: [project, ai]\n---\n# Atlas\n## Decision\n"
        "Use SQLite for the offline prototype.\n",
        encoding="utf-8",
    )
    (tmp_path / "Meetings" / "Review.md").write_text(
        "# Review\nThe team confirmed the offline database choice. "
        "See [[Projects/Atlas#Decision|Atlas decision]].\n",
        encoding="utf-8",
    )
    (tmp_path / "Chinese.md").write_text(
        "# 审核系统\n## 结论\n人工复核是高风险内容的最终闸门。 #审核\n",
        encoding="utf-8",
    )
    (tmp_path / ".obsidian" / "private.md").write_text("# Ignore", encoding="utf-8")
    return VaultIndex(tmp_path)


def test_search_phrase_and_filter(vault: VaultIndex) -> None:
    result = vault.search("offline prototype", prefix="Projects", tag="project")
    assert result["total"] == 1
    assert result["items"][0]["path"] == "Projects/Atlas.md"


def test_chinese_bigram_search(vault: VaultIndex) -> None:
    result = vault.search("高风险内容如何把关")
    assert result["items"][0]["path"] == "Chinese.md"
    assert "最终闸门" in result["items"][0]["excerpt"]


def test_read_heading_and_truncation(vault: VaultIndex) -> None:
    result = vault.read_note("Projects/Atlas", heading="Decision", max_chars=500)
    assert result["path"] == "Projects/Atlas.md"
    assert "Use SQLite" in result["content"]
    assert result["truncated"] is False


def test_backlinks_resolve_path_anchor_and_alias(vault: VaultIndex) -> None:
    result = vault.backlinks("Projects/Atlas.md")
    assert result["total"] == 1
    assert result["items"][0]["path"] == "Meetings/Review.md"


def test_pagination(vault: VaultIndex) -> None:
    first = vault.list_notes(limit=2)
    assert first["count"] == 2
    assert first["has_more"] is True
    second = vault.list_notes(limit=2, offset=first["next_offset"])
    assert second["count"] == 1


def test_hidden_config_is_excluded(vault: VaultIndex) -> None:
    paths = {item["path"] for item in vault.list_notes(limit=100)["items"]}
    assert ".obsidian/private.md" not in paths


def test_path_traversal_is_rejected(vault: VaultIndex) -> None:
    with pytest.raises(ValueError, match="escapes"):
        vault.read_note("../outside.md")


def test_missing_heading_has_actionable_error(vault: VaultIndex) -> None:
    with pytest.raises(ValueError, match="Available headings"):
        vault.read_note("Projects/Atlas.md", heading="Nope")
