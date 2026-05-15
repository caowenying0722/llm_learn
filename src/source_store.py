import json
from pathlib import Path

from src.sources import Source


class SourceStore:
    """Persistent source registry for dedupe and reuse across runs."""

    def __init__(self, path: str | Path = "data/source_store.json"):
        self.path = Path(path)
        self.sources: list[Source] = []
        if self.path.exists():
            raw = json.loads(self.path.read_text(encoding="utf-8"))
            self.sources = [Source.from_dict(item) for item in raw]

    def add(self, source: Source) -> Source:
        existing = self.find_duplicate(source)
        if existing:
            return existing
        source.id = str(len(self.sources) + 1)
        self.sources.append(source)
        self.save()
        return source

    def add_many(self, sources: list[Source]) -> list[Source]:
        return [self.add(source) for source in sources]

    def find_duplicate(self, source: Source) -> Source | None:
        for existing in self.sources:
            if source.url and existing.url == source.url:
                return existing
            if not source.url and existing.locator == source.locator and existing.title == source.title:
                return existing
        return None

    def find_by_url(self, url: str) -> Source | None:
        for source in self.sources:
            if source.url == url:
                return source
        return None

    def find_by_query(self, query: str) -> list[Source]:
        query_lower = query.lower()
        return [
            source
            for source in self.sources
            if query_lower in source.title.lower() or query_lower in source.snippet.lower()
        ]

    def save(self) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.path.write_text(
            json.dumps([source.to_dict() for source in self.sources], ensure_ascii=False, indent=2),
            encoding="utf-8",
        )
