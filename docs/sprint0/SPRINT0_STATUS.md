# Sprint 0 Status — Competition Contract & Project Readiness

Date: 2026-10-03 (GMT+7)
Status: CONTRACT_VERIFIED / WORKSPACE_PENDING
Mode: PLAN_ONLY / ANALYZE_ONLY

## Completed / VERIFIED
- S0-01: Main Competition and Paper Track identified as separate official Kaggle tracks.
- S0-02: Paper deadline reconciled to 2026-11-12 23:59 UTC = 2026-11-13 06:59 GMT+7.
- S0-03: Fixed base model requirement identified: `gemma-4-31b-it-qat-w4a16-ct`.
- S0-04: Public official tool surface identified, including the three graph/embedding tools.
- S0-05: Product statement and research question frozen for Sprint 0.
- S0-06: H1-H3 and B0-B3 experiment ladder frozen.
- S0-07: Architecture baseline frozen as graph-assisted but graph-optional.
- S0-08: Metrics, failure taxonomy, risks and initial Decision Log exist.
- S0-09: Roadmap revised to use GMT+7 planning and explicit paper/main submission sprints.

## Open / NOT_VERIFIED
- S0-10: RESOLVED — current official `HARNESS_README.md` directly inspected and archived with this baseline.
- S0-11: PARTIAL — exact starter `sample_submission/` files have not yet been copied into the project, but the authoritative harness document fully specifies the valid submission schema and starter budget values. Sample files are now a Sprint 1 convenience/reference item, not a Sprint 0 architecture blocker.
- S0-12: RESOLVED — harness numerical limits, model/runtime, archive, LoRA, tool, context and sandbox rules are directly verified from the current official harness guide.
- S0-13: RESOLVED — owner confirmed Main Competition joined / rules accepted.
- S0-14: PARTIAL — GitHub is frozen as repository host; exact repository URL/local path is still TBD until repository creation.

## Blocker assessment
- Competition contract/research/architecture: **PASS**.
- Writing competition implementation: **BLOCKED only by exact GitHub repository/local worktree creation**.
- `sample_submission/` no longer blocks contract freeze because the current official harness guide specifies the compiler schema, limits, budgets and lifecycle directly; copying the starter files remains the first Sprint 1 reference task.

## Sprint 0 exit decision
Contract gate: `PASS`.
Implementation-readiness state: `WORKSPACE_PENDING`.
Target after the GitHub repo/worktree is created and recorded: `READY_TO_IMPLEMENT`.

## Owner constraints resolved on 2026-10-03
- Main Competition joined/rules accepted.
- Repository host: GitHub (repo not created yet).
- Capacity: >=4 hours/day.
- Workflow: local hand-written authoring/static checks; Kaggle official harness/evaluation.
- Local 31B inference is not assumed.


## Direct harness facts frozen on 2026-10-03
- Submission is declarative YAML; arbitrary Python entrypoints are not accepted.
- Exactly one root agent config is required at archive root.
- Required competition model: `gemma-4-31b-it-qat-w4a16-ct`.
- Evaluation host: 4 x NVIDIA L4 (24 GiB each), tensor parallel 4, model context ceiling 32,768 tokens.
- Task sandboxes: offline, 4 GiB RAM, 2 vCPU, `/workspace`.
- Total unpacked submission size: < 3 GiB.
- 9 built-in tools; `submit_patch` and `get_status` do not consume tool-call budget.
- Harness defaults: 60 min session, 100 tool calls in inference, 500 turns, 300 s command timeout; starter sample uses 1 min / 10 tool calls / 50 turns.
- Context compaction: interval 5, overlap 2, threshold 14,336 tokens, retention 5.
- Phase 2 resets test/config tampering and scores only when hermetic pytest exits 0 with valid required JUnit passes.
