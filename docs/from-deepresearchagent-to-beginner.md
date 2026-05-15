# 从 DeepResearchAgent 到 Beginner Agent Lab

这个迷你项目不是替代 DeepResearchAgent，而是把它的核心概念拆成初学者能一次看懂的小版本。

| DeepResearchAgent | Beginner Agent Lab | 学习重点 |
| --- | --- | --- |
| `src/model/manager.py` | `src/llm.py` | 统一模型调用入口 |
| `src/message/` | `src/messages.py` | 消息角色和上下文 |
| `src/prompt/` | `src/prompts.py` | Prompt 组织方式 |
| `src/tool/` | `src/tools.py` | 工具协议和工具执行 |
| `src/memory/` | `src/memory.py` | 会话记忆 |
| `src/tracer/` | `src/tracer.py` | 执行轨迹和调试 |
| `src/agent/tool_calling_agent.py` | `src/agent.py` | 思考、行动、观察的循环 |
| 原生工具协议 | `src/native_agent.py` | OpenAI-compatible tool calling |
| `src/agent/planning_agent.py` | `src/planner.py` | 先规划，再执行 |
| 报告类工具/工作流 | `src/report.py` | 结构化 Markdown 交付物 |
| 评估/反思模块 | `src/critic.py` | 答案质量评审 |
| 自我修订循环 | `src/reviser.py` | 根据评审意见改进 |
| 来源与证据 | `src/sources.py` | 来源跟踪和引用 |
| Deep Research 工作流 | `src/research_pipeline.py` | 端到端研究流水线 |
| 运行产物/状态 | `src/workspace.py` | artifact 工作区和状态机 |
| 配置驱动 | `src/pipeline_config.py` | pipeline 参数配置 |
| Web 搜索入口 | `WebSearchTool` | 外部信息工具，支持 mock fallback |
| 来源库 | `src/source_store.py` | 来源去重和复用 |
| 质量门 | `src/plan_quality.py`, `src/evidence_gate.py`, `src/recovery.py` | 计划评审、证据门、自动恢复 |
| `examples/run_*.py` | `examples/01_*.py` 到 `06_*.py` | 从小例子逐步走通 |

## 被刻意省略的复杂度

- 多模型 provider 和 fallback。
- 注册中心、版本管理、资源协议层。
- 浏览器、移动端、交易环境等复杂环境。
- 自进化优化器和训练式改进。
- 异步并发和跨组件生命周期管理。

这些能力都很有价值，但它们适合在理解最小 Agent 闭环之后再学习。

## 如何继续扩展

已经完成的扩展：

1. `src/tracer.py`：记录每一步 Action 和 Observation。
2. `search_notes`：在本地资料中搜索关键词。
3. JSON 工具调用协议：用 `{"type": "action", ...}` 替代脆弱的纯文本格式。
4. `src/native_agent.py`：演示原生 tool calling 和 `tool_call_id`。
5. `src/memory.py`：加入短期消息、长期事实和摘要。
6. `src/planner.py`：演示 Planner + Executor。
7. `Memory.summarize()`：自动压缩旧对话。
8. `src/report.py`：生成结构化 Markdown 报告。
9. `src/critic.py`：评审答案和报告质量。
10. `src/reviser.py`：根据评审意见自动改写。
11. `src/sources.py`：把检索结果变成可引用来源。
12. `src/research_pipeline.py`：串联规划、研究、报告、评审和修订。
13. `src/workspace.py`：为每次任务保存独立 artifact 和状态。
14. `Critic` rubric：按 correctness/evidence/clarity/completeness/safety 分项评估。
15. `pipeline.resume()`：从已有 workspace 继续运行。
16. `PipelineConfig`：用配置控制来源数、修订轮数和材料长度。
17. Source quality：来源包含类型、可信度、访问日期和 URL。
18. `WebSearchTool`：接入外部网页搜索入口，无 key 时 mock fallback。
19. `SourceStore`：跨运行复用来源，避免重复收集。
20. `force_rerun`：按阶段重跑 sources/plan/execute/draft/review/revision。
21. `PlanCritic / PlanReviser`：计划执行前先过审。
22. `EvidenceGate`：报告写作前检查证据数量和质量。
23. `AutoRecoveryPolicy`：根据 rubric 建议重跑阶段。

下一步可以继续做：

1. 让 AutoRecoveryPolicy 自动执行重跑，而不只是写建议。
2. 给 Pipeline 增加失败恢复和异常捕获。
3. 把模块拆成 PlannerAgent/ResearcherAgent/WriterAgent/CriticAgent/ReviserAgent。
4. 再回到 DeepResearchAgent，看它如何把这些简单概念工程化。
