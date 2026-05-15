# Learning Path

## 01 Chat

目标：理解最小真实 LLM 调用。你只需要一组 messages，模型返回一段文本。

运行：

```bash
python examples/01_chat.py
```

## 02 Prompt

目标：理解 system prompt。Prompt 是给模型的行为边界和风格说明。

运行：

```bash
python examples/02_prompt.py
```

## 03 Tools

目标：理解工具协议。工具就是一个有名字、有说明、有参数、能返回文本结果的函数对象。

当前默认工具：

- `calculator`：安全计算四则运算。
- `search_notes`：搜索 `data/notes` 里的本地资料片段。
- `file_read`：读取指定本地资料文件。
- `todo`：生成待办列表。

运行：

```bash
python examples/03_tools.py
```

## 04 Agent Loop

目标：理解 ReAct 循环。模型先输出结构化 JSON action，程序执行工具，再把 Observation 交还给模型。

运行：

```bash
python examples/04_agent_loop.py
```

运行后查看：

```bash
type data\traces\latest.json
```

这个 trace 文件会告诉你 Agent 每一步到底做了什么。

## 05 Memory

目标：理解记忆。记忆把对话历史保存下来，下一轮可以继续使用。

运行：

```bash
python examples/05_memory.py
```

## 06 Mini Research Agent

目标：串起来。真实模型驱动 Agent 搜索本地资料、读取资料、生成 Markdown 研究报告。

运行：

```bash
python examples/06_mini_research_agent.py
```

学完这 6 步，你已经走通了一个 LLM Agent 的最小闭环。

## 下一阶段：路线 1-3

本项目现在已经包含三个扩展点：

1. Trace：`src/tracer.py` 会保存每一步 LLM 输出、工具调用和观察结果。
2. 本地搜索：`search_notes` 让 Agent 能先检索资料，再决定读取哪个文件。
3. 结构化工具调用：Agent 优先解析 JSON action/final，减少纯文本正则解析的不稳定性。

这三步对应真实 Agent 工程里最常见的问题：看不见过程、找不到资料、工具调用格式不稳定。

## 07 Native Tool Calling

目标：理解真实 API 的工具调用协议。模型不再靠文本输出 `Action`，而是返回原生 `tool_calls`，程序执行工具后用 `tool_call_id` 把结果发回模型。

运行：

```bash
python examples/07_native_tool_calling.py
```

看 trace：

```bash
type data\traces\native_latest.json
```

重点观察：

- `src/tools.py` 里的 `tool_to_openai_schema`
- `src/native_agent.py` 里的 `role: "tool"` 和 `tool_call_id`

## 08 Long / Short Memory

目标：理解为什么真实 Agent 需要分层记忆。

运行：

```bash
python examples/08_long_short_memory.py
```

当前 Memory 有三层：

- `messages`：短期对话历史。
- `facts`：长期事实，例如用户偏好、学习进度。
- `summary`：长会话摘要。

## 09 Planner + Executor

目标：理解“先规划，再执行”的 Agent 结构。

运行：

```bash
python examples/09_planner_executor.py
```

流程：

```text
用户任务 -> Planner 生成步骤 -> Executor 带着计划调用工具 -> 输出最终答案
```

这一步对应 DeepResearchAgent 里更复杂的 planning agent 思想。

## 10 Auto Summary Memory

目标：理解上下文压缩。真实 Agent 不能无限保存所有原始消息，所以需要把旧消息压缩成摘要，只保留最近几条原文。

运行：

```bash
python examples/10_auto_summary_memory.py
```

重点观察：

- `Memory.summarize(llm, keep_recent=2)`
- `memory.json` 里的 `summary`
- `messages` 只保留最近几条

## 11 Report Writer

目标：把 Agent 输出从“聊天回答”升级成“可交付报告”。

运行：

```bash
python examples/11_report_writer.py
```

输出会保存到：

```text
data/reports/agent_intro_report.md
```

报告固定包含：

- 摘要
- 关键发现
- 证据
- 局限性
- 下一步

## 12 Evaluator / Critic

目标：给 Agent 增加自检能力。Critic 会检查答案是否完成任务，并输出分数、问题和改进建议。

运行：

```bash
python examples/12_evaluator_critic.py
```

这一步是“反思”和“自我修正”的基础。下一步可以让 Agent 根据 Critic 的建议自动改写报告。

