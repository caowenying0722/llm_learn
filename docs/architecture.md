# Architecture

## High-Level Flow

```mermaid
flowchart TD
    User[User Task] --> App[src/app.py]
    App --> Pipeline[MiniResearchPipeline]
    Pipeline --> Planner[PlannerExecutor]
    Planner --> PlanCritic[PlanCritic]
    PlanCritic --> PlanReviser[PlanReviser]
    PlanReviser --> Sources[SourceTracker]
    Sources --> Local[search_notes]
    Sources --> Web[web_search / Firecrawl]
    Sources --> Store[SourceStore]
    Store --> Evidence[EvidenceGate]
    Evidence --> Writer[ReportWriter]
    Writer --> Critic[Critic Rubric Review]
    Critic --> Recovery[AutoRecoveryPolicy]
    Critic --> Reviser[Reviser]
    Reviser --> Workspace[ArtifactWorkspace]
    Workspace --> Final[final.md]
```

## Artifact Workspace

```text
runs/<timestamp>-<task-slug>/
  task.txt
  input.json
  config.json
  state.json
  plan.json
  plan_review.json
  sources.json
  evidence_gate.json
  planner_answer.txt
  draft.md
  review.json
  recovery_policy.json
  final.md
  trace.json
```

## State Machine

```mermaid
stateDiagram-v2
    [*] --> STARTED
    STARTED --> SOURCES_COLLECTED
    SOURCES_COLLECTED --> PLANNED
    PLANNED --> DRAFT_WRITTEN
    DRAFT_WRITTEN --> REVIEWED
    REVIEWED --> REVISED
    REVISED --> DONE
```

## Quality Control

```mermaid
flowchart LR
    Plan[Plan] --> PC[PlanCritic]
    PC -->|weak| PR[PlanReviser]
    PC -->|pass| Sources[Sources]
    Sources --> EG[EvidenceGate]
    EG --> Draft[Draft Report]
    Draft --> CR[Critic]
    CR --> RP[AutoRecoveryPolicy]
    CR --> RV[Reviser]
```
