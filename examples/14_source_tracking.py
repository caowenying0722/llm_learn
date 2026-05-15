import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from src.sources import SourceTracker


tracker = SourceTracker("data/notes")
sources = tracker.search_notes(query="Agent", max_results=3)

print("# Sources")
for source in sources:
    print(source.citation())
    print("Snippet:", source.snippet)

print("\n# Material")
print(tracker.read_material())

print("\n# Bibliography")
print(tracker.bibliography())
