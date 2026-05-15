from pathlib import Path
from typing import Any

from src.llm import NativeLLMClient
from src.memory import Memory
from src.tools import Tool, tool_to_openai_schema
from src.tracer import TraceRecorder


class NativeToolCallingAgent:
    """Agent that uses OpenAI-compatible native tool calling.

    This is closer to production APIs than the teaching Agent in agent.py:
    the model returns structured tool_calls, and tool results are sent back
    with tool_call_id.
    """

    def __init__(
        self,
        llm: NativeLLMClient,
        tools: dict[str, Tool],
        memory: Memory | None = None,
        max_steps: int = 6,
        trace_path: str | Path | None = "data/traces/native_latest.json",
    ):
        self.llm = llm
        self.tools = tools
        self.memory = memory or Memory()
        self.max_steps = max_steps
        self.tracer = TraceRecorder(trace_path) if trace_path else None

    def run(self, task: str) -> str:
        self.memory.add("user", task)
        if self.tracer:
            self.tracer.start(task)

        messages: list[dict[str, Any]] = [
            {
                "role": "system",
                "content": (
                    "你是一个会使用工具的研究助手。需要资料时先调用 search_notes，"
                    "需要全文时再调用 file_read。信息足够后直接给出最终答案。"
                ),
            }
        ]
        memory_context = self.memory.context_text(recent_n=6)
        if memory_context:
            messages.append({"role": "user", "content": f"Memory context:\n{memory_context}"})
        messages.append({"role": "user", "content": task})

        tool_schemas = [tool_to_openai_schema(tool) for tool in self.tools.values()]

        for step in range(1, self.max_steps + 1):
            response = self.llm.complete_with_tools(messages, tool_schemas)

            if not response.tool_calls:
                final = response.content.strip()
                self.memory.add("assistant", final)
                if self.tracer:
                    self.tracer.add_step(step=step, llm_output=final, final_answer=final)
                    self.tracer.finish(final)
                return final

            assistant_message = response.raw_message or {
                "role": "assistant",
                "content": response.content or None,
                "tool_calls": [
                    {
                        "id": call.id,
                        "type": "function",
                        "function": {
                            "name": call.name,
                            "arguments": json_dumps(call.args),
                        },
                    }
                    for call in response.tool_calls
                ],
            }
            messages.append(assistant_message)

            for call in response.tool_calls:
                observation = self._run_tool(call.name, call.args)
                messages.append(
                    {
                        "role": "tool",
                        "tool_call_id": call.id,
                        "content": observation,
                    }
                )
                if self.tracer:
                    self.tracer.add_step(
                        step=step,
                        llm_output=response.content,
                        action_name=call.name,
                        action_args=call.args,
                        observation=observation,
                    )

        fallback = "我已经达到最大步骤数，还没有得到最终答案。"
        self.memory.add("assistant", fallback)
        if self.tracer:
            self.tracer.finish(fallback)
        return fallback

    def _run_tool(self, name: str, args: dict[str, Any]) -> str:
        selected_tool = self.tools.get(name)
        if selected_tool is None:
            return f"Unknown tool: {name}. Available tools: {', '.join(self.tools)}"
        try:
            return selected_tool.run(**args)
        except Exception as exc:
            return f"Tool error: {exc}"


def json_dumps(data: dict[str, Any]) -> str:
    import json

    return json.dumps(data, ensure_ascii=False)
