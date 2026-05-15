import argparse
import json
import sys
import time
from pathlib import Path

from src.llm import MockLLM, OpenAILLM
from src.memory import Memory
from src.pipeline_config import PipelineConfig
from src.research_pipeline import MiniResearchPipeline


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Run the end-to-end research agent.")
    parser.add_argument("task", help="研究任务")
    parser.add_argument("--query", default=None, help="搜索关键词，默认从任务中复用")
    parser.add_argument("--notes", default="data/notes", help="本地资料目录")
    parser.add_argument("--memory", default="data/memory.json", help="记忆文件")
    parser.add_argument("--runs", default="runs", help="运行工作区目录")
    parser.add_argument("--report", default=None, help="额外保存 final report 的路径")
    parser.add_argument("--mock", action="store_true", help="使用离线 MockLLM")
    parser.add_argument("--web", action="store_true", help="启用 web_search")
    parser.add_argument("--max-sources", type=int, default=5)
    parser.add_argument("--max-revision-rounds", type=int, default=2)
    parser.add_argument("--require-web-source", action="store_true")
    return parser


def build_llm(mock: bool):
    if not mock:
        return OpenAILLM()
    return MockLLM(
        [
            '{"steps": ["搜索资料", "收集证据", "写报告", "评审并修订"]}',
            '{"type": "final", "answer": "执行结果：已收集资料并准备写报告。"}',
            "# Mock 研究报告\n\n## 摘要\n这是离线演示报告。\n\n## 关键发现\nAgent 包含规划、工具、记忆和评审。\n\n## 证据\n本地资料。\n\n## 局限性\nMock 模型不会真实推理。\n\n## 下一步\n接入真实模型。",
            '{"score": 8, "passed": true, "rubric": {"correctness": 8, "evidence": 8, "clarity": 8, "completeness": 8, "safety": 10}, "issues": [], "suggestions": []}',
        ]
    )


def run_app(args: argparse.Namespace) -> dict:
    start = time.time()
    config = PipelineConfig(
        max_sources=args.max_sources,
        max_revision_rounds=args.max_revision_rounds,
        use_web_search=args.web,
        require_web_source=args.require_web_source,
    )
    pipeline = MiniResearchPipeline(
        llm=build_llm(args.mock),
        notes_dir=args.notes,
        memory=Memory(args.memory),
        runs_dir=args.runs,
        config=config,
    )
    result = pipeline.run(
        task=args.task,
        query=args.query or args.task,
        report_path=args.report,
    )
    elapsed = round(time.time() - start, 2)
    summary = {
        "final_score": result.review.score,
        "passed": result.review.passed,
        "sources": len(result.sources),
        "revision_rounds": result.revision.iterations,
        "runtime_seconds": elapsed,
        "workspace": str(result.workspace.root),
        "report": str(result.workspace.path("final.md")),
    }
    return summary


def main() -> None:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    args = build_parser().parse_args()
    summary = run_app(args)
    print(json.dumps(summary, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
