import json
import re
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Any


PIPELINE_STATES = [
    "STARTED",
    "PLANNED",
    "SOURCES_COLLECTED",
    "DRAFT_WRITTEN",
    "REVIEWED",
    "REVISED",
    "DONE",
]


@dataclass
class ArtifactWorkspace:
    """Per-run folder for reproducible pipeline artifacts."""

    root: Path

    @classmethod
    def create(cls, task: str, base_dir: str | Path = "runs") -> "ArtifactWorkspace":
        timestamp = datetime.now().strftime("%Y%m%d-%H%M%S")
        slug = slugify(task)[:48] or "run"
        root = Path(base_dir) / f"{timestamp}-{slug}"
        root.mkdir(parents=True, exist_ok=True)
        workspace = cls(root=root)
        workspace.write_json("state.json", {"state": "STARTED", "history": ["STARTED"]})
        workspace.write_text("task.txt", task)
        return workspace

    @classmethod
    def open(cls, root: str | Path) -> "ArtifactWorkspace":
        return cls(root=Path(root))

    def path(self, name: str) -> Path:
        return self.root / name

    def write_text(self, name: str, content: str) -> Path:
        target = self.path(name)
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(content, encoding="utf-8")
        return target

    def write_json(self, name: str, data: dict[str, Any] | list[Any]) -> Path:
        target = self.path(name)
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
        return target

    def read_json(self, name: str) -> dict[str, Any]:
        return json.loads(self.path(name).read_text(encoding="utf-8"))

    def exists(self, name: str) -> bool:
        return self.path(name).exists()

    def read_text(self, name: str) -> str:
        return self.path(name).read_text(encoding="utf-8")

    def set_state(self, state: str) -> None:
        if state not in PIPELINE_STATES:
            raise ValueError(f"Unknown pipeline state: {state}")
        current = self.read_json("state.json") if self.path("state.json").exists() else {}
        history = list(current.get("history", []))
        history.append(state)
        self.write_json("state.json", {"state": state, "history": history})


def slugify(text: str) -> str:
    slug = re.sub(r"[^\w\u4e00-\u9fff]+", "-", text.strip().lower())
    return slug.strip("-")
