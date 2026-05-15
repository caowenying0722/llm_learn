from pathlib import Path

from src.agent import Agent
from src.llm import MockLLM
from src.memory import Memory
from src.tools import default_tools


def test_mock_research_agent_generates_markdown_report(tmp_path: Path):
    notes = tmp_path / "notes"
    notes.mkdir()
    (notes / "agent_intro.md").write_text("LLM Agent 会思考、行动、观察。", encoding="utf-8")

    llm = MockLLM(
        [
            '{"type": "action", "name": "search_notes", "args": {"query": "Agent"}}',
            '{"type": "action", "name": "file_read", "args": {"path": "agent_intro.md"}}',
            '{"type": "final", "answer": "# 迷你研究报告\\n\\n资料摘要：LLM Agent 会思考、行动、观察。\\n\\n最终答案：它是一个多步循环系统。"}',
        ]
    )
    agent = Agent(
        llm=llm,
        tools=default_tools(base_dir=notes),
        memory=Memory(tmp_path / "memory.json"),
        trace_path=tmp_path / "trace.json",
    )

    result = agent.run("研究什么是 LLM Agent")
    assert "# 迷你研究报告" in result
    assert "资料摘要" in result
    assert "最终答案" in result
