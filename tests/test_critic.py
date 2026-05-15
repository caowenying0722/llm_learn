from src.critic import Critic
from src.llm import MockLLM


def test_critic_parses_json_review():
    llm = MockLLM(
        [
            '{"score": 8, "passed": true, "rubric": {"correctness": 9, "evidence": 7, "clarity": 8, "completeness": 8, "safety": 10}, "issues": ["证据略少"], "suggestions": ["补充引用"]}'
        ]
    )
    review = Critic(llm).review(task="写报告", answer="报告内容")

    assert review.score == 8
    assert review.passed is True
    assert review.rubric["evidence"] == 7
    assert review.issues == ["证据略少"]
    assert "补充引用" in review.to_markdown()


def test_critic_handles_invalid_json():
    review = Critic(MockLLM(["不是 JSON"])).review(task="x", answer="y")

    assert review.passed is False
    assert review.score == 0
    assert review.rubric["correctness"] == 0
