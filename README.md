# Gemma 4 Developer Agent (`gemma4-dev-agent`)

Open-source declarative ADK agent configurations, deterministic packaging & verification tooling, contract tests, and empirical closeout records from **Google - The Gemma 4 Developer Agent Competition** on Kaggle (`2026-10-03` – `2026-12-02`).

## Highlights

- **Base model:** `gemma-4-31b-it-qat-w4a16-ct` (offline sandbox, declarative YAML via `adk-submission`, zero external model APIs).
- **Official submissions:** `20` submissions (`0` schema or compiler errors across all uploads).
- **Verified Personal Best (Public LB):** **`0.18`** — [`Agent_v0.21A`](experiments/gemma4-v0.21a/) (1-Agent Pure-6, `temperature: 0.2`, `top_p: 0.95`, `thinking_budget: 4096`, `include_thoughts: true`, `30` tool calls / `15` min).
- **Final submission:** [`Agent_v0.30-Pure6-Final`](experiments/gemma4-v0.30-pure6-final/) (anchored to `Agent_v0.21A` with Stale-Read discipline, pruned `tests/`/`docs_src/` localization guidance, `set -o pipefail;` verification exit-code preservation, and language-agnostic fallback).
- **Closeout ledger & empirical findings:** See [`docs/PROJECT_CLOSEOUT_2026-12-02.md`](docs/PROJECT_CLOSEOUT_2026-12-02.md).

## Key Verified Empirical Findings

1. **1-Agent Pure-6 consistently outperformed Graph & Multi-Agent architectures:** All four `0.17–0.18` runs (`C1`, `C5`, `Agent_v0.23-Pure6`, `Agent_v0.21A`) used a single Pure-6 agent (`run_command`, `read_file`, `edit_file`, `write_file`, `get_status`, `submit_patch`) with `thinking_budget: 4096` and `include_thoughts: true`, while every graph-enabled or multi-agent variant scored `<= 0.13` or hit Kaggle's 12-hour global timeout.
2. **Preserving `include_thoughts: true` is critical for Gemma 4 31B:** Setting `include_thoughts: false` (`Agent_v0.28-Pure6-FastClean`) degraded multi-turn reasoning continuity and triggered a 12-hour runtime timeout; restoring `include_thoughts: true` eliminated the timeout immediately.
3. **Sandbox pipeline exit-code trap (`set -o pipefail;`):** `swegemma` invokes `run_command` via `/bin/bash -c` without `pipefail`, so piping verification commands to `| tail` silently masks exit codes `1 -> 0` and `127 -> 0` unless prefixed with `set -o pipefail;`.
4. **Grader timeout coupling:** In `swegemma/harness/verification.py`, `eval_config.yaml: timeout_seconds` also bounds Phase 2 grader `pytest` execution (`command_timeout_seconds`) — a key post-mortem finding documented for future harness work.

## Repository Structure

```text
experiments/
  gemma4-v0.21a/               # Personal Best (0.18) 1-Agent Pure-6 source & contract tests
  gemma4-v0.23-pure6/          # Harness-aligned Pure-6 (0.17)
  gemma4-v0.24-twostage/       # Sequential Coder-Reviewer control (0.12)
  gemma4-v0.26-minih2-fix1/    # 3-Agent Parallel Propose + Compose control
  gemma4-v0.28-pure6-fastclean/# CleanThought (include_thoughts=false) ablation
  gemma4-v0.29-pure6-swift/    # Reduced thinking_budget (3072 / 10m) ablation (0.13)
  gemma4-v0.30-pure6-final/    # Final PB-anchored Pure-6 candidate + contract tests
docs/
  PROJECT_CLOSEOUT_2026-12-02.md
  governance/                  # CASR governance & Git checkpoint policy
  versions/                    # Version records & independent review handoffs
```

> Competition datasets, model weights, local caches, and frozen binary ZIP archives are intentionally excluded from Git (`.gitignore`).

## Verification & Contract Tests

Run the stdlib-only contract and negative `/bin/bash -c` `pipefail` test suite for the final candidate:

```bash
python3 -I -B experiments/gemma4-v0.30-pure6-final/tests/test_v030_final_contract.py
```

*(On Windows, the POSIX `/bin/bash` `pipefail` test skips cleanly and executes in full on Linux/WSL: `9/9 PASS`.)*

## License

Licensed under the **Apache License, Version 2.0**. See [`LICENSE`](LICENSE) for the full license text.
