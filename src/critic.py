import json
from dataclasses import dataclass, field

from src.llm import LLMClient
from src.messages import system, user


@dataclass
class Review:
    score: int
    passed: bool
    issues: list[str]
    suggestions: list[str]
    rubric: dict[str, int] = field(default_factory=dict)

    def to_markdown(self) -> str:
        issues = "\n".join(f"- {item}" for item in self.issues) or "- 无"
        suggestions = "\n".join(f"- {item}" for item in self.suggestions) or "- 无"
        rubric = "\n".join(f"- {name}: {score}/10" for name, score in self.rubric.items()) or "- 未提供"
        status = "通过" if self.passed else "需要修改"
        return f"""# Review

Score: {self.score}/10
Status: {status}

## Rubric
{rubric}

## Issues
{issues}

## Suggestions
{suggestions}
"""


class Critic:
    """Evaluate whether an answer/report satisfies the task."""

    def __init__(self, llm: LLMClient):
        self.llm = llm

    def review(self, task: str, answer: str) -> Review:
        prompt = f"""请评审下面的答案是否完成任务。

任务：
{task}

答案：
{answer}

只输出 JSON：
{{
  "score": 1-10,
  "passed": true/false,
  "rubric": {{
    "correctness": 1-10,
    "evidence": 1-10,
    "clarity": 1-10,
    "completeness": 1-10,
    "safety": 1-10
  }},
  "issues": ["问题1"],
  "suggestions": ["建议1"]
}}
"""
        output = self.llm.complete(
            [
                system("你是严格但建设性的评审器，只输出 JSON。"),
                user(prompt),
            ]
        )
        return self._parse_review(output)

    @staticmethod
    def _parse_review(output: str) -> Review:
        cleaned = output.strip()
        if cleaned.startswith("```"):
            cleaned = cleaned.strip("`")
            cleaned = cleaned.removeprefix("json").strip()
        try:
            data = json.loads(cleaned)
        except json.JSONDecodeError:
            return Review(
                score=0,
                passed=False,
                rubric={
                    "correctness": 0,
                    "evidence": 0,
                    "clarity": 0,
                    "completeness": 0,
                    "safety": 0,
                },
                issues=["评审输出不是合法 JSON。"],
                suggestions=[output.strip()],
            )

        rubric = data.get("rubric", {})
        if not isinstance(rubric, dict):
            rubric = {}
        normalized_rubric = {
            name: int(score)
            for name, score in rubric.items()
            if name in {"correctness", "evidence", "clarity", "completeness", "safety"}
        }

        return Review(
            score=int(data.get("score", 0)),
            passed=bool(data.get("passed", False)),
            rubric=normalized_rubric,
            issues=list(data.get("issues", [])),
            suggestions=list(data.get("suggestions", [])),
        )
