# Public Dataset Baseline

Date: 2026-10-03
Source class: owner-provided transcription of the Kaggle Data description; use the actual Kaggle dataset/harness for execution evidence.

## Public development corpus
- 129 public Python software-engineering tasks in `tasks.jsonl`.
- Repositories represented include FastAPI, Rich, Requests and HTTPX.
- Public records include `problem_statement`, optional hints, reference `patch`, and verifying `test_patch`.
- Hidden scoring data removes solution patches from the agent-visible task data.

## Large assets that stay outside project chat/SSOT
- `snapshots/`: frozen Git worktrees.
- `graphs/`: AST/call/dependency graphs.
- `embeddings/`: 256-dimensional node vectors.
- `wheels/`: offline Python dependency wheels.
- sandbox Docker/build assets.

These assets are intentionally **not uploaded into this project baseline**. The project stores only documentation/configuration needed to define the agent; execution datasets remain on Kaggle or the owner local disk.

## Evaluation shape
- Agent receives a real issue/feature description against a frozen repository snapshot.
- Graph/embedding tools are optional aids for navigation/localization.
- Patch verification is execution-based in a clean second sandbox.
- Competition metric is task resolution rate.
