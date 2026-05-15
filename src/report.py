from dataclasses import dataclass
from pathlib import Path

from src.llm import LLMClient
from src.messages import system, user


@dataclass
class Report:
    title: str
    markdown: str

    def save(self, path: str | Path) -> None:
        target = Path(path)
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(self.markdown, encoding="utf-8")


class ReportWriter:
    """Turn research notes or an answer into a structured Markdown report."""

    def __init__(self, llm: LLMClient):
        self.llm = llm

    def write(self, task: str, material: str) -> Report:
        prompt = f"""请基于材料写一份结构化 Markdown 报告。

任务：
{task}

材料：
{material}

报告必须包含这些小节：
# 标题
## 摘要
## 关键发现
## 证据
## 局限性
## 下一步
"""
        markdown = self.llm.complete(
            [
                system("你是严谨的研究报告写作者，只输出 Markdown。"),
                user(prompt),
            ]
        ).strip()
        title = self._extract_title(markdown)
        return Report(title=title, markdown=markdown)

    @staticmethod
    def _extract_title(markdown: str) -> str:
        for line in markdown.splitlines():
            if line.startswith("# "):
                return line[2:].strip()
        return "Untitled Report"
