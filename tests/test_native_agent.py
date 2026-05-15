from src.llm import MockNativeLLM, NativeLLMResponse, NativeToolCall
from src.native_agent import NativeToolCallingAgent
from src.tools import default_tools


def test_native_agent_runs_tool_calls_and_returns_final_answer(tmp_path):
    llm = MockNativeLLM(
        [
            NativeLLMResponse(
                content="",
                tool_calls=[
                    NativeToolCall(
                        id="call_1",
                        name="calculator",
                        args={"expression": "4 * 5"},
                    )
                ],
            ),
            NativeLLMResponse(content="结果是 20。", tool_calls=[]),
        ]
    )
    agent = NativeToolCallingAgent(
        llm=llm,
        tools=default_tools(),
        trace_path=tmp_path / "native_trace.json",
    )

    assert agent.run("计算 4 * 5") == "结果是 20。"
    trace = (tmp_path / "native_trace.json").read_text(encoding="utf-8")
    assert '"action_name": "calculator"' in trace
    assert '"observation": "20"' in trace
