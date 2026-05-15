from src.llm import MockLLM
from src.report import ReportWriter


def test_report_writer_returns_report_with_title():
    llm = MockLLM(
        [
            "# LLM Agent 入门报告\n\n## 摘要\n内容\n\n## 关键发现\n内容\n\n## 证据\n内容\n\n## 局限性\n内容\n\n## 下一步\n内容"
        ]
    )
    report = ReportWriter(llm).write(task="写报告", material="材料")

    assert report.title == "LLM Agent 入门报告"
    assert "## 摘要" in report.markdown
