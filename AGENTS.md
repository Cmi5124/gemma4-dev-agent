# Repository Instructions

## Project and phase

This repository is for the Gemma 4 Developer Agent Competition. The Sprint 0 contract gate passed. Repository bootstrap is being completed. Sprint 1 / B0 begins only after workspace verification.

## Hard rules

- Require evidence before making claims. Never hallucinate APIs, files, dependencies, functions, or harness behavior.
- Read relevant files before changing them; preserve existing behavior and make the smallest scoped diff.
- Do not refactor outside the requested scope or add a dependency without explicit owner approval.
- Never put secrets in the repository. Do not commit datasets or competition binary artifacts.
- The competition agent must not depend on external AI/model APIs.
- Never weaken tests or modify protected tests to obtain a pass.
- Do not claim a test passed unless it was actually run and there is evidence.
- Do not claim official Gemma 4 behavior from local approximations. The official Kaggle harness is authoritative for competition runtime behavior.

## Implementation boundary

- Do not implement B1, B2, or B3 before B0 evidence exists.
- Measure graph-aware functionality against a non-graph baseline.
- LoRA and multi-agent complexity are evidence-gated.

## Git rules

- Inspect the worktree before edits and never overwrite user changes.
- Do not reset, clean, rebase, or force-push unless specifically authorized.
- Keep future commits scoped.

## Test reasoning

For future implementation, consider normal input, boundary input, invalid input, environment/dependency failure, and security/permission cases where applicable.

## Evidence labels

Use only: VERIFIED, INFERRED, ASSUMED, NOT_VERIFIED. Never present an inference or assumption as a fact.
