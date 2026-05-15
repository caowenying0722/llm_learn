from dataclasses import dataclass

from src.critic import Critic, Review
from src.llm import LLMClient
from src.messages import system, user


@dataclass
class RevisionResult:
    answer: str
    reviews: list[Review]
    iterations: int


class Reviser:
    """Revise an answer based on Critic feedback until it passes or stops."""

    def __init__(self, llm: LLMClient, critic: Critic | None = None):
        self.llm = llm
        self.critic = critic or Critic(llm)

    def improve(self, task: str, draft: str, max_rounds: int = 2) -> RevisionResult:
        answer = draft
        reviews: list[Review] = []

        for iteration in range(1, max_rounds + 1):
            review = self.critic.review(task=task, answer=answer)
            reviews.append(review)
            if review.passed:
                return RevisionResult(answer=answer, reviews=reviews, iterations=iteration)
            answer = self.rewrite(task=task, draft=answer, review=review)

        return RevisionResult(answer=answer, reviews=reviews, iterations=max_rounds)

    def rewrite(self, task: str, draft: str, review: Review) -> str:
        prompt = f"""请根据评审意见改写答案。

任务：
{task}

原答案：
{draft}

评审问题：
{chr(10).join(f"- {issue}" for issue in review.issues)}

Rubric 分数：
{chr(10).join(f"- {name}: {score}/10" for name, score in review.rubric.items()) or "- 未提供"}

改进建议：
{chr(10).join(f"- {suggestion}" for suggestion in review.suggestions)}

请直接输出改写后的最终答案，不要解释修改过程。
"""
        return self.llm.complete(
            [
                system("你是一个严谨的修订者，负责根据评审意见改进答案。"),
                user(prompt),
            ]
        ).strip()
