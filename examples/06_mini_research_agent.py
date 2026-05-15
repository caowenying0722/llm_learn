import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from src.agent import Agent
from src.llm import OpenAILLM
from src.memory import Memory
from src.tools import default_tools


llm = OpenAILLM()
agent = Agent(
    llm=llm,
    tools=default_tools(base_dir=Path("data/notes")),
    memory=Memory("data/memory.json"),
    trace_path="data/traces/latest.json",
)

print(agent.run("帮我研究一下什么是 LLM Agent，并输出 Markdown 报告。"))
print("\nTrace saved to: data/traces/latest.json")
