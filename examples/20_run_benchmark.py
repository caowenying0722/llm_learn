import json
import sys
import time
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from src.app import build_llm
from src.memory import Memory
from src.pipeline_config import PipelineConfig
from src.research_pipeline import MiniResearchPipeline


TASKS_PATH = Path("datasets/research_tasks.jsonl")
OUTPUT_PATH = Path("data/benchmark_results.jsonl")


def load_tasks(path: Path) -> list[dict]:
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def main() -> None:
    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    results: list[dict] = []
    for item in load_tasks(TASKS_PATH):
        start = time.time()
        pipeline = MiniResearchPipeline(
            llm=build_llm(mock=True),
            notes_dir="data/notes",
            memory=Memory("data/memory.json"),
            config=PipelineConfig(use_web_search=False, max_sources=3),
        )
        result = pipeline.run(task=item["task"], query=item["query"])
        row = {
            "id": item["id"],
            "task": item["task"],
            "final_score": result.review.score,
            "evidence_score": result.review.rubric.get("evidence", 0),
            "num_sources": len(result.sources),
            "used_web_search": any(source.source_type == "web" for source in result.sources),
            "revision_rounds": result.revision.iterations,
            "runtime_seconds": round(time.time() - start, 2),
            "workspace": str(result.workspace.root),
        }
        results.append(row)
        print(json.dumps(row, ensure_ascii=False))

    OUTPUT_PATH.write_text(
        "\n".join(json.dumps(row, ensure_ascii=False) for row in results) + "\n",
        encoding="utf-8",
    )
    print(f"\nBenchmark saved to: {OUTPUT_PATH}")


if __name__ == "__main__":
    main()
