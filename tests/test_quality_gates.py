from src.critic import Review
from src.evidence_gate import EvidenceGate
from src.plan_quality import PlanCritic, PlanReviser
from src.recovery import AutoRecoveryPolicy
from src.sources import Source


def test_plan_critic_and_reviser_improve_weak_plan():
    weak_plan = ["写答案"]
    review = PlanCritic().review("写研究报告", weak_plan)
    revised = PlanReviser().revise("写研究报告", weak_plan, review)

    assert review.passed is False
    assert any("搜索" in step for step in revised)
    assert any("评审" in step for step in revised)


def test_evidence_gate_requires_enough_sources_and_web():
    sources = [
        Source(id="1", title="note.md", locator="note.md:1", snippet="Agent", source_type="local", credibility="high")
    ]
    result = EvidenceGate(min_sources=2, require_web_source=True).check(sources)

    assert result.passed is False
    assert any("来源数量不足" in issue for issue in result.issues)
    assert any("缺少网页来源" in issue for issue in result.issues)


def test_auto_recovery_policy_maps_low_rubric_to_stages():
    review = Review(
        score=6,
        passed=False,
        rubric={"evidence": 4, "clarity": 8, "completeness": 5, "safety": 10},
        issues=[],
        suggestions=[],
    )
    stages = AutoRecoveryPolicy(min_rubric_score=7).stages_for_review(review)

    assert "sources" in stages
    assert "plan" in stages
    assert "revision" in stages
