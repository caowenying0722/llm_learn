# Interview Q&A

这份文档用于准备 Beginner Agent Lab / Deep Research Agent Prototype 的简历面试问答。

## 简历项目描述

项目名：

```text
Deep Research Agent Prototype | Python, LLM, Tool Calling, Firecrawl, Evaluation
```

英文描述：

```text
Built an end-to-end Deep Research Agent pipeline in Python, integrating planning, tool calling, Firecrawl web search, local note retrieval, citation tracking, report generation, rubric-based evaluation, automatic revision, checkpoint resume, and benchmark reporting.
```

中文描述：

```text
从零实现一个 Deep Research Agent 原型，支持任务规划、工具调用、网页搜索、本地资料检索、来源追踪、结构化报告生成、Rubric 评审、自动修订、Checkpoint 恢复和 Benchmark 评估。
```

## 推荐简历 Bullet

英文版：

```text
- Built an end-to-end Deep Research Agent pipeline in Python, integrating planning, tool calling, Firecrawl web search, local note retrieval, citation tracking, report generation, rubric-based evaluation, and automatic revision.
- Designed an artifact workspace and checkpoint mechanism that persists plan, sources, draft, review, final report, trace, and state files for reproducible runs and stage-level resume.
- Implemented source quality tracking and a source store to deduplicate local/web sources and attach metadata such as source type, credibility, access date, URL, and citation locator.
- Added quality gates including plan review, evidence checking, rubric evaluation, and recovery policy to decide whether to revise or rerun stages.
- Built a benchmark runner over JSONL research tasks, recording final score, evidence score, source count, revision rounds, runtime, and workspace path.
```

中文版：

```text
- 从零实现端到端研究型 Agent 流水线，覆盖任务规划、工具调用、网页搜索、本地资料检索、来源追踪、结构化报告生成、Rubric 评审和自动修订。
- 设计 artifact workspace 与 checkpoint 机制，持久化 plan、sources、draft、review、final、trace、state 等中间产物，支持按阶段 resume / force rerun。
- 实现来源质量追踪与 Source Store，支持 local/web 来源去重、可信度标注、访问日期记录和 citation 输出。
- 引入 PlanCritic、EvidenceGate、Critic、Reviser 和 AutoRecoveryPolicy，提升报告质量并降低无来源生成和低质量输出风险。
- 构建 JSONL benchmark runner，记录 final_score、evidence_score、source 数量、修订轮数、运行时间和 workspace 路径，用于评估 Agent 质量。
```

## 面试问题与回答

### 1. 你这个 Agent 和普通 RAG 有什么区别？

普通 RAG 主要是“检索 + 生成”。这个项目在检索之外增加了任务规划、来源质量追踪、报告生成、Rubric 评审、自动修订、checkpoint 恢复和 benchmark。

所以它不是一次性回答，而是一条可观测、可恢复、可评估的研究流水线。

### 2. 你怎么避免模型胡编？

我做了三层约束：

1. `SourceTracker` 会记录 local/web 来源，并在报告中输出引用。
2. `EvidenceGate` 在写报告前检查来源数量、web 来源和可信度。
3. `Critic` 会用 evidence rubric 评估证据充分性，低分时 `AutoRecoveryPolicy` 会建议重跑 `sources / draft / review / revision` 等阶段。

### 3. 如果 pipeline 中途失败怎么办？

每次运行都会生成 `runs/<id>/` 工作区，保存：

```text
input.json
config.json
state.json
plan.json
sources.json
draft.md
review.json
final.md
trace.json
```

`resume(workspace_path)` 会读取已有 artifact，跳过已经完成的阶段。也支持：

```python
pipeline.resume(path, force_rerun=["review"])
```

这种按阶段重跑。

### 4. 为什么要做 artifact workspace？

Agent 输出不稳定，如果不保存中间产物，很难复现和调试。

workspace 让每一步都有证据：计划是什么、搜到了哪些来源、初稿是什么、评审怎么打分、最终报告怎么来的。

这对 debug、评估和项目展示都很重要。

### 5. 你的评估指标是什么？

Critic 输出总分和五个 rubric：

```text
correctness
evidence
clarity
completeness
safety
```

Benchmark 还会记录：

```text
source 数量
是否使用 web search
revision rounds
runtime
workspace
```

### 6. Source Store 解决什么问题？

它解决来源复用和去重问题。

web 来源按 URL 去重，本地来源按 `title + locator` 去重。这样多次运行不会重复收集同一个来源，也可以逐渐形成一个可复用的 source registry。

### 7. PlanCritic 有什么用？

Planner 输出不一定可靠。`PlanCritic` 会检查计划是否包含搜索、报告、评审等关键步骤。

如果计划太粗或缺少关键环节，`PlanReviser` 会先修计划再执行。

### 8. EvidenceGate 和 Critic 有什么区别？

`EvidenceGate` 是写报告前的前置质量门，检查 sources 是否足够。

`Critic` 是报告生成后的质量评估，检查最终内容是否正确、完整、清晰、有证据。

### 9. 为什么不直接让大模型一次写完？

一次写完不可控，也难以追踪错误来源。

这个系统拆成规划、检索、写作、评审、修订，每一步都有 artifact 和质量检查，更适合复杂研究任务。

### 10. 你项目里最难的部分是什么？

最难的不是调用模型，而是让 Agent 可观测和可恢复。

我重点设计了 workspace、state、trace、checkpoint、force_rerun 和质量门。真实 Agent 的问题通常不是“不会回答”，而是回答不稳定、无法复现、失败后难恢复。

### 11. Web Search 是怎么接入的？

项目里实现了 `WebSearchTool`，支持 Firecrawl 和 Brave。

当前 Firecrawl 使用：

```text
POST https://api.firecrawl.dev/v2/search
Authorization: Bearer <SEARCH_API_KEY>
```

如果没有搜索 API key，会自动 fallback 到 mock web results，保证教学和测试流程不依赖外部服务。

### 12. Benchmark 有什么意义？

Benchmark 让项目从“能跑”变成“能评估”。

`examples/20_run_benchmark.py` 会读取 `datasets/research_tasks.jsonl`，批量运行任务，并记录：

```text
final_score
evidence_score
num_sources
used_web_search
revision_rounds
runtime_seconds
workspace
```

这可以用于比较不同配置、不同模型或不同 pipeline 策略的效果。

## 面试展示建议

面试时可以打开某次运行：

```text
runs/<某次运行>/
```

重点展示：

```text
input.json
plan.json
plan_review.json
sources.json
evidence_gate.json
draft.md
review.json
recovery_policy.json
final.md
trace.json
```

推荐讲法：

```text
这是一次完整运行的所有中间产物。sources.json 记录来源，review.json 记录 rubric 分数，recovery_policy.json 记录如果质量不够应该重跑哪些阶段，final.md 是最终报告。
```

