import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from src.llm import OpenAILLM
from src.report import ReportWriter


material = Path("data/notes/agent_intro.md").read_text(encoding="utf-8")
writer = ReportWriter(OpenAILLM())
report = writer.write(
    task="写一份面向初学者的 LLM Agent 入门报告。",
    material=material,
)
report.save("data/reports/agent_intro_report.md")

print(report.markdown)
print("\nReport saved to: data/reports/agent_intro_report.md")
