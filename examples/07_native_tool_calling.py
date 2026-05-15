import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from src.llm import OpenAILLM
from src.memory import Memory
from src.native_agent import NativeToolCallingAgent
from src.tools import default_tools


llm = OpenAILLM()
agent = NativeToolCallingAgent(
    llm=llm,
    tools=default_tools(base_dir=Path("data/notes")),
    memory=Memory("data/memory.json"),
    trace_path="data/traces/native_latest.json",
)

print(agent.run("请先搜索 Agent 资料，再说明 LLM Agent 的核心组成。"))
print("\nTrace saved to: data/traces/native_latest.json")
