from src.source_store import SourceStore
from src.sources import Source


def test_source_store_dedupes_by_url_and_locator(tmp_path):
    store = SourceStore(tmp_path / "sources.json")
    web = Source(id="tmp", title="A", locator="https://example.com/a", snippet="one", source_type="web", url="https://example.com/a")
    same_web = Source(id="tmp2", title="A2", locator="https://example.com/a", snippet="two", source_type="web", url="https://example.com/a")
    local = Source(id="tmp3", title="note.md", locator="note.md:1", snippet="Agent")

    first = store.add(web)
    second = store.add(same_web)
    third = store.add(local)

    assert first.id == second.id
    assert third.id == "2"
    assert store.find_by_url("https://example.com/a") is not None
    assert store.find_by_query("Agent")[0].locator == "note.md:1"
