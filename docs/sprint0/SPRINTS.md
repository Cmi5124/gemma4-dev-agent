# Gemma 4 Developer Agent — Delivery Roadmap v1.3

Baseline date: 2026-10-03
Planning timezone: Asia/Ho_Chi_Minh (GMT+7)
Core-build window: 2026-10-03 -> 2026-11-02 (31 calendar days including Sprint 0)
Competition mode: one integrated engineering + research program for Main Competition and Paper Track
Owner mode: solo-builder; implementation hand-written
Capacity baseline: >=4 hours/day
Engineering split: local authoring/static checks + Kaggle official harness/evaluation
Repository target: GitHub (exact repo TBD before implementation)

## Deadline convention
Every competition deadline is recorded in both official UTC and local GMT+7.

- Paper Track final submission: 2026-11-12 23:59 UTC = **2026-11-13 06:59 GMT+7**.
- Main entry deadline: 2026-11-25 23:59 UTC = **2026-11-26 06:59 GMT+7**.
- Main team-merger deadline: 2026-11-25 23:59 UTC = **2026-11-26 06:59 GMT+7**.
- Main final submission: 2026-12-02 23:59 UTC = **2026-12-03 06:59 GMT+7**.

Internal planning always uses GMT+7 and aims to freeze at least 24 hours before the official deadline.

---

## Sprint 0 — Competition Contract & Project Readiness
**Date:** 2026-10-03 -> 2026-10-04
**Mode:** PLAN_ONLY / ANALYZE_ONLY
**Status:** CONTRACT_PASS / WORKSPACE_PENDING

### Goal
Freeze the competition contract, research thesis, scope, architecture baseline, experiment design, evidence rules, risks, owner decisions, repository/readiness requirements, and implementation entry gate.

### Work items
- Verify official competition and Paper Track structure.
- Freeze UTC + GMT+7 deadlines.
- Verify fixed model and official tool surface from current public competition documentation.
- Freeze product statement, RQ, H1-H3, B0-B3 and ablations.
- Freeze graph-assisted / graph-optional architecture.
- Freeze metrics, failure taxonomy, risk register and decision log.
- Acquire and inspect current official `HARNESS_README.md` — **DONE**.
- Resolve harness schema, model, budget, context, sandbox, archive and LoRA constraints — **DONE for B0 architecture**.
- Treat `sample_submission/` as a small Sprint 1 starter/reference artifact; do not download/upload the full ~20 GB dataset for planning.
- Freeze GitHub as repository host; create/select exact repo + local worktree before implementation.

### Gate — `READY_TO_IMPLEMENT`
Contract portion is now PASS because the current official harness/package contract has been inspected directly and B0-changing limits are resolved.

`READY_TO_IMPLEMENT` is issued when:
1. GitHub repository + local worktree are created/selected and their exact identity is recorded;
2. no HIGH/CRITICAL unresolved owner decision changes B0 architecture;
3. Day-1 implementation backlog is executable.

The starter `sample_submission/` should be inspected at Sprint 1 entry, but is not a contract blocker.

---

## Sprint 1 — B0 Harness Baseline
**Date:** 2026-10-04 -> 2026-10-06
**Capacity assumption:** >=4 owner-hours/day

### Goal
Produce the smallest valid, no-LoRA, no-graph-decision-policy agent and one reproducible end-to-end smoke trajectory. Author/config work is done locally; model/harness execution is performed on Kaggle.

### Increment
- Valid root package and verified includes/config.
- Minimal evidence-first prompt/control policy.
- One end-to-end task reaching patch submission/extraction.
- Run manifest: config checksum, task ID, elapsed time, tool usage, patch and result.

### Gate — `B0_SMOKE_READY`
Package validates, one real task completes the harness path, logs are preserved, and environment failures are separated from agent failures.

---

## Sprint 2 — B1 Structured SWE Loop
**Date:** 2026-10-07 -> 2026-10-10

### Goal
Add explicit diagnose -> evidence -> edit -> narrow check -> bounded repair -> submit behavior without graph retrieval.

### Increment
- B1 frozen config/prompt.
- Failure labels attached to trajectories.
- Paired B0 vs B1 development results.
- Initial failure corpus.

### Gate — `B1_EVIDENCE_READY`
B1 is reproducible and its delta from B0 can be measured without changing the model or introducing LoRA.

---

## Sprint 3 — B2 Graph-Aware Context Selection
**Date:** 2026-10-11 -> 2026-10-15

### Goal
Test whether bounded graph/embedding assistance improves localization under comparable budgets.

### Increment
- Candidate seeding via similarity search when justified.
- Bounded neighbors/subgraph expansion.
- Non-graph fallback preserved.
- Graph-call, localization and latency telemetry.
- B1 vs B2 ablation.

### Gate — `GRAPH_VALUE_MEASURED`
Graph contribution is measured separately from workflow changes and does not become a hard runtime dependency.

---

## Sprint 4 — B3 Structured Targeted Repair
**Date:** 2026-10-16 -> 2026-10-20

