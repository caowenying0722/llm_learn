import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from src.llm import OpenAILLM
from src.memory import Memory


memory = Memory("data/memory.json")
memory.add("user", "我已经学会最小 Agent。")
memory.add("assistant", "很好，下一步学习工具调用。")
memory.add("user", "我又学会了 trace、本地搜索和原生 tool calling。")
memory.add("assistant", "现在可以学习报告生成和评审。")

llm = OpenAILLM()
summary = memory.summarize(llm=llm, keep_recent=2)

print("# Auto Summary")
print(summary)
print("\n# Current Context")
print(memory.context_text(recent_n=4))
