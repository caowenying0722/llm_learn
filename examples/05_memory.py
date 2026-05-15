import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from src.agent import Agent
from src.llm import OpenAILLM
from src.memory import Memory
from src.tools import default_tools


memory_path = Path("data/memory.json")
llm = OpenAILLM()
agent = Agent(
    llm=llm,
    tools=default_tools(),
    memory=Memory(memory_path),
    trace_path="data/traces/latest.json",
)

print(agent.run("请记住：我正在学习 LLM Agent。"))
print(f"\nMemory saved to: {memory_path.resolve()}")
