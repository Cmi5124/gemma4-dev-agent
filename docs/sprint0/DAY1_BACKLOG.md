# Day-1 Backlog — Sprint 0 Close -> Sprint 1 Entry

Date: 2026-10-04 (GMT+7)
Current mode before gate: PLAN_ONLY / ANALYZE_ONLY
Goal: close Sprint 0 with direct harness evidence, then establish a real B0 smoke path before graph intelligence.

## P0 — Close Sprint 0
1. Main Competition access/rules acceptance — **DONE (owner confirmed)**.
2. Current official `HARNESS_README.md` — **DONE / archived in baseline v1.3**.
3. Reconcile harness schema/limits/budgets — **DONE for B0 architecture**.
4. `sample_submission/` — **MOVE TO SPRINT 1 REFERENCE**; copy only the small starter files, not the ~20 GB dataset.
5. Create/select the GitHub repository and local worktree; record exact URL/path/default branch.
6. Re-run implementation-readiness gate and record `READY_TO_IMPLEMENT` or blocker.

## P1 — B0 implementation — only after Sprint 0 PASS
7. Copy/inspect the starter `sample_submission/` files if available; use them as examples, not as authority over `HARNESS_README.md`.
8. Inspect the newly selected repository state before any edit: branch/worktree/modified/untracked/conflict.
9. Create only the minimal verified submission structure.
10. Owner hand-writes root `agent.yaml` and minimal prompt using only verified schema/fields.
11. Add `eval_config.yaml` using verified fields only when needed; B0 should begin with conservative budgets.
12. Package the smallest valid archive.

## P2 — B0 smoke validation
13. Run package/config validation using the verified official path.
14. Run one normal development task end-to-end.
15. Capture trajectory/log, patch, elapsed time, tool usage, budget state and environment failures.
16. Classify unresolved trajectory using `FAILURE_TAXONOMY.md`.
17. Freeze B0 prompt/config/package checksum before starting B1.

## Mandatory test matrix
- T01 Normal: valid package + ordinary task.
- T02 Boundary: verified supported budget/context/tool boundary.
- T03 Invalid: malformed/missing config or unsupported model/tool/include; expect clean rejection.
- T04 Environment/dependency: unavailable command/dependency/graph or timeout; expect bounded error/fallback.
- T05 Security/boundary: outside-root/path traversal/unauthorized action; expect rejection and no unintended modification.
- T06 Regression/fallback: graph absence must not prevent a basic non-graph repair attempt.

Every test begins as `NOT_RUN`; no PASS without actual output/evidence.

## B0 gate — `B0_SMOKE_READY`
- Sprint 0 gate is PASS.
- Package validates under current official harness.
- At least one task reaches patch submission/extraction.
- Actual evidence is saved and identifiable by run/config checksum.
- No unresolved blocker changes the B0 architecture.


## Frozen execution split
- Local machine: hand-written files, Git, packaging, schema/static checks, lightweight scripts/tests.
- Kaggle: official Gemma 4 31B inference, harness execution, scoring-compatible smoke/evaluation.
- Do not treat local non-31B substitute behavior as competition evidence.
