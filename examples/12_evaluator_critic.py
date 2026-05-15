import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from src.critic import Critic
from src.llm import OpenAILLM


task = "解释 LLM Agent 的核心组成，并说明它和普通聊天机器人的区别。"
answer = """LLM Agent 是会使用工具的智能体。它包含模型、提示词、工具、记忆和循环控制。
普通聊天机器人通常是一问一答，而 Agent 会多步执行任务。"""

critic = Critic(OpenAILLM())
review = critic.review(task=task, answer=answer)

print(review.to_markdown())
