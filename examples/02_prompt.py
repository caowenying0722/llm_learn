import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from src.llm import OpenAILLM
from src.messages import system, user
from src.prompts import CHAT_SYSTEM_PROMPT


llm = OpenAILLM()
messages = [
    system(CHAT_SYSTEM_PROMPT),
    user("什么是 prompt？"),
]
print(llm.complete(messages))
