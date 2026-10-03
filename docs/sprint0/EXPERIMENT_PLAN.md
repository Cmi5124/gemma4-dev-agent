# Experiment Plan

Date: 2026-10-03
Mode: PLAN_ONLY
Status: BASELINE_PROTOCOL_V0

## Baselines
### B0 — Minimal valid agent
Purpose: establish harness compatibility and an untuned no-graph reference.
- One root Gemma agent.
- Minimal evidence-first system prompt.
- Basic file/command/edit/status/submit tools.
- No LoRA.
- No graph tools in decision policy.
- No sub-agent.

### B1 — Structured SWE loop
Purpose: measure the value of process discipline without graph retrieval.
Adds to B0:
- Explicit diagnose -> evidence -> edit -> narrow check -> repair -> submit stages.
- Bounded reads and minimal-edit rule.
- Failure classification and budget-aware stopping.

### B2 — Graph-aware context selection
Purpose: isolate graph/retrieval value.
Adds to B1:
- Use similarity search to seed candidate symbols when useful.
- Expand only selected candidates with neighbors/subgraphs.
- Retain ordinary file/command fallback.
- Limit graph calls and returned context so retrieval cannot dominate the budget.

### B3 — Graph-aware + structured targeted repair
Purpose: test the full research thesis.
Adds to B2:
- On failed check, summarize failure as: command, exit/timeout state, failing test/error, implicated symbols/files, current hypothesis, contradiction/new evidence.
- Re-localize only around evidence changed by the failure.
- Permit a bounded repair attempt before final patch submission.

## Experimental controls
- Same base model across all variants.
- No LoRA for B0-B3.
- Same task set and deterministic task ordering where possible.
- Same or explicitly normalized time/tool/turn budgets.
- Same harness/package version.
- Freeze prompt/config checksum per run.
- Do not use hidden validation outcomes to select a patch.
- Do not tune against the final local holdout.

## Dataset split policy
Current public dataset cardinality/repository distribution is NOT_VERIFIED tonight.
After downloading the official dataset:
1. inventory task IDs and repositories;
2. define development and local holdout partitions before prompt tuning;
3. stratify by repository when feasible;
4. store the split manifest in version control;
5. never move failed holdout cases back into development without creating a new generation of the benchmark.

## Statistical comparison
Primary paired endpoint: task resolved (0/1).
- Report absolute resolved rate for each baseline.
- Report paired delta B1-B0, B2-B1, B3-B2, and B3-B0.
- Use paired bootstrap confidence intervals for resolution-rate deltas.
- Where sample size is adequate, use McNemar's exact test for paired pass/fail changes.
- Report per-repository results to expose concentration on one repository.
- Do not claim significance from leaderboard movement alone.

## Ablations
A1: B1 vs B0 — structured workflow value.
A2: B2 vs B1 — graph-aware context value.
A3: B3 vs B2 — structured repair value.
A4: B3 with graph disabled — fallback behavior.
A5: B3 with repair disabled — interaction check.

## LoRA decision gate
LoRA work may start only when:
1. B0-B3 run successfully on a meaningful dev subset;
2. a repeatable failure class is identified;
3. training data provenance is legal/reproducible;
4. expected adapter size/runtime cost fits verified harness constraints;
5. there is a clear held-out measurement capable of falsifying the hypothesis.
