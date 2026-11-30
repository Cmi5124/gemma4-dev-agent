# Codex Handoff — Agent_v0.29-Pure6-Swift (Post-Submit Audit + Cross-Task Flexibility Check)

- **Date:** `2026-11-30 22:50 UTC+7` (`2026-11-30T15:50Z`)
- **Competition:** `gemma-4-developer-agent` (Final deadline: `2026-12-02 23:59 UTC` = `2026-12-03 06:59 UTC+7`; owner plans to lock final `2/2` selection by `2026-12-02`).
- **Candidate under review:** `Agent_v0.29-Pure6-Swift`
- **Live Kaggle Submission (`VERIFIED`):**
  - `ref`: **`59164178`** (`2026-11-30 15:24:25 UTC`, `SubmissionStatus.PENDING`, total submissions `19`)
  - `description`: `Agent_v0.29-Pure6-Swift | Pure6 Swift include_thoughts=true | 3072/30c/10m | frozen 29D9D08C9D9C | parent v0.21A`
  - Frozen archive: `.local/artifacts/gemma4-v0.29-pure6-swift/frozen/Agent_v0.29-Pure6-Swift/submission.zip` (`3,861` bytes, SHA-256 `29D9D08C9D9CB0155CF31ABFD39092A7B3400EEDB177B2F67B297D91AD9456B8`)
  - Receipt: `.local/artifacts/gemma4-v0.29-pure6-swift/submissions/SUBMISSION_RECEIPT.json`
  - Version record: `docs/versions/Agent_v0.29-Pure6-Swift/VERSION_RECORD.json`
- **Parent Baseline (`VERIFIED`):** `Agent_v0.21A` (`ref: 58691850`, Public Score **`0.18`** PB, frozen ZIP `.local/artifacts/gemma4-v0.21a/frozen/Agent_v0.21A/submission.zip`, `3,569` bytes, SHA-256 `F029E6E8E5285CA5751ADEF7B1BD4D367777475228493CBCC18D8CC386917126`).

## Why v0.29 Exists (Verified Empirical Context)

- **16/16** Kaggle runs with `include_thoughts: true` and `max_tool_calls <= 30` completed cleanly (`Pure-6` 1-agent runs scored `0.17–0.18` in 4/4 runs: `C1 0.17`, `C5 0.17`, `v0.23-Pure6 0.17`, `v0.21A 0.18`).
- **2/2** Kaggle runs with `include_thoughts: false` and `max_tool_calls > 30` hit **`Notebook Timeout`**:
  - `59024314` (`Agent_v0.26-MiniH2-Fix1`, 3 agents, `45 calls / 15m`, `include_thoughts: false` on proposers)
  - `59095269` (`Agent_v0.28-Pure6-FastClean`, 1 agent, `35 calls / 12m`, `include_thoughts: false`, 3-sentence thought cap removed)
- `Agent_v0.29-Pure6-Swift` restores PB `v0.21A`'s proven-fast core (`1-Agent Pure-6`, `include_thoughts: true`, Line-1 `"under three short sentences per turn"`, `max_tool_calls: 30`, lean `6,712 B` prompt) while tightening worst-case latency (`thinking_budget: 3072`, `max_time_minutes: 10`) and retaining the 4 surgical upgrades (`## Workspace Layout` Turn-1 read + pruned `tests/`/`docs_src/` note, Stale-Read Discipline, Early Minimal Patch, `set -o pipefail;` exit-code preservation).

## Author-Side Verified Artifacts (`v0.29-Pure6-Swift`)

