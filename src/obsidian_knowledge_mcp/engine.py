"""Deterministic, dependency-light search and graph utilities for Markdown vaults."""

from __future__ import annotations

import re
from collections.abc import Iterable
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Literal

CHARACTER_LIMIT = 25_000
DEFAULT_EXCLUDED_DIRS = {".git", ".obsidian", ".trash", "node_modules", "attachments"}
STOP_CHARS = set(
    "的了吗呢啊吧怎么什么要一下在是有和与或及对为这那之其个只按从到把被比于用将已都等很更最"
)
WIKILINK_PATTERN = re.compile(r"!?(?:\[\[)([^\]|#]+)(?:#[^\]|]+)?(?:\|[^\]]+)?\]\]")
HEADING_PATTERN = re.compile(r"^(#{1,6})\s+(.+?)\s*$", re.MULTILINE)


@dataclass(frozen=True)
class Note:
    path: str
    title: str
    content: str
    tags: tuple[str, ...]
    modified_at: str


@dataclass(frozen=True)
class Chunk:
    path: str
    title: str
    heading: str
    text: str
    tags: tuple[str, ...]


class VaultIndex:
    """Read-only index over one Obsidian vault directory."""

    def __init__(self, root: str | Path, excluded_dirs: Iterable[str] | None = None) -> None:
        self.root = Path(root).expanduser().resolve()
        if not self.root.is_dir():
            raise ValueError(
                f"Obsidian vault not found: {self.root}. "
                "Set OBSIDIAN_VAULT_PATH to an existing directory."
            )
        self.excluded_dirs = set(excluded_dirs or DEFAULT_EXCLUDED_DIRS)

    def _note_paths(self) -> list[Path]:
        paths: list[Path] = []
        for path in self.root.rglob("*.md"):
            relative = path.relative_to(self.root)
            if any(part.startswith(".") or part in self.excluded_dirs for part in relative.parts):
                continue
            if path.is_file():
                paths.append(path)
        return sorted(paths, key=lambda item: item.relative_to(self.root).as_posix().casefold())

    def _safe_path(self, relative_path: str) -> Path:
        if not relative_path.strip():
            raise ValueError(
                "relative_path cannot be empty. Use obsidian_list_notes to discover paths."
            )
        candidate = (self.root / relative_path).resolve()
        try:
            candidate.relative_to(self.root)
        except ValueError as exc:
            raise ValueError(
                "Path escapes the configured vault; only vault-relative paths are allowed."
            ) from exc
        if candidate.suffix.lower() != ".md":
            candidate = candidate.with_suffix(".md")
        if not candidate.is_file():
            raise ValueError(
                f"Note not found: {relative_path}. "
                "Use obsidian_list_notes or obsidian_search_notes first."
            )
        return candidate

    def _read_note(self, path: Path) -> Note:
        content = path.read_text(encoding="utf-8", errors="replace")
        relative = path.relative_to(self.root).as_posix()
        title_match = re.search(r"(?m)^#\s+(.+?)\s*$", content)
        title = title_match.group(1).strip() if title_match else path.stem
        tags = tuple(sorted(_extract_tags(content)))
        modified_at = path.stat().st_mtime_ns
        return Note(relative, title, content, tags, str(modified_at))

    def notes(self) -> list[Note]:
        return [self._read_note(path) for path in self._note_paths()]

    def list_notes(
        self,
        prefix: str = "",
        tag: str | None = None,
        limit: int = 20,
        offset: int = 0,
    ) -> dict[str, Any]:
        normalized_prefix = prefix.strip().strip("/").casefold()
        normalized_tag = tag.strip().lstrip("#").casefold() if tag else None
        matches = [
            note
            for note in self.notes()
            if (not normalized_prefix or note.path.casefold().startswith(normalized_prefix))
            and (not normalized_tag or normalized_tag in {item.casefold() for item in note.tags})
        ]
        page = matches[offset : offset + limit]
        return _page(
            total=len(matches),
            offset=offset,
            limit=limit,
            items=[
                {
                    "path": note.path,
                    "title": note.title,
                    "tags": list(note.tags),
                }
                for note in page
            ],
        )

    def read_note(
        self, relative_path: str, heading: str | None = None, max_chars: int = 12_000
    ) -> dict[str, Any]:
        note = self._read_note(self._safe_path(relative_path))
        content = note.content
        selected_heading = heading.strip() if heading else None
        if selected_heading:
            content = _section(content, selected_heading)
        truncated = len(content) > max_chars
        return {
            "path": note.path,
            "title": note.title,
            "heading": selected_heading,
            "tags": list(note.tags),
            "content": content[:max_chars],
            "truncated": truncated,
            "truncation_message": (
                f"Content exceeded {max_chars} characters. "
                "Request a specific heading or raise max_chars."
                if truncated
                else None
            ),
        }

    def search(
        self,
        query: str,
        prefix: str = "",
        tag: str | None = None,
        limit: int = 8,
        offset: int = 0,
    ) -> dict[str, Any]:
        query = query.strip()
        if not query:
            raise ValueError(
                "query cannot be empty. Provide a phrase, topic, or paraphrased question."
            )
        normalized_prefix = prefix.strip().strip("/").casefold()
        normalized_tag = tag.strip().lstrip("#").casefold() if tag else None
        tokens = _tokens(query)
        scored: list[tuple[float, Chunk]] = []
        for note in self.notes():
            if normalized_prefix and not note.path.casefold().startswith(normalized_prefix):
                continue
            if normalized_tag and normalized_tag not in {item.casefold() for item in note.tags}:
                continue
            for chunk in _chunks(note):
                score = _score(query, tokens, chunk)
                if score > 0:
                    scored.append((score, chunk))
        scored.sort(
            key=lambda pair: (-pair[0], pair[1].path.casefold(), pair[1].heading.casefold())
        )
        page = scored[offset : offset + limit]
        items = [
            {
                "path": chunk.path,
                "title": chunk.title,
                "heading": chunk.heading,
                "excerpt": _excerpt(chunk.text, query, tokens),
                "tags": list(chunk.tags),
                "score": round(score, 2),
            }
            for score, chunk in page
        ]
        return _page(total=len(scored), offset=offset, limit=limit, items=items) | {
            "query": query,
            "tokens": tokens[:12],
        }

    def backlinks(self, relative_path: str, limit: int = 20, offset: int = 0) -> dict[str, Any]:
        target = self._read_note(self._safe_path(relative_path))
        target_without_suffix = target.path[:-3]
        target_stem = Path(target.path).stem.casefold()
        matches: list[dict[str, Any]] = []
        for note in self.notes():
            if note.path == target.path:
                continue
            links = [value.strip() for value in WIKILINK_PATTERN.findall(note.content)]
            for link in links:
                normalized = link.removesuffix(".md").strip("/")
                if (
                    normalized.casefold() in {target_without_suffix.casefold(), target_stem}
                    or Path(normalized).name.casefold() == target_stem
                ):
                    matches.append({"path": note.path, "title": note.title, "link": link})
                    break
        page = matches[offset : offset + limit]
        return _page(total=len(matches), offset=offset, limit=limit, items=page) | {
            "target_path": target.path,
        }

    def stats(self) -> dict[str, Any]:
        notes = self.notes()
        links = sum(len(WIKILINK_PATTERN.findall(note.content)) for note in notes)
        tags: dict[str, int] = {}
        for note in notes:
            for tag in note.tags:
                tags[tag] = tags.get(tag, 0) + 1
        return {
            "vault_name": self.root.name,
            "note_count": len(notes),
            "wikilink_count": links,
            "tag_count": len(tags),
            "top_tags": [
                {"tag": name, "count": count}
                for name, count in sorted(tags.items(), key=lambda item: (-item[1], item[0]))[:10]
            ],
        }


