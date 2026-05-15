from pathlib import Path

from src.sources import SourceTracker


def test_source_tracker_collects_citations(tmp_path: Path):
    notes = tmp_path / "notes"
    notes.mkdir()
    (notes / "agent.md").write_text("LLM Agent 会调用工具。", encoding="utf-8")

    tracker = SourceTracker(notes)
    sources = tracker.search_notes("Agent")

    assert len(sources) == 1
    assert sources[0].locator == "agent.md:1"
    assert sources[0].source_type == "local"
    assert sources[0].credibility == "high"
    assert sources[0].date_accessed
    assert "[1] agent.md - agent.md:1 (local, credibility: high" in tracker.bibliography()
    assert "LLM Agent 会调用工具" in tracker.read_material()


def test_source_tracker_web_search_mock(monkeypatch):
    monkeypatch.delenv("SEARCH_API_KEY", raising=False)
    monkeypatch.setenv("SEARCH_PROVIDER", "mock")
    tracker = SourceTracker("data/notes")

    sources = tracker.web_search("LLM Agent", max_results=1)

    assert len(sources) == 1
    assert sources[0].source_type == "web"
    assert sources[0].credibility == "low"
    assert sources[0].url.startswith("https://example.com")
