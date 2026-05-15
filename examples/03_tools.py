import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from src.tools import SafeCalculator, TodoTool


calculator = SafeCalculator()
todo = TodoTool()

print("calculator:", calculator.run(expression="1 + 2 * 3"))
print("todo:")
print(todo.run(items=["理解工具协议", "运行一个工具", "把工具交给 Agent"]))
