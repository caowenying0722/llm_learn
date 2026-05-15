# Project Case Study: Beginner Agent Lab

## 项目背景

Beginner Agent Lab 是一个从零实现的 Deep Research Agent 原型。项目目标不是简单调用大模型，而是构建一条可复现、可评估、可恢复的研究流水线：从规划任务、收集来源、生成报告，到评审质量、自动修订和保存运行产物。

## 系统架构

核心流程：

```text
User Task -> Planner -> PlanCritic -> SourceTracker -> EvidenceGate -> ReportWriter -> Critic -> Reviser -> Workspace
```

关键模块：

- `src/app.py`：统一命令行入口。
- `src/research_pipeline.py`：端到端研究流水线。
- `src/tools.py`：本地搜索、Firecrawl web search、文件读取、计算器。
- `src/sources.py` 和 `src/source_store.py`：来源跟踪、引用、去重和复用。
- `src/critic.py`：rubric-based evaluator。
- `src/reviser.py`：根据评审意见自动修订。
- `src/workspace.py`：每次运行的 artifact 工作区和状态机。

## 工程亮点

1. **来源可信度**：来源包含 `source_type`、`credibility`、`date_accessed`、`url`。
2. **可恢复运行**：`resume(workspace_path, force_rerun=[...])` 可以按阶段重跑。
3. **质量评估**：Critic 输出 correctness、evidence、clarity、completeness、safety 五项 rubric。
4. **自动修订**：Reviser 根据 Critic 的问题和建议生成改进版。
5. **可复现实验**：每次任务都有独立 `runs/...` artifact workspace。

## Benchmark

项目提供：

```text
datasets/research_tasks.jsonl
examples/20_run_benchmark.py
data/benchmark_results.jsonl
```

记录字段包括 final_score、evidence_score、num_sources、used_web_search、revision_rounds、runtime_seconds 和 workspace。

## 简历表述

> Built a production-style Deep Research Agent prototype in Python, featuring planning, tool calling, Firecrawl web search, source deduplication, citation tracking, artifact workspace, checkpoint resume, rubric-based evaluation, automatic revision, quality gates, and benchmark reporting.

## 面试追问准备

- **如何避免幻觉？** 通过来源跟踪、引用、evidence rubric 和 Critic 审查降低幻觉风险。
- **失败了如何恢复？** 通过 workspace artifact 和 `resume(..., force_rerun=[...])` 恢复。
- **如何评估质量？** 使用 correctness、evidence、clarity、completeness、safety 五项 rubric。
- **和普通 RAG 有什么区别？** 本项目不仅检索，还包含规划、执行、评审、修订、状态机和恢复策略。
