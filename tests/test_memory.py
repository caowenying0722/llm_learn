from pathlib import Path

from src.memory import Memory
from src.llm import MockLLM


def test_memory_writes_reads_and_limits_recent(tmp_path: Path):
    path = tmp_path / "memory.json"
    memory = Memory(path)
    memory.add("user", "one")
    memory.add("assistant", "two")
    memory.add("user", "three")

    loaded = Memory(path)
    assert [message.content for message in loaded.recent(2)] == ["two", "three"]
    assert loaded.recent(0) == []


def test_memory_keeps_facts_summary_and_context(tmp_path: Path):
    path = tmp_path / "memory.json"
    memory = Memory(path)
    memory.add("user", "我在学习 Agent")
    memory.add_fact("用户已经学会最小 Agent。")
    memory.set_summary("这是一段学习会话。")

    loaded = Memory(path)
    context = loaded.context_text(recent_n=1)
    assert "这是一段学习会话。" in context
    assert "用户已经学会最小 Agent。" in context
    assert "我在学习 Agent" in context


def test_memory_summarize_keeps_recent_messages(tmp_path: Path):
    path = tmp_path / "memory.json"
    memory = Memory(path)
    memory.add("user", "old one")
    memory.add("assistant", "old two")
    memory.add("user", "new one")
    memory.add("assistant", "new two")

    summary = memory.summarize(MockLLM(["旧对话摘要"]), keep_recent=2)

    assert summary == "旧对话摘要"
    assert [message.content for message in memory.messages] == ["new one", "new two"]
    assert "旧对话摘要" in Memory(path).context_text(recent_n=2)