def _extract_tags(content: str) -> set[str]:
    tags = {match.group(1) for match in re.finditer(r"(?<!\w)#([\w\-/\u4e00-\u9fff]+)", content)}
    frontmatter = re.match(r"^---\s*\n(.*?)\n---\s*\n", content, re.DOTALL)
    if frontmatter:
        tags_line = re.search(r"(?m)^tags:\s*(.+)$", frontmatter.group(1))
        if tags_line:
            raw = tags_line.group(1).strip().strip("[]")
            tags.update(item.strip().strip("'\"") for item in raw.split(",") if item.strip())
    return {tag for tag in tags if tag}


def _chunks(note: Note) -> list[Chunk]:
    matches = list(HEADING_PATTERN.finditer(note.content))
    if not matches:
        return [Chunk(note.path, note.title, "Overview", note.content[:4_000], note.tags)]
    chunks: list[Chunk] = []
    preamble = note.content[: matches[0].start()].strip()
    if preamble:
        chunks.append(Chunk(note.path, note.title, "Front matter", preamble[:4_000], note.tags))
    for index, match in enumerate(matches):
        end = matches[index + 1].start() if index + 1 < len(matches) else len(note.content)
        heading = match.group(2).strip()
        text = note.content[match.end() : end].strip()
        chunks.append(Chunk(note.path, note.title, heading, text[:4_000], note.tags))
    return chunks


