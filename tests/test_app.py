import argparse

from src.app import run_app


def test_app_runs_mock_pipeline(tmp_path):
    args = argparse.Namespace(
        task="写一份 Agent 报告",
        query="Agent",
        notes="data/notes",
        memory=str(tmp_path / "memory.json"),
        runs=str(tmp_path / "runs"),
        report=None,
        mock=True,
        web=False,
        max_sources=3,
        max_revision_rounds=1,
        require_web_source=False,
    )

    summary = run_app(args)

    assert summary["final_score"] == 8
    assert summary["sources"] >= 1
    assert "workspace" in summary
    assert "report" in summary