| Artifact | Bytes | SHA-256 |
|---|---:|---|
| `experiments/gemma4-v0.29-pure6-swift/submission/agent.yaml` | 265 | `D688349F43D82B50A0D7FFAE2491E07D74D8C1B40B9CCC35B9D61115B2998226` |
| `experiments/gemma4-v0.29-pure6-swift/submission/configs/sampling.yaml` | 120 | `4F35EAD8761B155B5D6780D6969EE3BBD52827754D6700B0EE686CE61FC5CF12` |
| `experiments/gemma4-v0.29-pure6-swift/submission/eval_config.yaml` | 96 | `D22E61341B5A71A683C3662E12F866D216B088B41B85938168BA416AB4DDB50E` |
| `experiments/gemma4-v0.29-pure6-swift/submission/prompts/system.md` | 6712 | `2A0C410FE13FFBA55EB0BD1D596B5D58E918B6871D4E41D6AA59985B224BD55C` |
| `experiments/gemma4-v0.29-pure6-swift/V021A_TO_V029_SWIFT.patch` | 12409 | `D613219D54676AA07F04E11541688E2998D9668FAF4D1E7EE5A8ED6DCC8EF0FC` |
| `experiments/gemma4-v0.29-pure6-swift/tests/test_v029_swift_contract.py` | 12038 | `CD2D4CD1A82CFF3B139A9B9E44C48537C38AB25012AC10275915155A02E9A3C1` |
| `.local/artifacts/gemma4-v0.29-pure6-swift/frozen/Agent_v0.29-Pure6-Swift/submission.zip` | 3861 | `29D9D08C9D9CB0155CF31ABFD39092A7B3400EEDB177B2F67B297D91AD9456B8` |
| `.local/artifacts/gemma4-v0.29-pure6-swift/local-validation-v1/official-compiler/COMPILER_RESULT.json` | — | `LOCAL_COMPILER_PASS` (`exit 0`, `5.12s`, `runtime_model_calls: 0`) |
| `.local/artifacts/gemma4-v0.29-pure6-swift/local-validation-v1/PRODUCTION_WRAPPER_SMOKE.json` | — | `OFFLINE_PRODUCTION_WRAPPER_SWIFT_SMOKE_PASS` (`exit 0`, `real_model_calls: 0`) |

## Required Codex Independent Audit Scope (Read-Only)

1. **Integrity, Parity & Preservation Audit:**
   - Independently verify byte/SHA-256/CRC/mode/LF parity across `submission/`, `SOURCE_MANIFEST.json`, `V021A_TO_V029_SWIFT.patch`, `draft_contract.zip`, frozen `submission.zip`, `FREEZE_MANIFEST.json`, `SUBMISSION_RECEIPT.json` (`59164178`), and PB `Agent_v0.21A` (`F029E6E8...`).
   - Re-run `test_v029_swift_contract.py` on Windows and WSL Linux (including real `/bin/bash -c` `pipefail` negative tests and `head` SIGPIPE `141` boundary), inspect `COMPILER_RESULT.json` and `PRODUCTION_WRAPPER_SMOKE.json`, and verify `include_thoughts: true` + `thinking_token_budget: 3072` traverses the unmodified `adk_submission` wrapper.
2. **NEW — Cross-Task Generalization & Flexibility Verification (for ALL Problem Types & Private LB):**
   - Cross-check `prompts/system.md` directly against official installed `swegemma/harness/verification.py` (exact protected-file reset rules) and `swegemma/harness/agent_runner.py` (workspace tree pruning, hints injection, continuation nudges, budget gating).
   - Audit & execute an isolated offline flexibility/generalization test matrix (writing only inside Codex's isolated review directory, zero mutation to repo source/frozen ZIPs/Git) covering diverse problem archetypes:
     1. Abstract issue with **no file paths / no traceback / no hints** (localization fallback without stalling on Turn 1).
     2. **Multi-file changes** (caller + callee + export) & **new source file creation** (`write_file`) & **large truncated files** (`is_truncated=true`, >150 lines) + repeated edits on the same file (Stale-Read).
     3. **Non-`pytest` / diverse test runners & languages** (`unittest` stderr output, `python -m pytest`, `django`/`tox`/`make`/non-Python test commands, missing runner `127`, `pipefail` behavior across `stdout` vs `stderr` vs `| head`).
     4. **Protected-file boundary & false-positive risk:** check whether `prompts/system.md` line 40 (`tests/`, `test/`, `testing/`, `pyproject.toml`, `setup.cfg`, `tox.ini`) over-restricts legitimate library modules (e.g., `pkg/testing/...`, `testclient.py`, or genuine packaging/config bug fixes) vs what `swegemma/harness/verification.py` actually resets in Phase 2.
     5. **Environment/fixture failures & tight-budget finish:** pre-existing broken tests / missing `/test_data` / optional `ImportError` (`STATIC_ONLY` / `INCONCLUSIVE` honest submit), plus `29/30` tool-call and `10m` wall-clock exit without self-deadlock or dropping `submit_patch`.
   - Output clear `PASS` / `PASS_WITH_GENERALIZATION_RISKS` / `FIX_REQUIRED` verdict with P0–P3 findings (`VERIFIED`/`INFERRED`/`NOT_VERIFIED`) and concrete recommendation on whether a final `v0.30` shot on `2026-12-01` is needed or whether `v0.29` + `v0.21A` should be locked on `2026-12-02`.
3. **Hard Preservation Constraints:**
   - Do NOT edit repository source, frozen ZIPs, or Git/index (`HEAD = d5d6ba0`).
   - Do NOT execute Kaggle write/submit calls (read-only status check optional if needed).
