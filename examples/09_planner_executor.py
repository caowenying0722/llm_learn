import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from src.llm import OpenAILLM
from src.memory import Memory
from src.planner import PlannerExecutor
from src.tools import default_tools


llm = OpenAILLM()
agent = PlannerExecutor(
    llm=llm,
    tools=default_tools(base_dir=Path("data/notes")),
    memory=Memory("data/memory.json"),
    trace_path="data/traces/planner_latest.json",
)

print(agent.run("研究 LLM Agent 的工作流程，并输出一段适合初学者的解释。"))
print("\nTrace saved to: data/traces/planner_latest.json")
