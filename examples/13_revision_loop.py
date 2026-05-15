import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from src.llm import OpenAILLM
from src.reviser import Reviser


task = "解释 LLM Agent 的核心组成，并说明每个组成的作用。"
draft = "LLM Agent 包含模型、提示词、工具、记忆和循环控制。"

result = Reviser(OpenAILLM()).improve(task=task, draft=draft, max_rounds=2)

print("# Revised Answer")
print(result.answer)
print("\n# Reviews")
for index, review in enumerate(result.reviews, start=1):
    print(f"\n## Round {index}")
    print(review.to_markdown())
