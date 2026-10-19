# Gemma 4 Developer Agent

Project for the Google / Kaggle Gemma 4 Developer Agent Competition.

## Status

Roadmap v2.0 is adopted for execution. R2-S1 model inference, R2-S2 trusted Gemma tool loop and R2-S3 trusted Gemma E2E patch verification passed. R2-S4's trusted CPU two-container Docker fixture passed; `STABLE_BASELINE_READY` remains NO pending the residual infrastructure risk disposition. Hidden scorer compatibility and genuine Gemma policy-denial recovery remain NOT_VERIFIED. Frozen baselines and historical evidence are preserved locally. See the [R2-S4 gate review](docs/r2-s4/GATE_REVIEW.md) for scope and remaining conditions.

## Research direction

Graph-aware context selection with structured execution-feedback repair.

Experimental progression: **B0 → B1 → B2 → B3**.

## Workflow

Author locally; use Kaggle for the official Gemma 4 runtime and evaluation. The approximately 20 GB competition dataset is intentionally excluded from Git.

## Planning documents

See the [five-phase roadmap](docs/planning/GEMMA4_ROADMAP_V2_0_FUNCTIONAL_FIRST_2026-10-15.md), [Git checkpoint policy](docs/governance/GIT_CHECKPOINT_POLICY.md) and [`docs/sprint0/`](docs/sprint0/) for the unchanged imported baseline.
