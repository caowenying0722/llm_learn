import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from src.llm import OpenAILLM
from src.memory import Memory
from src.research_pipeline import MiniResearchPipeline


pipeline = MiniResearchPipeline(
    llm=OpenAILLM(),
    notes_dir="data/notes",
    memory=Memory("data/memory.json"),
)
result = pipeline.run(
    task="写一份可复现的 LLM Agent 入门研究报告。",
    query="Agent",
)

print("# Workspace")
print(result.workspace.root)

print("\n# State")
print(result.workspace.path("state.json").read_text(encoding="utf-8"))

print("\n# Artifacts")
for artifact in ["plan.json", "sources.json", "draft.md", "review.json", "final.md", "trace.json"]:
    path = result.workspace.path(artifact)
    print(f"- {artifact}: {'exists' if path.exists() else 'missing'}")
