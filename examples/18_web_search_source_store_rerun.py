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
    max_sources=5,
    use_web_search=True,
    source_store_path="data/source_store.json",
)

pipeline = MiniResearchPipeline(
    llm=OpenAILLM(),
    notes_dir="data/notes",
    memory=Memory("data/memory.json"),
    config=config,
)

result = pipeline.run(
    task="写一份结合本地和网页来源的 LLM Agent 入门说明。",
    query="LLM Agent",
)

print("# Workspace")
print(result.workspace.root)

print("\n# Sources")
for source in result.sources:
    print(source.citation())

print("\n# Force Rerun Review + Revision")
resumed = pipeline.resume(result.workspace.root, force_rerun=["review"])
print("Final state:", resumed.workspace.read_json("state.json")["state"])
print("Final report chars:", len(resumed.report.markdown))
