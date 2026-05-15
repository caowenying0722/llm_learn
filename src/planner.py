import json
import re
from pathlib import Path

from src.agent import Agent
from src.llm import LLMClient
from src.memory import Memory
from src.messages import system, user
from src.tools import Tool


class PlannerExecutor:
    """Two-stage agent: make a plan first, then execute it with tools."""

    def __init__(
        self,
        llm: LLMClient,
        tools: dict[str, Tool],
        memory: Memory | None = None,
        trace_path: str | Path = "data/traces/planner_latest.json",
    ):
        self.llm = llm
        self.tools = tools
        self.memory = memory or Memory()
        self.trace_path = trace_path

    def run(self, task: str, plan: list[str] | None = None) -> str:
        plan = plan or self.make_plan(task)
        self.memory.add_fact("最近一次计划: " + " | ".join(plan))
        executor_task = (
            f"用户任务：{task}\n\n"
            "请按照这个计划执行，必要时调用工具，最后输出完整答案：\n"
            + "\n".join(f"{index + 1}. {item}" for index, item in enumerate(plan))
        )
        executor = Agent(
            llm=self.llm,
            tools=self.tools,
            memory=self.memory,
            trace_path=self.trace_path,
            max_steps=8,
        )
        return executor.run(executor_task)

    def make_plan(self, task: str) -> list[str]:
        prompt = (
            "你是 Planner。请把用户任务拆成 3 到 5 个执行步骤。\n"
            '只输出 JSON：{"steps": ["步骤1", "步骤2"]}'
        )
        output = self.llm.complete([system(prompt), user(task)])
        try:
            parsed = json.loads(output)
            steps = parsed.get("steps", [])
            if isinstance(steps, list) and all(isinstance(step, str) for step in steps):
                return steps
        except json.JSONDecodeError:
            pass

        lines = [line.strip("- 0123456789.、") for line in output.splitlines()]
        steps = [line for line in lines if line]
        if steps:
            return steps[:5]
        return ["搜索相关资料", "阅读最相关资料", "整理要点", "输出最终答案"]
