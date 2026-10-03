# Product Scope — Gemma 4 Repository Repair Agent

Date: 2026-10-03
Mode: PLAN_ONLY
Status: FROZEN_FOR_SPRINT_1 unless new official evidence invalidates a constraint

## Product statement
Build one reproducible Gemma 4 software-engineering agent that can diagnose repository issues, select compact evidence, patch code, execute checks, interpret failure evidence, and attempt targeted repair under the competition harness budget.

## Research question
Under a fixed Gemma 4 base model and comparable execution budget, does graph-aware context selection combined with structured execution-feedback repair improve repository patch success relative to simpler agent baselines?

## Hypotheses
- H1 — Graph-aware localization: graph/embedding-assisted context selection improves relevant-code localization efficiency and resolved-task rate versus a non-graph workflow.
- H2 — Structured repair: converting failed commands/tests into a compact failure record and performing a targeted second diagnosis improves recovery rate after an unsuccessful first patch/check.
- H3 — Combined effect: graph-aware selection + structured repair provides a measurable gain over either mechanism alone under matched budgets.

## In scope
- Official fixed Gemma 4 base model.
- Single root coding agent first; sub-agent only when evidence shows benefit.
- Repository navigation through official file/command tools.
- Optional official graph/embedding tools.
- Context-budget policy: compact reads, evidence prioritization, bounded expansion.
- Issue -> hypothesis -> evidence -> patch -> check -> repair -> submit loop.
- Reproducible configuration and prompt versioning.
- Local development evaluation, holdout evaluation, ablations, failure corpus.
- Optional LoRA pilot only after no-adapter baselines expose a repeatable failure class.
- One evidence stream feeding both main competition and paper track.

## Explicit non-goals for v0 / first 30 days
- GUI, dashboard, IDE extension, SaaS, multi-user system.
- External LLM or proprietary inference API.
- General-purpose multi-model router.
- Distributed microservices.
- Long-term user memory.
- Autonomous Internet browsing inside the competition runtime.
- RL or fine-tuning before baseline/failure evidence exists.
- Large third-party framework added only for orchestration convenience.
- Graph dependency with no fallback path.

## Product invariant
The agent must remain capable of producing a valid repair attempt when graph/embedding tools are unavailable, empty, or unhelpful.


## Operational execution baseline
- Authoring and repository work: local machine.
- Official agent/model execution and competition-compatible evaluation: Kaggle.
- Minimum owner capacity assumption: 4 hours/day during the core build window.
- GitHub is the planned source repository; creation is a Sprint 0 close task.
