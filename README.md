# Gemma 4 Developer Agent

Project for the Google / Kaggle Gemma 4 Developer Agent Competition.

## Status

Roadmap v2.0 is adopted for execution. R2-S1 model inference, R2-S2 trusted Gemma tool loop and R2-S3 trusted Gemma E2E patch verification passed. R2-S4 is DONE for the accepted trusted baseline: `STABLE_BASELINE_READY = YES`, after regression/E2E evidence review and the owner's bounded carry-forward of the unresolved P1 Docker availability risk. Hidden scorer compatibility and genuine Gemma policy-denial recovery remain NOT_VERIFIED. R2-S5 entry is ready but NOT_STARTED. Frozen baselines and historical evidence are preserved locally. See the [R2-S4 gate review](docs/r2-s4/GATE_REVIEW.md) and [mandatory risk conditions](docs/r2-s4/OWNER_RISK_DISPOSITION.md).

## Research direction

Graph-aware context selection with structured execution-feedback repair.

Experimental progression: **B0 → B1 → B2 → B3**.

## Workflow

Author locally; use Kaggle for the official Gemma 4 runtime and evaluation. The approximately 20 GB competition dataset is intentionally excluded from Git.

## Planning documents

See the [five-phase roadmap](docs/planning/GEMMA4_ROADMAP_V2_0_FUNCTIONAL_FIRST_2026-10-15.md), [Git checkpoint policy](docs/governance/GIT_CHECKPOINT_POLICY.md) and [`docs/sprint0/`](docs/sprint0/) for the unchanged imported baseline.

## Agent_v0.13 version record

The [Agent_v0.13 version metadata](docs/versions/Agent_v0.13/README.md) records the canonical local freeze and the Owner screenshot public score of 0.13. `SCORE_PROVENANCE=OWNER_SCREENSHOT` and `ARTIFACT_MAPPING=NOT_VERIFIED`. Independent review verdicts remain `NOT_VERIFIED` and `RELEASE_READY=NO`.
