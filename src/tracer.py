import json
from datetime import datetime
from pathlib import Path
from typing import Any


class TraceRecorder:
    """Save each agent step so learners can debug the agent loop."""

    def __init__(self, path: str | Path = "data/traces/latest.json"):
        self.path = Path(path)
        self.data: dict[str, Any] = {}

    def start(self, task: str) -> None:
        self.data = {
            "task": task,
            "started_at": datetime.now().isoformat(timespec="seconds"),
            "steps": [],
            "final_answer": None,
        }
        self.save()

    def add_step(
        self,
        step: int,
        llm_output: str,
        action_name: str | None = None,
        action_args: dict[str, Any] | None = None,
        observation: str | None = None,
        final_answer: str | None = None,
        error: str | None = None,
    ) -> None:
        self.data.setdefault("steps", []).append(
            {
                "step": step,
                "llm_output": llm_output,
                "action_name": action_name,
                "action_args": action_args,
                "observation": observation,
                "final_answer": final_answer,
                "error": error,
            }
        )
        self.save()

    def finish(self, final_answer: str) -> None:
        self.data["final_answer"] = final_answer
        self.data["finished_at"] = datetime.now().isoformat(timespec="seconds")
        self.save()

    def save(self) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.path.write_text(
            json.dumps(self.data, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )
