import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from src.llm import OpenAILLM
from src.memory import Memory
from src.pipeline_config import PipelineConfig
from src.research_pipeline import MiniResearchPipeline


config = PipelineConfig(
    max_revision_rounds=1,
    min_review_score=8,
    max_sources=3,
    max_chars_per_source=800,
    search_local_first=True,
)

pipeline = MiniResearchPipeline(
    llm=OpenAILLM(),
    notes_dir="data/notes",
    memory=Memory("data/memory.json"),
    config=config,
)

result = pipeline.run(
    task="写一份带来源质量说明的 LLM Agent 入门研究报告。",
    query="Agent",
)

print("# First Run Workspace")
print(result.workspace.root)

print("\n# Source Quality")
for source in result.sources:
    print(source.citation())

print("\n# Resume")
resumed = pipeline.resume(result.workspace.root)
print("Resumed final state:", resumed.workspace.read_json("state.json")["state"])
print("Resumed final report chars:", len(resumed.report.markdown))
