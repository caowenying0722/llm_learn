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
    task="写一份面向初学者的 LLM Agent 入门研究报告。",
    query="Agent",
    report_path="data/reports/final_research_report.md",
)

print(result.report.markdown)
print("\n# Initial Review")
print(result.review.to_markdown())
print("\nWorkspace:", result.workspace.root)
print("\nReport saved to: data/reports/final_research_report.md")
