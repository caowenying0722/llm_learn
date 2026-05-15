import json
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from src.llm import LLMClient
from src.memory import Memory
from src.messages import Message, assistant, system, tool, user
from src.prompts import tool_prompt
from src.tools import Tool
from src.tracer import TraceRecorder


@dataclass
class ActionCall:
    name: str
    args: dict[str, Any]


class Agent:
    """A minimal ReAct-style agent.

    The loop is: send task and context to the LLM, parse either an Action or a
    Final Answer, run tools when requested, feed observations back, then repeat.
    """

    def __init__(
        self,
        llm: LLMClient,
        tools: dict[str, Tool],
        memory: Memory | None = None,
        max_steps: int = 6,
        memory_window: int = 8,
        tracer: TraceRecorder | None = None,
        trace_path: str | Path | None = None,
    ):
        self.llm = llm
        self.tools = tools
        self.memory = memory or Memory()
        self.max_steps = max_steps
        self.memory_window = memory_window
        self.tracer = tracer or (TraceRecorder(trace_path) if trace_path else None)

    def run(self, task: str) -> str:
        self.memory.add("user", task)
        if self.tracer:
            self.tracer.start(task)
        messages = self._build_messages(task)

        for step in range(1, self.max_steps + 1):
            output = self.llm.complete(messages).strip()
            messages.append(assistant(output))

            final = self._parse_final(output)
            if final is not None:
                self.memory.add("assistant", final)
                if self.tracer:
                    self.tracer.add_step(step=step, llm_output=output, final_answer=final)
                    self.tracer.finish(final)
                return final

            action = self._parse_action(output)
            if action is None:
                observation = (
                    "格式错误。请输出 JSON action/final，或旧格式 Action/Final Answer。"
                )
                messages.append(tool(f"Observation: {observation}"))
                if self.tracer:
                    self.tracer.add_step(
                        step=step,
                        llm_output=output,
                        observation=observation,
                        error="parse_error",
                    )
                continue

            observation = self._run_action(action)
            messages.append(tool(f"Observation: {observation}"))
            if self.tracer:
                self.tracer.add_step(
                    step=step,
                    llm_output=output,
                    action_name=action.name,
                    action_args=action.args,
                    observation=observation,
                )

        fallback = "我已经达到最大步骤数，还没有得到最终答案。"
        self.memory.add("assistant", fallback)
        if self.tracer:
            self.tracer.finish(fallback)
        return fallback

    def _build_messages(self, task: str) -> list[Message]:
        tool_list = list(self.tools.values())
        messages = [system(tool_prompt(tool_list))]
        messages.extend(self.memory.recent(self.memory_window))
        if not messages or messages[-1].content != task:
            messages.append(user(task))
        return messages

    def _run_action(self, action: ActionCall) -> str:
        selected_tool = self.tools.get(action.name)
        if selected_tool is None:
            return f"Unknown tool: {action.name}. Available tools: {', '.join(self.tools)}"
        try:
            return selected_tool.run(**action.args)
        except Exception as exc:
            return f"Tool error: {exc}"

    @staticmethod
    def _parse_final(text: str) -> str | None:
        structured = Agent._parse_json_output(text)
        if structured and structured.get("type") == "final":
            answer = structured.get("answer")
            return str(answer).strip() if answer is not None else ""

        match = re.search(r"Final Answer:\s*(.*)", text, flags=re.DOTALL)
        if not match:
            return None
        return match.group(1).strip()

    @staticmethod
    def _parse_action(text: str) -> ActionCall | None:
        structured = Agent._parse_json_output(text)
        if structured and structured.get("type") == "action":
            name = structured.get("name")
            args = structured.get("args", {})
            if isinstance(name, str) and isinstance(args, dict):
                return ActionCall(name=name, args=args)

        action_match = re.search(r"Action:\s*([A-Za-z_][\w-]*)", text)
        input_match = re.search(r"Action Input:\s*(\{.*\})", text, flags=re.DOTALL)
        if not action_match or not input_match:
            return None

        try:
            args = json.loads(input_match.group(1))
        except json.JSONDecodeError:
            return None
        return ActionCall(name=action_match.group(1), args=args)

    @staticmethod
    def _parse_json_output(text: str) -> dict[str, Any] | None:
        cleaned = text.strip()
        if cleaned.startswith("```"):
            cleaned = re.sub(r"^```(?:json)?\s*", "", cleaned)
            cleaned = re.sub(r"\s*```$", "", cleaned)
        try:
            parsed = json.loads(cleaned)
        except json.JSONDecodeError:
            return None
        return parsed if isinstance(parsed, dict) else None