def _tokens(query: str) -> list[str]:
    tokens = [
        value for value in re.findall(r"[a-z0-9][a-z0-9_-]+", query.casefold()) if len(value) >= 2
    ]
    han = re.sub(r"[^\u4e00-\u9fff]", "", query)
    cleaned = "".join(char for char in han if char not in STOP_CHARS)
    if len(cleaned) >= 2:
        tokens.append(cleaned)
        tokens.extend(cleaned[index : index + 2] for index in range(len(cleaned) - 1))
    return list(dict.fromkeys(tokens))[:24]


def _score(query: str, tokens: list[str], chunk: Chunk) -> float:
    title = chunk.title.casefold()
    heading = chunk.heading.casefold()
    body = chunk.text.casefold()
    phrase = query.casefold()
    score = 0.0
    if phrase in title:
        score += 12
    if phrase in heading:
        score += 8
    if phrase in body:
        score += 5
    for index, token in enumerate(tokens):
        weight = 2.0 if index == 0 else 0.7
        if token in title:
            score += 3.0 * weight
        if token in heading:
            score += 2.0 * weight
        occurrences = min(body.count(token), 3)
        score += occurrences * weight
    return score


def _excerpt(text: str, query: str, tokens: list[str], max_chars: int = 700) -> str:
    haystack = text.casefold()
    candidates = [query.casefold(), *tokens]
    positions = [haystack.find(item) for item in candidates if item and haystack.find(item) >= 0]
    start = max(0, (min(positions) if positions else 0) - 140)
    excerpt = re.sub(r"\s+", " ", text[start : start + max_chars]).strip()
    return ("…" if start else "") + excerpt + ("…" if start + max_chars < len(text) else "")


def _section(content: str, requested_heading: str) -> str:
    matches = list(HEADING_PATTERN.finditer(content))
    normalized = requested_heading.casefold()
    for index, match in enumerate(matches):
        if match.group(2).strip().casefold() != normalized:
            continue
        level = len(match.group(1))
        end = len(content)
        for later in matches[index + 1 :]:
            if len(later.group(1)) <= level:
                end = later.start()
                break
        return content[match.start() : end].strip()
    available = [match.group(2).strip() for match in matches[:20]]
    raise ValueError(
        f"Heading not found: {requested_heading}. "
        f"Available headings: {', '.join(available) or 'none'}."
    )


def _page(total: int, offset: int, limit: int, items: list[dict[str, Any]]) -> dict[str, Any]:
    next_offset = offset + len(items)
    has_more = next_offset < total
    return {
        "total": total,
        "count": len(items),
        "offset": offset,
        "limit": limit,
        "has_more": has_more,
        "next_offset": next_offset if has_more else None,
        "items": items,
    }


def format_response(
    data: dict[str, Any], response_format: Literal["json", "markdown"]
) -> str | dict[str, Any]:
    """Return structured JSON or a compact Markdown rendering."""
    if response_format == "json":
        return data
    lines: list[str] = []
    if "query" in data:
        lines.extend([f"## Search: {data['query']}", ""])
    if "target_path" in data:
        lines.extend([f"## Backlinks to `{data['target_path']}`", ""])
    if "items" in data:
        lines.append(
            f"Showing {data['count']} of {data['total']} results"
            + (f"; continue with `offset={data['next_offset']}`." if data.get("has_more") else ".")
        )
        lines.append("")
        for item in data["items"]:
            title = item.get("title") or item.get("path")
            heading = f" → {item['heading']}" if item.get("heading") else ""
            lines.append(f"- **{title}** (`{item.get('path', '')}`){heading}")
            if item.get("excerpt"):
                lines.append(f"  {item['excerpt']}")
    else:
        for key, value in data.items():
            lines.append(f"- **{key}**: {value}")
    result = "\n".join(lines)
    if len(result) <= CHARACTER_LIMIT:
        return result
    return result[:CHARACTER_LIMIT] + "\n\n_Response truncated. Add filters or use pagination._"
