from src.critic import Review


class AutoRecoveryPolicy:
    """Map quality failures to pipeline stages that should be rerun."""

    def __init__(self, min_rubric_score: int = 7):
        self.min_rubric_score = min_rubric_score

    def stages_for_review(self, review: Review) -> list[str]:
        stages: list[str] = []
        rubric = review.rubric
        if rubric.get("evidence", 10) < self.min_rubric_score:
            stages.extend(["sources", "draft", "review", "revision"])
        if rubric.get("clarity", 10) < self.min_rubric_score:
            stages.extend(["draft", "review", "revision"])
        if rubric.get("completeness", 10) < self.min_rubric_score:
            stages.extend(["plan", "execute", "draft", "review", "revision"])
        if review.score < self.min_rubric_score:
            stages.extend(["review", "revision"])
        return list(dict.fromkeys(stages))
