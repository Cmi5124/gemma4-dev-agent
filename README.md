# Gemma 4 Developer Agent (`gemma4-dev-agent`)

Open-source declarative ADK agent configurations, deterministic packaging & verification tooling, contract tests, and empirical closeout records from **Google - The Gemma 4 Developer Agent Competition** on Kaggle (`2026-10-03` – `2026-12-03`).

## Final Verified Results

- **Base model:** `gemma-4-31b-it-qat-w4a16-ct` (offline sandbox, declarative YAML via `adk-submission`, zero external model APIs).
- **Official submissions:** `20` finalized submissions (`0` schema or compiler errors across all uploads).
- **Best Private LB:** **`0.17`** — [`Agent_v0.23-Pure6`](experiments/gemma4-v0.23-pure6/) (`#58863249`: `0.17` Public / `0.17` Private, 1-Agent Pure-6, `temperature: 0.15`, `thinking_budget: 4096`, `include_thoughts: true`, `30` calls / `15` min).
- **Best Public LB:** **`0.18`** — [`Agent_v0.21A`](experiments/gemma4-v0.21a/) (`#58691850`: `0.18` Public / `0.13` Private, 1-Agent Pure-6, `temperature: 0.2`, `thinking_budget: 4096`, `include_thoughts: true`, `30` calls / `15` min).
- **Second-best Private LB:** **`0.15`** — [`Agent_v0.24-TwoStage`](experiments/gemma4-v0.24-twostage/) (`#58954121`: `0.12` Public / `0.15` Private).
- **Final submission:** [`Agent_v0.30-Pure6-Final`](experiments/gemma4-v0.30-pure6-final/) (`#59228599`: `0.12` Public / `0.13` Private).
- **Full 20-submission Public/Private ledger & post-mortem:** See [`docs/PROJECT_CLOSEOUT_2026-12-02.md`](docs/PROJECT_CLOSEOUT_2026-12-02.md).

## Key Verified Empirical Findings & Post-Mortem

1. **1-Agent Pure-6 (`v0.23-Pure6` `0.17/0.17`) generalized best on hidden tasks:** Removing the 3 graph tools and keeping `thinking_budget: 4096` + `include_thoughts: true` consistently outperformed graph-heavy configurations (`0.06–0.08` Private).
2. **Preserving `include_thoughts: true` is critical for Gemma 4 31B:** Setting `include_thoughts: false` (`Agent_v0.28-Pure6-FastClean`) degraded multi-turn reasoning continuity and triggered a 12-hour runtime timeout; restoring `include_thoughts: true` eliminated the timeout immediately.
3. **Sandbox pipeline exit-code trap (`set -o pipefail;`):** `swegemma` invokes `run_command` via `/bin/bash -c` without `pipefail`, so piping verification commands to `| tail` silently masks exit codes `1 -> 0` and `127 -> 0` unless prefixed with `set -o pipefail;`.
4. **Grader timeout coupling (`timeout_seconds: 120` shortcoming):** In `swegemma/harness/verification.py:638`, `eval_config.yaml: timeout_seconds` also caps Phase 2 grader `pytest` execution (`command_timeout_seconds`). Keeping `120s` across all 20 submissions (instead of `240s`) likely penalized repos with slow evaluation test suites.
5. **High single-run variance & zero-shot ceiling:** Without local 4×L4 behavioral evaluation traces and without post-training (LoRA / RLVR), prompt/config engineering alone saturated around `0.17–0.22`.

## Repository Structure

```text
experiments/
  gemma4-v0.21a/               # Best Public LB (0.18 Pub / 0.13 Priv) Pure-6
  gemma4-v0.23-pure6/          # Best Private LB (0.17 Pub / 0.17 Priv) Pure-6
  gemma4-v0.24-twostage/       # Sequential Coder-Reviewer (0.12 Pub / 0.15 Priv)
  gemma4-v0.25-deeplean-fix2/  # CleanThought high-budget candidate (unsubmitted)
  gemma4-v0.26-minih2-fix1/    # 3-Agent Parallel Propose + Compose control
  gemma4-v0.28-pure6-fastclean/# CleanThought (include_thoughts=false) ablation
  gemma4-v0.29-pure6-swift/    # Reduced thinking_budget (3072 / 10m) ablation (0.13 Pub / 0.12 Priv)
  gemma4-v0.30-pure6-final/    # Final PB-anchored Pure-6 candidate (0.12 Pub / 0.13 Priv)
docs/
  PROJECT_CLOSEOUT_2026-12-02.md
  governance/                  # CASR governance & Git checkpoint policy
  versions/                    # Version records & independent review handoffs
```

> Competition datasets, model weights, local caches, and frozen binary ZIP archives are intentionally excluded from Git (`.gitignore`).

## Running Verification & Contract Tests

Run the stdlib-only contract and negative `/bin/bash -c` `pipefail` test suite:

```bash
python3 -I -B experiments/gemma4-v0.30-pure6-final/tests/test_v030_final_contract.py
```

*(On Windows, the POSIX `/bin/bash` `pipefail` test skips cleanly and executes in full on Linux/WSL: `9/9 PASS`.)*

## License

Licensed under the **Apache License, Version 2.0**. See [`LICENSE`](LICENSE) for the full license text.
