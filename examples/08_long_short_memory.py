import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from src.memory import Memory


memory = Memory("data/memory.json")
memory.add("user", "我正在学习 LLM Agent。")
memory.add("assistant", "很好，我们先掌握工具调用。")
memory.add_fact("用户正在学习 LLM Agent。")
memory.add_fact("用户已经完成最小 Agent、Trace、本地搜索和 JSON 工具调用。")
memory.set_summary("用户正在从教学版 Agent 逐步过渡到真实工程 Agent。")

print(memory.context_text(recent_n=4))
print("\nMemory saved to: data/memory.json")