## 13 Revision Loop

目标：把“评审”升级成“自动改进”。流程是：

```text
初稿 -> Critic 评审 -> Reviser 根据建议改写 -> 再评审 -> 通过或达到最大轮数
```

运行：

```bash
python examples/13_revision_loop.py
```

重点观察：

- `src/reviser.py`
- `RevisionResult.reviews`
- 每轮评审如何影响下一版答案

## 14 Citation / Source Tracking

目标：理解研究 Agent 为什么必须跟踪来源。

运行：

```bash
python examples/14_source_tracking.py
```

它会把 `search_notes` 的文本结果转成结构化来源：

```text
Source(id, title, locator, snippet)
```

并生成参考来源列表：

```text
[1] agent_intro.md - agent_intro.md:1
```

## 15 Mini Research Pipeline

目标：把前面的能力串成一条最小 Deep Research 流水线。

运行：

```bash
python examples/15_mini_research_pipeline.py
```

流程：

```text
Planner -> SourceTracker -> Agent 执行 -> ReportWriter -> Critic -> Reviser -> 最终报告
```

输出保存到：

```text
data/reports/final_research_report.md
```

## 16 Artifact Workspace + State Machine

目标：让每次研究任务可复现、可审计、可调试。

运行：

```bash
python examples/16_workspace_state_machine.py
```

每次运行会创建：

```text
runs/<timestamp>-<task-slug>/
  task.txt
  state.json
  plan.json
  sources.json
  draft.md
  review.json
  final.md
  trace.json
```

状态机会记录：

```text
STARTED -> SOURCES_COLLECTED -> PLANNED -> DRAFT_WRITTEN -> REVIEWED -> REVISED -> DONE
```

这一步让 pipeline 从“脚本 demo”变成“工程任务”：即使结果不好，你也能回看每个中间产物。

## Better Evaluator

Critic 现在不只给总分，还会给 rubric：

- `correctness`：事实和推理是否正确。
- `evidence`：证据和引用是否充分。
- `clarity`：表达是否清楚。
- `completeness`：是否完整回答任务。
- `safety`：是否存在明显风险。

Reviser 会把这些低分项一起作为修改依据。

## 17 Resume / Config / Source Quality

目标：理解 pipeline 如何从 checkpoint 恢复，以及如何用配置控制运行。

运行：

```bash
python examples/17_resume_config_sources.py
```

新增概念：

- `PipelineConfig`：控制最大来源数、修订轮数、每个来源读取长度等。
- `pipeline.resume(workspace_path)`：从已有 artifact 继续，不重复已完成步骤。
- Source quality：来源现在包含 `source_type`、`credibility`、`date_accessed` 和 `url`。

这一步是工程化研究 Agent 的关键：任务可以失败、暂停、恢复，并且每个证据都有质量信息。

## 18 Web Search / Source Store / Force Rerun

目标：让 Agent 接触外部信息入口，并能更细粒度地重跑 pipeline 阶段。

运行：

```bash
python examples/18_web_search_source_store_rerun.py
```

新增能力：

- `WebSearchTool`：没有搜索 API key 时使用 mock fallback。
- `SourceStore`：把来源保存到 `data/source_store.json`，按 URL 或本地 locator 去重。
- `force_rerun`：只重跑指定阶段，例如：

```python
pipeline.resume(workspace_path, force_rerun=["review"])
```

可用阶段：

```text
sources / plan / execute / draft / review / revision
```

真实网页搜索可选配置：

```env
SEARCH_PROVIDER=brave
SEARCH_API_KEY=your_search_api_key_here
```

## 19 Plan Critic / Evidence Gate / Auto Recovery

目标：让 pipeline 不只是执行流程，而是能判断计划和证据质量，并给出自动恢复建议。

运行：

```bash
python examples/19_quality_gates_recovery.py
```

新增 artifact：

```text
plan_review.json
plan_revision.json
evidence_gate.json
recovery_policy.json
```

三个控制点：

- `PlanCritic / PlanReviser`：计划缺少搜索、报告或评审时先修计划。
- `EvidenceGate`：来源少、缺少网页来源或可信度太低时阻止盲目写报告。
- `AutoRecoveryPolicy`：根据 rubric 低分项建议重跑哪些阶段。
