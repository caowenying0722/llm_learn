from dataclasses import asdict, dataclass
from datetime import datetime
from pathlib import Path

from src.tools import SearchNotesTool, WebSearchTool


@dataclass
class Source:
    id: str
    title: str
    locator: str
    snippet: str
    source_type: str = "local"
    credibility: str = "high"
    date_accessed: str = ""
    url: str = ""

    def citation(self) -> str:
        accessed = f", accessed {self.date_accessed}" if self.date_accessed else ""
        url = f", {self.url}" if self.url else ""
        return (
            f"[{self.id}] {self.title} - {self.locator} "
            f"({self.source_type}, credibility: {self.credibility}{url}{accessed})"
        )

    def to_dict(self) -> dict[str, str]:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: dict[str, str]) -> "Source":
        return cls(**data)


class SourceTracker:
    """Collect local evidence and render citations for reports."""

    def __init__(self, base_dir: str | Path = "data/notes"):
        self.base_dir = Path(base_dir)
        self.sources: list[Source] = []

    def search_notes(self, query: str, max_results: int = 5) -> list[Source]:
        raw = SearchNotesTool(self.base_dir).run(query=query, max_results=max_results)
        if raw.startswith("No local notes matched query:"):
            return []

        found: list[Source] = []
        for line in raw.splitlines():
            parsed = self._parse_search_line(line)
            if parsed is None:
                continue
            source = Source(
                id=str(len(self.sources) + len(found) + 1),
                title=parsed["path"],
                locator=f"{parsed['path']}:{parsed['line']}",
                snippet=parsed["snippet"],
                source_type="local",
                credibility="high",
                date_accessed=datetime.now().date().isoformat(),
                url="",
            )
            found.append(source)

        self.sources.extend(found)
        return found

    def web_search(self, query: str, max_results: int = 3) -> list[Source]:
        raw = WebSearchTool().run(query=query, max_results=max_results)
        found: list[Source] = []
        for line in raw.splitlines():
            parsed = self._parse_web_line(line)
            if parsed is None:
                continue
            source = Source(
                id=str(len(self.sources) + len(found) + 1),
                title=parsed["title"],
                locator=parsed["url"],
                snippet=parsed["snippet"],
                source_type="web",
                credibility=self._estimate_web_credibility(parsed["url"]),
                date_accessed=datetime.now().date().isoformat(),
                url=parsed["url"],
            )
            found.append(source)
        self.sources.extend(found)
        return found

    def read_material(self, max_chars_per_source: int = 1200) -> str:
        chunks: list[str] = []
        seen_paths: set[str] = set()
        for source in self.sources:
            path_text = source.title
            if path_text in seen_paths:
                continue
            seen_paths.add(path_text)
            target = (self.base_dir / path_text).resolve()
            base = self.base_dir.resolve()
            if base not in target.parents and target != base:
                continue
            if target.exists() and target.is_file():
                content = target.read_text(encoding="utf-8")[:max_chars_per_source]
                chunks.append(f"Source [{source.id}] {path_text}\n{content}")
            elif source.source_type == "web":
                chunks.append(f"Source [{source.id}] {source.title}\n{source.snippet}\nURL: {source.url}")
        return "\n\n".join(chunks)

    def bibliography(self) -> str:
        if not self.sources:
            return "无来源。"
        return "\n".join(f"- {source.citation()}" for source in self.sources)

    @staticmethod
    def _parse_search_line(line: str) -> dict[str, str] | None:
        parts = line.split(":", 2)
        if len(parts) != 3:
            return None
        return {
            "path": parts[0].strip(),
            "line": parts[1].strip(),
            "snippet": parts[2].strip(),
        }

    @staticmethod
    def _parse_web_line(line: str) -> dict[str, str] | None:
        parts = [part.strip() for part in line.split("|", 2)]
        if len(parts) != 3:
            return None
        return {"title": parts[0], "url": parts[1], "snippet": parts[2]}

    @staticmethod
    def _estimate_web_credibility(url: str) -> str:
        trusted_fragments = [".edu", ".gov", "wikipedia.org", "openai.com", "deepseek.com"]
        if any(fragment in url.lower() for fragment in trusted_fragments):
            return "high"
        if "example.com" in url.lower():
            return "low"
        return "medium"
