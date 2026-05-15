from dataclasses import dataclass

from src.sources import Source


@dataclass
class EvidenceGateResult:
    passed: bool
    issues: list[str]
    suggestions: list[str]


class EvidenceGate:
    """Decide whether sources are strong enough before writing a report."""

    def __init__(self, min_sources: int = 2, require_web_source: bool = False, allow_low_only: bool = False):
        self.min_sources = min_sources
        self.require_web_source = require_web_source
        self.allow_low_only = allow_low_only

    def check(self, sources: list[Source]) -> EvidenceGateResult:
        issues: list[str] = []
        suggestions: list[str] = []
        if len(sources) < self.min_sources:
            issues.append(f"来源数量不足：{len(sources)} < {self.min_sources}")
            suggestions.append("增加本地搜索或网页搜索来源。")
        if self.require_web_source and not any(source.source_type == "web" for source in sources):
            issues.append("缺少网页来源。")
            suggestions.append("开启 use_web_search 或重跑 sources 阶段。")
        if not self.allow_low_only and sources and all(source.credibility == "low" for source in sources):
            issues.append("所有来源可信度都偏低。")
            suggestions.append("补充 medium/high credibility 来源。")
        return EvidenceGateResult(passed=not issues, issues=issues, suggestions=suggestions)
