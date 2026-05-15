from pathlib import Path

from src.llm import MockLLM
from src.memory import Memory
from src.pipeline_config import PipelineConfig
from src.research_pipeline import MiniResearchPipeline


def test_mini_research_pipeline_runs_end_to_end(tmp_path: Path):
    notes = tmp_path / "notes"
    notes.mkdir()
    (notes / "agent.md").write_text("LLM Agent 包含模型、工具和记忆。", encoding="utf-8")
    llm = MockLLM(
        [
            '{"steps": ["搜索资料", "写报告"]}',
            '{"type": "final", "answer": "执行结果：Agent 包含模型、工具和记忆。"}',
            "# 报告\n\n## 摘要\nAgent 入门\n\n## 关键发现\n包含模型、工具和记忆\n\n## 证据\n本地资料\n\n## 局限性\n资料少\n\n## 下一步\n继续扩展",
            '{"score": 6, "passed": false, "rubric": {"correctness": 8, "evidence": 4, "clarity": 8, "completeness": 6, "safety": 10}, "issues": ["引用不足"], "suggestions": ["保留参考来源"]}',
            '{"score": 6, "passed": false, "rubric": {"correctness": 8, "evidence": 4, "clarity": 8, "completeness": 6, "safety": 10}, "issues": ["引用不足"], "suggestions": ["保留参考来源"]}',
            "# 修订报告\n\n补充参考来源。",
            '{"score": 9, "passed": true, "rubric": {"correctness": 9, "evidence": 9, "clarity": 9, "completeness": 9, "safety": 10}, "issues": [], "suggestions": []}',
        ]
    )
    output = tmp_path / "report.md"
    result = MiniResearchPipeline(
        llm=llm,
        notes_dir=notes,
        memory=Memory(tmp_path / "memory.json"),
        runs_dir=tmp_path / "runs",
        config=PipelineConfig(
            source_store_path=str(tmp_path / "source_store.json"),
            enable_plan_critic=False,
        ),
    ).run("写报告", query="Agent", report_path=output)

    assert result.report.markdown == "# 修订报告\n\n补充参考来源。"
    assert output.exists()
    assert result.sources[0].title == "agent.md"
    assert result.workspace.path("plan.json").exists()
    assert result.workspace.path("sources.json").exists()
    assert result.workspace.path("draft.md").exists()
    assert result.workspace.path("review.json").exists()
    assert result.workspace.path("final.md").exists()
    assert result.workspace.read_json("state.json")["state"] == "DONE"
    assert result.workspace.path("evidence_gate.json").exists()
    assert result.workspace.path("recovery_policy.json").exists()
    assert result.workspace.read_json("config.json")["max_sources"] == 5
    source_data = result.workspace.read_json("sources.json")[0]
    assert source_data["source_type"] == "local"
    assert source_data["credibility"] == "high"


def test_mini_research_pipeline_resumes_from_existing_artifacts(tmp_path: Path):
    notes = tmp_path / "notes"
    notes.mkdir()
    (notes / "agent.md").write_text("LLM Agent 包含模型、工具和记忆。", encoding="utf-8")
    first_llm = MockLLM(
        [
            '{"steps": ["搜索资料", "写报告"]}',
            '{"type": "final", "answer": "执行结果"}',
            "# 草稿\n\n## 摘要\n内容",
            '{"score": 9, "passed": true, "rubric": {"correctness": 9, "evidence": 9, "clarity": 9, "completeness": 9, "safety": 10}, "issues": [], "suggestions": []}',
        ]
    )
    pipeline = MiniResearchPipeline(
        llm=first_llm,
        notes_dir=notes,
        memory=Memory(tmp_path / "memory.json"),
        runs_dir=tmp_path / "runs",
        config=PipelineConfig(
            max_revision_rounds=1,
            max_sources=1,
            source_store_path=str(tmp_path / "source_store.json"),
            enable_plan_critic=False,
        ),
    )
    first_result = pipeline.run("写报告", query="Agent")

    second_llm = MockLLM(["SHOULD NOT BE USED"])
    resumed = MiniResearchPipeline(
        llm=second_llm,
        notes_dir=notes,
        memory=Memory(tmp_path / "memory.json"),
    ).resume(first_result.workspace.root)

    assert resumed.report.markdown == first_result.report.markdown
    assert second_llm.calls == []


def test_mini_research_pipeline_force_rerun_review(tmp_path: Path):
    notes = tmp_path / "notes"
    notes.mkdir()
    (notes / "agent.md").write_text("LLM Agent 包含模型、工具和记忆。", encoding="utf-8")
    first_llm = MockLLM(
        [
            '{"steps": ["搜索资料", "写报告"]}',
            '{"type": "final", "answer": "执行结果"}',
            "# 草稿\n\n## 摘要\n内容",
            '{"score": 6, "passed": false, "rubric": {"correctness": 8, "evidence": 4, "clarity": 8, "completeness": 6, "safety": 10}, "issues": ["旧评审"], "suggestions": ["旧建议"]}',
            '{"score": 6, "passed": false, "rubric": {"correctness": 8, "evidence": 4, "clarity": 8, "completeness": 6, "safety": 10}, "issues": ["旧评审"], "suggestions": ["旧建议"]}',
            "# 旧修订",
        ]
    )
    pipeline = MiniResearchPipeline(
        llm=first_llm,
        notes_dir=notes,
        memory=Memory(tmp_path / "memory.json"),
        runs_dir=tmp_path / "runs",
        config=PipelineConfig(
            max_revision_rounds=1,
            source_store_path=str(tmp_path / "source_store.json"),
            enable_plan_critic=False,
        ),
    )
    result = pipeline.run("写报告", query="Agent")

    second_llm = MockLLM(
        [
            '{"score": 9, "passed": true, "rubric": {"correctness": 9, "evidence": 9, "clarity": 9, "completeness": 9, "safety": 10}, "issues": [], "suggestions": []}',
        ]
    )
    resumed = MiniResearchPipeline(
        llm=second_llm,
        notes_dir=notes,
        memory=Memory(tmp_path / "memory.json"),
    ).resume(result.workspace.root, force_rerun=["review"])

    assert resumed.review.score == 9
    assert "# 草稿" in resumed.report.markdown
    assert "## 参考来源" in resumed.report.markdown
