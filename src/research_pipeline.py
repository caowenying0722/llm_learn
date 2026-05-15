from dataclasses import dataclass
from pathlib import Path

from src.critic import Critic, Review
from src.evidence_gate import EvidenceGate
from src.llm import LLMClient
from src.memory import Memory
from src.pipeline_config import PipelineConfig
from src.plan_quality import PlanCritic, PlanReviser
from src.planner import PlannerExecutor
from src.recovery import AutoRecoveryPolicy
from src.report import Report, ReportWriter
from src.reviser import Reviser, RevisionResult
from src.source_store import SourceStore
from src.sources import Source, SourceTracker
from src.tools import default_tools
from src.workspace import ArtifactWorkspace


@dataclass
class ResearchPipelineResult:
    report: Report
    sources: list[Source]
    review: Review
    revision: RevisionResult
    workspace: ArtifactWorkspace


class MiniResearchPipeline:
    """Minimal deep-research pipeline: plan, gather, write, review, revise."""

    def __init__(
        self,
        llm: LLMClient,
        notes_dir: str | Path = "data/notes",
        memory: Memory | None = None,
        runs_dir: str | Path = "runs",
        config: PipelineConfig | None = None,
    ):
        self.llm = llm
        self.notes_dir = Path(notes_dir)
        self.memory = memory or Memory()
        self.runs_dir = Path(runs_dir)
        self.config = config or PipelineConfig()

    def run(
        self,
        task: str,
        query: str,
        report_path: str | Path | None = None,
        workspace: ArtifactWorkspace | None = None,
    ) -> ResearchPipelineResult:
        workspace = workspace or ArtifactWorkspace.create(task=task, base_dir=self.runs_dir)
        workspace.write_json("config.json", self.config.to_dict())
        workspace.write_json("input.json", {"task": task, "query": query})

        sources = self._collect_sources(workspace, query)
        plan = self._make_plan(workspace, task, query)
        planner_answer = self._execute_plan(workspace, task, query, plan)
        tracker = self._tracker_from_sources(sources)
        report = self._write_draft(workspace, task, planner_answer, tracker)
        review = self._review_draft(workspace, task, report)
        revision = self._revise(workspace, task, report, review)
        final_report = Report(title=report.title, markdown=revision.answer)

        if report_path:
            final_report.save(report_path)

        workspace.set_state("DONE")
        return ResearchPipelineResult(
            report=final_report,
            sources=sources,
            review=review,
            revision=revision,
            workspace=workspace,
        )

    def resume(
        self,
        workspace_path: str | Path,
        report_path: str | Path | None = None,
        force_rerun: list[str] | None = None,
    ) -> ResearchPipelineResult:
        workspace = ArtifactWorkspace.open(workspace_path)
        config_path = workspace.path("config.json")
        if config_path.exists():
            self.config = PipelineConfig(**workspace.read_json("config.json"))
        self._clear_for_rerun(workspace, force_rerun or [])
        inputs = workspace.read_json("input.json")
        return self.run(
            task=inputs["task"],
            query=inputs["query"],
            report_path=report_path,
            workspace=workspace,
        )

    def _collect_sources(self, workspace: ArtifactWorkspace, query: str) -> list[Source]:
        if workspace.exists("sources.json"):
            return [Source.from_dict(item) for item in workspace.read_json("sources.json")]

        tracker = SourceTracker(self.notes_dir)
        sources: list[Source] = []
        if self.config.search_local_first:
            sources.extend(tracker.search_notes(query=query, max_results=self.config.max_sources))
        if self.config.use_web_search and len(sources) < self.config.max_sources:
            remaining = self.config.max_sources - len(sources)
            sources.extend(tracker.web_search(query=query, max_results=remaining))

        store = SourceStore(self.config.source_store_path)
        sources = store.add_many(sources)
        workspace.set_state("SOURCES_COLLECTED")
        workspace.write_json("sources.json", [source.to_dict() for source in sources])
        if self.config.enable_evidence_gate:
            gate = EvidenceGate(
                min_sources=self.config.min_evidence_sources,
                require_web_source=self.config.require_web_source,
            )
            result = gate.check(sources)
            workspace.write_json(
                "evidence_gate.json",
                {
                    "passed": result.passed,
                    "issues": result.issues,
                    "suggestions": result.suggestions,
                },
            )
            if not result.passed and self.config.use_web_search is False:
                workspace.write_json(
                    "recovery_hint.json",
                    {
                        "reason": "evidence_gate_failed",
                        "suggested_force_rerun": ["sources", "draft", "review", "revision"],
                        "suggested_config": {"use_web_search": True},
                    },
                )
        return sources

    def _make_plan(self, workspace: ArtifactWorkspace, task: str, query: str) -> list[str]:
        if workspace.exists("plan.json"):
            return list(workspace.read_json("plan.json").get("steps", []))
        planner = PlannerExecutor(
            llm=self.llm,
            tools=default_tools(self.notes_dir),
            memory=self.memory,
            trace_path=workspace.path("trace.json"),
        )
        plan = planner.make_plan(f"{task}\n请优先使用本地资料关键词：{query}")
        if self.config.enable_plan_critic:
            plan_review = PlanCritic(self.llm).review(task=task, plan=plan)
            workspace.write_json(
                "plan_review.json",
                {
                    "score": plan_review.score,
                    "passed": plan_review.passed,
                    "issues": plan_review.issues,
                    "suggestions": plan_review.suggestions,
                },
            )
            if not plan_review.passed or plan_review.score < self.config.min_plan_score:
                plan = PlanReviser(self.llm).revise(task=task, plan=plan, review=plan_review)
                workspace.write_json("plan_revision.json", {"steps": plan})
        workspace.set_state("PLANNED")
        workspace.write_json("plan.json", {"steps": plan})
        return plan

    def _execute_plan(
        self,
        workspace: ArtifactWorkspace,
        task: str,
        query: str,
        plan: list[str],
    ) -> str:
        if workspace.exists("planner_answer.txt"):
            return workspace.read_text("planner_answer.txt")
        planner = PlannerExecutor(
            llm=self.llm,
            tools=default_tools(self.notes_dir),
            memory=self.memory,
            trace_path=workspace.path("trace.json"),
        )
        planner_answer = planner.run(
            f"{task}\n请优先使用本地资料关键词：{query}\n计划："
            + "\n".join(f"{index + 1}. {step}" for index, step in enumerate(plan)),
            plan=plan,
        )
        workspace.write_text("planner_answer.txt", planner_answer)
        return planner_answer

    def _tracker_from_sources(self, sources: list[Source]) -> SourceTracker:
        tracker = SourceTracker(self.notes_dir)
        tracker.sources = sources
        return tracker

    def _write_draft(
        self,
        workspace: ArtifactWorkspace,
        task: str,
        planner_answer: str,
        tracker: SourceTracker,
    ) -> Report:
        if workspace.exists("draft.md"):
            markdown = workspace.read_text("draft.md")
            return Report(title=ReportWriter._extract_title(markdown), markdown=markdown)
        material = "\n\n".join(
            [
                "Planner/Executor output:",
                planner_answer,
                "Source material:",
                tracker.read_material(max_chars_per_source=self.config.max_chars_per_source),
                "Bibliography:",
                tracker.bibliography(),
            ]
        )
        report = ReportWriter(self.llm).write(task=task, material=material)
        report.markdown = report.markdown.rstrip() + "\n\n## 参考来源\n" + tracker.bibliography() + "\n"
        workspace.set_state("DRAFT_WRITTEN")
        workspace.write_text("draft.md", report.markdown)
        return report

    def _review_draft(self, workspace: ArtifactWorkspace, task: str, report: Report) -> Review:
        if workspace.exists("review.json"):
            data = workspace.read_json("review.json")
            return Review(
                score=int(data.get("score", 0)),
                passed=bool(data.get("passed", False)),
                rubric=dict(data.get("rubric", {})),
                issues=list(data.get("issues", [])),
                suggestions=list(data.get("suggestions", [])),
            )
        critic = Critic(self.llm)
        review = critic.review(task=task, answer=report.markdown)
        workspace.set_state("REVIEWED")
        workspace.write_json(
            "review.json",
            {
                "score": review.score,
                "passed": review.passed,
                "rubric": review.rubric,
                "issues": review.issues,
                "suggestions": review.suggestions,
            },
        )
        if self.config.enable_auto_recovery:
            stages = AutoRecoveryPolicy(self.config.min_rubric_score).stages_for_review(review)
            workspace.write_json(
                "recovery_policy.json",
                {
                    "suggested_force_rerun": stages,
                    "reason": "rubric_or_score_below_threshold" if stages else "no_recovery_needed",
                },
            )
        return review

    def _revise(
        self,
        workspace: ArtifactWorkspace,
        task: str,
        report: Report,
        review: Review,
    ) -> RevisionResult:
        if workspace.exists("final.md"):
            final = workspace.read_text("final.md")
            return RevisionResult(answer=final, reviews=[review], iterations=0)
        critic = Critic(self.llm)
        revision = Reviser(self.llm, critic=critic).improve(
            task=task,
            draft=report.markdown,
            max_rounds=self.config.max_revision_rounds,
        )
        workspace.set_state("REVISED")
        workspace.write_text("final.md", revision.answer)
        return revision

    def _clear_for_rerun(self, workspace: ArtifactWorkspace, stages: list[str]) -> None:
        stage_files = {
            "sources": ["sources.json"],
            "plan": ["plan.json", "plan_review.json", "plan_revision.json", "planner_answer.txt", "trace.json", "draft.md", "review.json", "final.md"],
            "execute": ["planner_answer.txt", "trace.json", "draft.md", "review.json", "final.md"],
            "draft": ["draft.md", "review.json", "final.md"],
            "review": ["review.json", "final.md"],
            "revision": ["final.md"],
            "evidence": ["evidence_gate.json", "recovery_hint.json"],
        }
        aliases = {"source": "sources", "planning": "plan", "execution": "execute", "revise": "revision"}
        files_to_delete: set[str] = set()
        for stage in stages:
            normalized = aliases.get(stage, stage)
            files_to_delete.update(stage_files.get(normalized, []))
        for name in files_to_delete:
            path = workspace.path(name)
            if path.exists():
                path.unlink()
