from dataclasses import asdict, dataclass
from pathlib import Path
import json


@dataclass
class PipelineConfig:
    max_revision_rounds: int = 2
    min_review_score: int = 8
    max_sources: int = 5
    max_chars_per_source: int = 1200
    search_local_first: bool = True
    use_web_search: bool = False
    source_store_path: str = "data/source_store.json"
    enable_plan_critic: bool = True
    enable_evidence_gate: bool = True
    enable_auto_recovery: bool = True
    min_plan_score: int = 8
    min_evidence_sources: int = 2
    require_web_source: bool = False
    min_rubric_score: int = 7

    def to_dict(self) -> dict[str, int | bool]:
        return asdict(self)

    @classmethod
    def from_json(cls, path: str | Path) -> "PipelineConfig":
        data = json.loads(Path(path).read_text(encoding="utf-8"))
        return cls(**data)