### Goal
Turn execution/test failures into compact structured evidence and perform bounded targeted re-localization/repair.

### Increment
- Structured failure record.
- Bounded repair policy.
- B2 vs B3 paired comparison.
- Repair recovery metric.

### Gate — `FULL_THESIS_BASELINE_READY`
The complete graph-aware + structured-repair hypothesis has a reproducible implementation and comparison path.

---

## Sprint 5 — Holdout, Ablations & Hardening
**Date:** 2026-10-21 -> 2026-10-24

### Goal
Run controlled evaluation, fallback/boundary/security tests and freeze the first defensible result table.

### Required ablations
- A1: B1 vs B0.
- A2: B2 vs B1.
- A3: B3 vs B2.
- A4: B3 with graph disabled.
- A5: B3 with repair disabled.

### Gate — `CORE_EVIDENCE_FROZEN`
Results, failures, limitations and regression evidence are versioned; holdout remains separated from tuning.

---

## Sprint 6 — Adaptation Decision / Optional LoRA Pilot
**Date:** 2026-10-25 -> 2026-10-28

### Default decision
**NO-GO for LoRA** unless B0-B3 evidence identifies a repeatable failure class with legal/reproducible training data and a falsifiable held-out evaluation.

### If NO-GO
Use the sprint for prompt/control-policy cleanup, hardening and additional failure analysis without changing the research thesis.

### If GO
Run one small adapter pilot against one defined failure class only. No broad training campaign.

### Gate — `ADAPTATION_DECISION_FROZEN`
Written GO/NO-GO decision with evidence and rollback path.

---

## Sprint 7 — Candidate v1 & Research Evidence Freeze
**Date:** 2026-10-29 -> 2026-11-02

### Goal
Select an evidence-backed competition candidate and freeze the experimental material needed to write the paper.

### Increment
- Candidate package + checksum/manifest.
- Reproduction instructions.
- B0-B3 + ablation tables.
- Failure analysis and limitations.
- Figure/table source data.

### Gate — `CANDIDATE_V1_RESEARCH_FREEZE`
A third party following the recorded environment/config should be able to reproduce the reported experiment protocol.

---

# Competition Tail — treated as explicit Sprints

## Sprint 8 — Paper Draft & Reproduction
**Date:** 2026-11-03 -> 2026-11-08

### Goal
Re-run only essential experiments and produce the full <=3,000-word Paper Track draft.

### Increment
Title/subtitle, abstract, introduction, method, experiments, related work/citations, limitations, tables/figures and reproducibility notes.

### Gate — `PAPER_DRAFT_COMPLETE`
Every quantitative claim maps to frozen evidence; unsupported claims are removed or labeled appropriately.

---

## Sprint 9 — Paper Review, Freeze & Submission
**Date:** 2026-11-09 -> 2026-11-12 local workday
**Hard deadline:** 2026-11-13 06:59 GMT+7

### Goal
Final verification and Paper Track submission.

### Rules
- No architecture change except a blocking correctness defect.
- Final reproduction spot-check.
- Citation/word-count/verifiability review.
- Target internal submission by **2026-11-12 07:00 GMT+7 or earlier**, leaving ~24 hours contingency.

### Gate — `PAPER_SUBMITTED`
Kaggle submission state is confirmed before official deadline.

---

## Sprint 10 — Main Candidate Refinement
**Date:** 2026-11-13 -> 2026-11-30

### Goal
Improve main-entry robustness using measured evidence only.

### Allowed work
- Fix reproducible agent/harness failure modes.
- Optional sub-agent experiment only with paired evidence.
- Optional LoRA only if Sprint 6 gate was GO.
- Packaging/reproducibility checks.
- Limited leaderboard submissions; no leaderboard-only architecture thrash.

### Gate — `MAIN_RC_READY`
Release candidate has manifest/checksum, regression evidence and no unresolved package blocker.

---

## Sprint 11 — Main Final Freeze & Submission
**Date:** 2026-12-01 -> 2026-12-02 local workday
**Hard deadline:** 2026-12-03 06:59 GMT+7

### Goal
Freeze, verify and submit the final main competition artifact.

### Rules
- No feature work after final freeze.
- Re-check archive root/schema/includes.
- Re-check candidate checksum and manifest.
- Target internal submission by **2026-12-02 07:00 GMT+7 or earlier**.

### Gate — `MAIN_SUBMITTED`
Final selected submission matches a recorded candidate checksum and submission status is confirmed.

---

## Execution-environment rule
The local machine is **not** treated as a valid proxy for official Gemma 4 31B inference. Local work may perform repository editing, packaging, schema/static validation and lightweight unit checks. Claims about agent behavior, model output, harness compatibility, budgets or end-to-end success require Kaggle official harness evidence.

## Scope-control rule
A sprint may move dates by owner decision, but no sprint may silently absorb a new major capability. New model training, new sub-agent topology, new dependency, new benchmark generation, or architecture change requires an explicit Decision Log entry and impact on paper/main deadlines.
