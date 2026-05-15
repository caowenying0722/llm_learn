from src.critic import Critic
from src.llm import MockLLM
from src.reviser import Reviser


def test_reviser_rewrites_when_review_fails():
    llm = MockLLM(
        [
            '{"score": 5, "passed": false, "issues": ["太短"], "suggestions": ["补充细节"]}',
            "改写后的答案",
            '{"score": 9, "passed": true, "issues": [], "suggestions": []}',
        ]
    )
    result = Reviser(llm, critic=Critic(llm)).improve("任务", "初稿", max_rounds=2)

    assert result.answer == "改写后的答案"
    assert len(result.reviews) == 2
    assert result.reviews[-1].passed is True
