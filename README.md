# Beginner Agent Lab

一个面向初学者的 LLM Agent 迷你项目。它参考 DeepResearchAgent 的核心思想，但只保留从 0 到 1 必须理解的主线：模型调用、Prompt、工具调用、记忆和 Agent 循环。

## Project Demo

统一入口：

```bash
python -m src.app "写一份面向初学者的 LLM Agent 核心架构报告" --query "LLM Agent" --web
```

离线 mock 演示：

```bash
python -m src.app "写一份 Agent 报告" --query "Agent" --mock
```

输出会包含 `final_score`、`sources`、`revision_rounds`、`workspace` 和 `report`。

可展示文档：

- [PROJECT_CASE_STUDY.md](PROJECT_CASE_STUDY.md)
- [docs/architecture.md](docs/architecture.md)
- [docs/interview_qa.md](docs/interview_qa.md)

Benchmark：

```bash
python examples/20_run_benchmark.py
```

## Quick Start

```bash
cd beginner-agent-lab
pip install -r requirements.txt
python examples/01_chat.py
python examples/06_mini_research_agent.py
```

教学示例默认调用真实模型，请先配置 `.env`。不想调用真实模型时，可以使用 CLI 的 `--mock` 模式。

## 使用真实 OpenAI 模型

复制环境变量模板：

```bash
copy .env.example .env
```

填入：

```env
OPENAI_API_KEY=你的 API key
OPENAI_MODEL=gpt-4o-mini
# DeepSeek 这类 OpenAI-compatible 服务可配置：
# OPENAI_BASE_URL=https://api.deepseek.com
```

运行 CLI：

```bash
python -m src.cli "帮我研究一下什么是 LLM Agent"
```

离线 Mock 模式：

```bash
python -m src.cli "帮我研究一下什么是 LLM Agent" --mock
```

CLI 默认会写出 trace 文件：

```text
data/traces/latest.json
```

Trace 里会记录每一步的模型输出、工具调用、工具参数、工具观察结果和最终答案。调试 Agent 时，先看 trace。

## Project Structure

```text
beginner-agent-lab/
  src/
    llm.py       # OpenAI 与 Mock 模型
    messages.py  # 消息结构
    prompts.py   # Prompt 模板
    tools.py     # calculator / search_notes / file_read / todo
    memory.py    # JSON 记忆
    tracer.py    # Agent 执行轨迹
    agent.py     # ReAct Agent 循环
    native_agent.py # OpenAI-compatible 原生 tool calling
    planner.py   # Planner + Executor
    report.py    # Markdown 报告生成
    critic.py    # 答案/报告评审
    reviser.py   # 根据评审意见自动修订
    sources.py   # 来源跟踪与引用
    research_pipeline.py # 最小研究流水线
    workspace.py # 每次运行的 artifact 工作区和状态机
    app.py       # 统一项目入口
    cli.py       # 命令行入口
  examples/      # 从浅到深的可运行示例
  tests/         # 单元测试和集成测试
  data/notes/    # 本地研究资料
```

## Run Tests

```bash
pytest
```

## 结构化工具调用

Agent 现在优先要求模型输出 JSON：

```json
{"type": "action", "name": "calculator", "args": {"expression": "21 * 2"}}
```

最终答案也用 JSON：

```json
{"type": "final", "answer": "21 * 2 = 42"}
```

旧的 `Action:` / `Action Input:` / `Final Answer:` 文本格式仍然兼容，方便对照学习。

## 第二阶段示例

```bash
python examples/07_native_tool_calling.py
python examples/08_long_short_memory.py
python examples/09_planner_executor.py
```

- `07_native_tool_calling.py`：使用 OpenAI-compatible 原生 tool calling。
- `08_long_short_memory.py`：演示短期消息、长期事实和摘要记忆。
- `09_planner_executor.py`：先规划，再交给执行 Agent 调工具完成任务。

## 第三阶段示例

```bash
python examples/10_auto_summary_memory.py
python examples/11_report_writer.py
python examples/12_evaluator_critic.py
```

- `10_auto_summary_memory.py`：用模型自动摘要旧对话，只保留最近消息。
- `11_report_writer.py`：把材料写成结构化 Markdown 报告。
- `12_evaluator_critic.py`：评审答案质量，输出分数、问题和建议。

## 第四阶段示例

```bash
python examples/13_revision_loop.py
python examples/14_source_tracking.py
python examples/15_mini_research_pipeline.py
```

- `13_revision_loop.py`：初稿 -> Critic 评审 -> Reviser 修改 -> 再评审。
- `14_source_tracking.py`：把本地检索结果转成可引用来源。
- `15_mini_research_pipeline.py`：Planner、资料、报告、评审、修订串成完整流水线。

## 第五阶段示例

```bash
python examples/16_workspace_state_machine.py
python examples/17_resume_config_sources.py
python examples/18_web_search_source_store_rerun.py
python examples/19_quality_gates_recovery.py
```

- `16_workspace_state_machine.py`：每次 pipeline 运行创建独立 `runs/...` 工作区，保存 `plan.json`、`sources.json`、`draft.md`、`review.json`、`final.md`、`trace.json` 和 `state.json`。
- `17_resume_config_sources.py`：演示 pipeline config、source quality，以及从已有 workspace 恢复运行。
- `18_web_search_source_store_rerun.py`：演示 web search mock fallback、source store 去重复用，以及 `force_rerun` 按阶段重跑。
- `19_quality_gates_recovery.py`：演示 Plan Critic、Evidence Gate 和 Auto Recovery Policy。

Pipeline 状态顺序：

```text
STARTED -> SOURCES_COLLECTED -> PLANNED -> DRAFT_WRITTEN -> REVIEWED -> REVISED -> DONE
```

Critic 现在也包含 rubric：

```text
correctness / evidence / clarity / completeness / safety
```

## Web Search 配置

默认不需要搜索 API key，`WebSearchTool` 会返回 mock web results，方便学习流程。

如果要接 Brave Search：

```env
SEARCH_PROVIDER=brave
SEARCH_API_KEY=your_search_api_key_here
```

Pipeline 可用 `PipelineConfig(use_web_search=True)` 开启网页来源，并把来源写入 `data/source_store.json`。

## 质量门和自动恢复

Pipeline 现在有三个质量控制点：

- `PlanCritic / PlanReviser`：计划太弱时先修计划。
- `EvidenceGate`：来源不足、缺少网页来源或来源质量太低时写入提示。
- `AutoRecoveryPolicy`：根据 review rubric 建议重跑 `sources / plan / draft / review / revision` 等阶段。
