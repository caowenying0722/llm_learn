from pathlib import Path

import pytest

from src.tools import FileReadTool, SafeCalculator, SearchNotesTool, TodoTool, WebSearchTool, tool_to_openai_schema


def test_calculator_handles_basic_arithmetic():
    assert SafeCalculator().run("1 + 2 * 3") == "7"


def test_calculator_rejects_function_calls():
    with pytest.raises(ValueError):
        SafeCalculator().run("__import__('os').system('echo bad')")


def test_file_read_stays_inside_base_dir(tmp_path: Path):
    notes = tmp_path / "notes"
    notes.mkdir()
    (notes / "hello.txt").write_text("hello", encoding="utf-8")
    tool = FileReadTool(base_dir=notes)

    assert tool.run("hello.txt") == "hello"
    with pytest.raises(ValueError):
        tool.run("../secret.txt")


def test_search_notes_returns_matching_snippets(tmp_path: Path):
    notes = tmp_path / "notes"
    notes.mkdir()
    (notes / "agent.md").write_text("LLM Agent 会调用工具。\nMemory 保存上下文。", encoding="utf-8")
    tool = SearchNotesTool(base_dir=notes)

    result = tool.run(query="agent")
    assert "agent.md:1" in result
    assert "LLM Agent" in result


def test_todo_formats_items():
    result = TodoTool().run(["a", "b"])
    assert "- [ ] a" in result
    assert "- [ ] b" in result


def test_tool_to_openai_schema():
    schema = tool_to_openai_schema(SafeCalculator())
    assert schema["type"] == "function"
    assert schema["function"]["name"] == "calculator"
    assert "expression" in schema["function"]["parameters"]["required"]


def test_web_search_uses_mock_fallback(monkeypatch):
    monkeypatch.delenv("SEARCH_API_KEY", raising=False)
    monkeypatch.setenv("SEARCH_PROVIDER", "mock")

    result = WebSearchTool().run("LLM Agent", max_results=1)

    assert "Mock web result" in result
    assert "https://example.com/search" in result
