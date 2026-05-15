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
    use_web_search=True,
    max_sources=4,
    min_evidence_sources=3,
    require_web_source=True,
    min_plan_score=8,
    min_rubric_score=8,
    max_revision_rounds=1,
)

pipeline = MiniResearchPipeline(
    llm=OpenAILLM(),
    notes_dir="data/notes",
    memory=Memory("data/memory.json"),
    config=config,
)

result = pipeline.run(
    task="写一份说明 LLM Agent 关键组件和工作流程的研究报告。",
    query="LLM Agent",
)

print("# Workspace")
print(result.workspace.root)

print("\n# Plan Review")
print(result.workspace.path("plan_review.json").read_text(encoding="utf-8"))

print("\n# Evidence Gate")
print(result.workspace.path("evidence_gate.json").read_text(encoding="utf-8"))

print("\n# Recovery Policy")
print(result.workspace.path("recovery_policy.json").read_text(encoding="utf-8"))
