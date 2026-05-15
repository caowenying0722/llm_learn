import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from src.agent import Agent
from src.llm import OpenAILLM
from src.tools import default_tools


llm = OpenAILLM()
agent = Agent(
    llm=llm,
    tools=default_tools(),
    max_steps=4,
    trace_path="data/traces/latest.json",
)
print(agent.run("请计算 21 * 2，并解释你做了什么。"))
print("\nTrace saved to: data/traces/latest.json")
