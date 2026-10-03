# Decision Log

Date: 2026-10-03

| ID | Decision | Status | Rationale |
|---|---|---|---|
| D001 | Build one integrated agent/research program for main competition + paper track | FROZEN | Same experiments can provide both competitive artifact and research evidence |
| D002 | Use only official `gemma-4-31b-it-qat-w4a16-ct` in agent/sub-agents | FROZEN | Competition requirement |
| D003 | B0-B3 use no LoRA | FROZEN_FOR_BASELINES | Isolates agent/context/repair effects before training |
| D004 | Start with one root agent; sub-agent is deferred | FROZEN_FOR_B0-B3 | Avoid unmeasured complexity/cost |
| D005 | Graph is optional assistance, never a hard dependency | FROZEN | Robustness to absent/noisy graph resources |
| D006 | Primary thesis = graph-aware context selection + structured execution-feedback repair | FROZEN_FOR_SPRINT_0 | Directly testable with official graph tools and patch objective |
| D007 | No external LLM/API dependency in runtime | OWNER_CONSTRAINT | Local/offline-first and project rule |
| D008 | Competition implementation is hand-written | OWNER_CONSTRAINT | User's development rule |
| D009 | No leaderboard-driven architectural change without local hypothesis/evidence | FROZEN | Reduces hidden-test overfit |
| D010 | Do not freeze numeric success thresholds before B0 measurement | FROZEN | Avoid fabricated targets |
| D011 | `HARNESS_README.md` overrides generic ADK assumptions | FROZEN | Competition-specific compiler/runtime governs validity |
| D012 | LoRA begins only after a repeatable failure mode and held-out evaluation plan exist | FROZEN | Prevents premature training |
| D013 | Project planning timezone is Asia/Ho_Chi_Minh (GMT+7); every official deadline is stored with UTC + local conversion | FROZEN | Prevent deadline ambiguity |
| D014 | Paper drafting/submission and main finalization are explicit Sprints 8-11, not an untracked “tail” | FROZEN | Requirements/report/submission work are first-class deliverables |
| D015 | Internal submission target is at least ~24h before official Paper/Main deadlines | FROZEN | Preserve contingency for Kaggle/runtime/package issues |
| D016 | Sprint 0 does not PASS using third-party reconstructions of `HARNESS_README.md`; direct current official artifact or actual harness evidence is required | FROZEN | Prevent stale/unofficial limits from becoming implementation facts |


## D-010 — Execution split
**Decision:** Local hand-written authoring/static checks + Kaggle official harness/model execution.
**Reason:** required Gemma 4 31B competition model is not practical on the owner local machine; only official-harness runs count as model/runtime evidence.
**Status:** FROZEN.

## D-011 — Repository host
**Decision:** GitHub repository.
**Open detail:** exact repository name/URL/default branch/local worktree will be frozen immediately before implementation begins.
**Status:** HOST_FROZEN / IDENTITY_TBD.

## D-012 — Capacity baseline
**Decision:** plan core work against >=4 owner-hours/day; optional LoRA/sub-agent work remains sacrificial scope.
**Status:** FROZEN.

| D017 | Current official `HARNESS_README.md` is now the frozen implementation contract for B0; full competition dataset upload is unnecessary | FROZEN | Direct official artifact is present and specifies schema/runtime/limits |
| D018 | `sample_submission/` is a Sprint 1 reference, not a Sprint 0 blocker | FROZEN | Harness guide fully specifies valid schema; starter files help examples but do not change architecture |
| D019 | Do not copy/upload the ~20 GB dataset into ChatGPT/SSOT | FROZEN | Only small configs/docs are needed for planning; task data remains on Kaggle/local storage |
