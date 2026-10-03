# Architecture Baseline

Date: 2026-10-03
Mode: PLAN_ONLY
Status: BASELINE_V1_HARNESS_VERIFIED

## Root flow
Issue
  -> Root Agent / Control Policy
  -> Initial Repository Evidence
  -> Context Selector
       -> File/command evidence
       -> Optional graph neighbors / similarity / subgraph
  -> Diagnosis + Patch Plan
  -> Minimal Edit
  -> Check / Test
  -> Structured Failure Evidence (when check fails)
  -> Targeted Re-localization / Repair
  -> Patch Sanity Check
  -> `submit_patch`

## Harness mapping
- Root Agent: `agent.yaml`.
- System/control policy: prompt included from `prompts/system.md`.
- Sampling/runtime generation config: optional `configs/*.yaml`.
- Context acquisition: `read_file`, `run_command`.
- Graph-aware acquisition: `get_code_neighbors`, `search_similar_code`, `get_code_subgraph`.
- Mutation: `edit_file`, `write_file` only when justified.
- Budget awareness: `get_status`.
- Final output: `submit_patch`.
- Reusable procedures: optional `skills/<name>/SKILL.md` after baseline.
- Sub-agent: deferred until evidence demonstrates a net gain after cost/latency.

## Architectural principles
1. Evidence before edit.
2. Bounded context before broad context.
3. Graph-assisted, not graph-dependent.
4. Minimal patch before rewrite.
5. Execute the narrowest meaningful check first.
6. Failed execution becomes structured evidence, not an invitation to restart from scratch.
7. Global/per-task budget is a first-class algorithmic constraint.
8. No external network or LLM dependency in the agent runtime.
9. Every experimental change is isolated behind a baseline ID and config version.
10. A patch is the product; a natural-language claim of success is not evidence.

## Deferred architecture decisions
- Separate analyzer sub-agent.
- Skill scripts for AST/symbol extraction.
- LoRA routing per agent/sub-agent.
- Learned reranker/context selector.
- Multi-sample patch generation.

These remain deferred until baseline traces show a concrete failure mode they solve.


## Harness-derived architectural constraints (verified)
1. Root implementation surface is declarative YAML/prompts/configs/skills/adapters; do not design around an executable `agent.py`.
2. Keep exactly one root agent config at archive root.
3. The root/sub-agent tree must use the single competition base model; specialization, if later justified, uses prompt/skill/LoRA rather than a second base model.
4. Context selection must respect a 32,768-token total model window and harness compaction behavior.
5. Tool strategy must treat `get_status` and `submit_patch` as free tool calls; all exploration/edit/graph calls are budgeted.
6. Scratch reproduction files should live under `/tmp`, not `/workspace`, to avoid accidental inclusion in the patch.
7. Never modify test files or harness test configs as a solution strategy: Phase 2 resets protected tests/configs.
8. Resource-aware verification is required because each task sandbox is limited to 4 GiB RAM / 2 vCPU and is fully offline.
