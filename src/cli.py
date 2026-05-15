import argparse
import sys
from pathlib import Path

from src.agent import Agent
from src.llm import MockLLM, OpenAILLM
from src.memory import Memory
from src.tools import default_tools


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Run the Beginner Agent Lab CLI.")
    parser.add_argument("task", help="要交给 Agent 的任务")
    parser.add_argument("--mock", action="store_true", help="使用离线 Mock 模型")
    parser.add_argument("--memory", default="data/memory.json", help="记忆文件路径")
    parser.add_argument("--notes", default="data/notes", help="资料目录")
    parser.add_argument("--trace", default="data/traces/latest.json", help="Trace 输出路径")
    return parser


def main() -> None:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")

    args = build_parser().parse_args()
    if args.mock:
        llm = MockLLM(
            [
                '{"type": "action", "name": "search_notes", "args": {"query": "Agent"}}',
                '{"type": "action", "name": "file_read", "args": {"path": "agent_intro.md"}}',
                '{"type": "final", "answer": "# 迷你研究报告\\n\\nLLM Agent 是会围绕目标循环思考、调用工具并观察结果的程序。"}',
            ]
        )
    else:
        llm = OpenAILLM()

    agent = Agent(
        llm=llm,
        tools=default_tools(base_dir=Path(args.notes)),
        memory=Memory(args.memory),
        trace_path=args.trace,
    )
    print(agent.run(args.task))


if __name__ == "__main__":
    main()
