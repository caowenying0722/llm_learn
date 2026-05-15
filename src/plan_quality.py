import json
from dataclasses import dataclass

from src.llm import LLMClient
from src.messages import system, user


@dataclass
class PlanReview:
    score: int
    passed: bool
    issues: list[str]
    suggestions: list[str]


class PlanCritic:
    """Check whether a plan is good enough before execution."""

    def __init__(self, llm: LLMClient | None = None):
        self.llm = llm

    def review(self, task: str, plan: list[str]) -> PlanReview:
        heuristic = self._heuristic_review(plan)
        if heuristic.passed or self.llm is None:
            return heuristic

        prompt = f"""请评审这个计划是否足以完成任务。

任务：
{task}

计划：
{json.dumps(plan, ensure_ascii=False)}

只输出 JSON：
{{"score": 1-10, "passed": true/false, "issues": ["问题"], "suggestions": ["建议"]}}
"""
        output = self.llm.complete(
            [
                system("你是严格的计划评审器，只输出 JSON。"),
                user(prompt),
            ]
        )
        try:
            data = json.loads(output)
        except json.JSONDecodeError:
            return heuristic
        return PlanReview(
            score=int(data.get("score", heuristic.score)),
            passed=bool(data.get("passed", heuristic.passed)),
            issues=list(data.get("issues", heuristic.issues)),
            suggestions=list(data.get("suggestions", heuristic.suggestions)),
        )

    @staticmethod
    def _heuristic_review(plan: list[str]) -> PlanReview:
        text = "\n".join(plan).lower()
        issues: list[str] = []
        suggestions: list[str] = []
        checks = [
            ("搜索", "计划缺少资料搜索步骤。", "加入搜索或资料收集步骤。"),
            ("报告", "计划缺少报告产出步骤。", "加入结构化报告写作步骤。"),
            ("评审", "计划缺少评审步骤。", "加入评审或质量检查步骤。"),
        ]
        for keyword, issue, suggestion in checks:
            if keyword.lower() not in text:
                issues.append(issue)
                suggestions.append(suggestion)
        if len(plan) < 3:
            issues.append("计划步骤太少。")
            suggestions.append("拆成至少 3 个步骤。")
        score = max(1, 10 - len(issues) * 2)
        return PlanReview(score=score, passed=score >= 8, issues=issues, suggestions=suggestions)


class PlanReviser:
    """Improve a weak plan using review suggestions."""

    def __init__(self, llm: LLMClient | None = None):
        self.llm = llm

    def revise(self, task: str, plan: list[str], review: PlanReview) -> list[str]:
        if self.llm is None:
            return self._heuristic_revise(plan)

        prompt = f"""请根据评审意见改进计划。

任务：
{task}

原计划：
{json.dumps(plan, ensure_ascii=False)}

问题：
{json.dumps(review.issues, ensure_ascii=False)}

建议：
{json.dumps(review.suggestions, ensure_ascii=False)}

只输出 JSON：{{"steps": ["步骤1", "步骤2"]}}
"""
        output = self.llm.complete(
            [
                system("你是计划修订器，只输出 JSON。"),
                user(prompt),
            ]
        )
        try:
            data = json.loads(output)
            steps = data.get("steps", [])
            if isinstance(steps, list) and all(isinstance(step, str) for step in steps):
                return steps
        except json.JSONDecodeError:
            pass
        return self._heuristic_revise(plan)

    @staticmethod
    def _heuristic_revise(plan: list[str]) -> list[str]:
        revised = list(plan)
        joined = "\n".join(revised)
        if "搜索" not in joined:
            revised.insert(0, "搜索并收集相关资料")
        if "报告" not in joined:
            revised.append("写出结构化研究报告")
        if "评审" not in joined:
            revised.append("评审报告质量并根据建议修订")
        return revised
