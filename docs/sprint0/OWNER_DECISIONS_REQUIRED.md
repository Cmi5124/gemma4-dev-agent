# Owner Inputs Required — Sprint 0 (v1.3)

Only inputs that can materially change implementation/readiness are listed here.

## Required before Sprint 0 PASS

### O1 — Main Competition access — RESOLVED
Owner confirmed on 2026-10-03 (GMT+7) that the **Main Competition has been joined / rules accepted**.
Status: `VERIFIED_OWNER_CONFIRMATION`.

### O2 — Official harness artifacts — RESOLVED FOR SPRINT 0
Current official `HARNESS_README.md` has been uploaded and directly inspected. It is archived in this baseline.

`sample_submission/` is still useful as an exact starter/reference, but **is no longer a Sprint 0 blocker** because the harness guide itself specifies the valid archive layout, compiler schema, budgets, tool surface, security constraints and runtime limits.

Do **not** upload the full ~20 GB competition dataset. For Sprint 1, only copy/download the small `sample_submission/` text/config files if convenient.

### O3 — Implementation repository/workspace — PARTIALLY RESOLVED
Owner decision: implementation will live in a **GitHub repository**, but the repository has not been created yet.
Remaining before implementation edit: create/select the repository and record exact URL/local path + default branch.
Status: `DECISION_FROZEN / WORKSPACE_TBD`.

## Useful but not blocking Sprint 0 planning

### O4 — Daily time budget — RESOLVED
Owner commits **at least 4 hours/day** during the core build window.
Planning consequence: preserve the 30-day core schedule; cap WIP and prioritize B0-B3 + reproducible evidence before optional LoRA/sub-agent work.

### O5 — Execution preference — RESOLVED
Owner chooses **local machine for hand-written authoring/static checks + Kaggle for official harness/evaluation**.
Reason: local machine cannot practically host the required Gemma 4 31B competition model.
Status: `FROZEN`.
