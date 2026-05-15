from src.agent import Agent
from src.llm import MockLLM
from src.tools import default_tools


def test_agent_calls_tool_and_returns_final_answer():
    llm = MockLLM(
        [
            'Action: calculator\nAction Input: {"expression": "1 + 2"}',
            "Final Answer: 结果是 3。",
        ]
    )
    agent = Agent(llm=llm, tools=default_tools(), max_steps=3)

    assert agent.run("计算 1 + 2") == "结果是 3。"


def test_agent_supports_structured_json_tool_protocol():
    llm = MockLLM(
        [
            '{"type": "action", "name": "calculator", "args": {"expression": "2 + 5"}}',
            '{"type": "final", "answer": "结果是 7。"}',
        ]
    )
    agent = Agent(llm=llm, tools=default_tools(), max_steps=3)

    assert agent.run("计算 2 + 5") == "结果是 7。"


def test_agent_writes_trace_file(tmp_path):
    trace_path = tmp_path / "trace.json"
    llm = MockLLM(
        [
            '{"type": "action", "name": "calculator", "args": {"expression": "3 * 3"}}',
            '{"type": "final", "answer": "结果是 9。"}',
        ]
    )
    agent = Agent(
        llm=llm,
        tools=default_tools(),
        max_steps=3,
        trace_path=trace_path,
    )

    assert agent.run("计算 3 * 3") == "结果是 9。"
    trace_text = trace_path.read_text(encoding="utf-8")
    assert '"action_name": "calculator"' in trace_text
    assert '"final_answer": "结果是 9。"' in trace_text


def test_agent_recovers_from_parse_error():
    llm = MockLLM(["I want to use a tool but forgot the format.", "Final Answer: 已纠正。"])
    agent = Agent(llm=llm, tools=default_tools(), max_steps=3)

    assert agent.run("测试格式修复") == "已纠正。"
