from src.llm import MockLLM
from src.memory import Memory
from src.planner import PlannerExecutor
from src.tools import default_tools


def test_planner_executor_makes_plan_then_executes(tmp_path):
    llm = MockLLM(
        [
            '{"steps": ["搜索资料", "读取资料", "输出解释"]}',
            '{"type": "action", "name": "search_notes", "args": {"query": "Agent"}}',
            '{"type": "final", "answer": "计划执行完成。"}',
        ]
    )
    agent = PlannerExecutor(
        llm=llm,
        tools=default_tools(),
        memory=Memory(tmp_path / "memory.json"),
        trace_path=tmp_path / "planner_trace.json",
    )

    assert agent.run("解释 LLM Agent") == "计划执行完成。"
    assert "最近一次计划" in (tmp_path / "memory.json").read_text(encoding="utf-8")
