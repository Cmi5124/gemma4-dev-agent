# Gemma 4 Developer Agent Competition — Project Closeout Summary

- **Competition:** Google - The Gemma 4 Developer Agent Competition (`gemma-4-developer-agent`)
- **Project span:** `2026-10-03` → `2026-12-02` (final submission deadline `2026-12-02 23:59 UTC` / `2026-12-03 06:59 UTC+7`)
- **Closeout date:** `2026-12-02 07:16 UTC+7` (`2026-12-02T00:16Z`)
- **Model constraint (`VERIFIED`):** `gemma-4-31b-it-qat-w4a16-ct` (offline sandbox, declarative ADK YAML submission, zero external APIs)
- **Official submissions count (`VERIFIED`):** `20` total (`19` completed, `1` final shot `59228599` currently `PENDING`)
- **Verified Personal Best (Public LB):** **`0.18`** — **`Agent_v0.21A`** (`ref: 58691850`, frozen ZIP `F029E6E8E5285CA5751ADEF7B1BD4D367777475228493CBCC18D8CC386917126`)

---

## 1. Complete Official Kaggle Submissions Ledger (`VERIFIED`, Kaggle API `2026-12-02T00:15Z`)

| # | Kaggle Ref | Date (UTC) | Status | Public Score | Candidate & Configuration Summary |
|---:|---:|---|---|---:|---|
| 1 | `56996269` | `2026-10-09 06:36` | `COMPLETE` | `0.15` | `Sprint 1 B0` frozen baseline (Pure-6) |
| 2 | `57454960` | `2026-10-20 22:37` | `COMPLETE` | `0.15` | `R2-S5 B1` frozen prompt-only baseline (`A8B4B940F125`) |
| 3 | `57488824` | `2026-10-21 15:56` | `COMPLETE` | `0.10` | `R2-S5 B2` graph-enabled workflow (`516C2E552D53`) |
| 4 | `57628947` | `2026-10-25 11:56` | `COMPLETE` | `0.12` | `B4-v1` budget-aware prompt intervention (`53CD897E8A0B`) |
| 5 | `57675539` | `2026-10-26 18:39` | `COMPLETE` | **`0.17`** | **`CASR-SP01 C1`** evidence-guided localization (`B3028F3A1CE2`, Pure-6, `20c/10m`, default `4096`) |
| 6 | `57728190` | `2026-10-28 06:58` | `COMPLETE` | **`0.17`** | **`CASR C5 Integrated`** (`545727C90CFD`, Pure-6, `20c/10m`, default `4096`) |
| 7 | `57839526` | `2026-10-31 13:14` | `COMPLETE` | `0.06` | `Agent_v0.10` |
| 8 | `57948649` | `2026-11-03 13:07` | `COMPLETE` | `0.13` | `Agent_v0.13` |
| 9 | `58329312` | `2026-11-14 02:57` | `COMPLETE` | `0.12` | Intermediate graph/budget experiment |
| 10 | `58395399` | `2026-11-15 17:46` | `COMPLETE` | `0.08` | `Agent_v0.16` P0 budget-aware completion (`2B35641D44BA`) |
| 11 | `58441876` | `2026-11-16 19:35` | `COMPLETE` | `0.12` | `Agent_v0.19` P2+P3 Fix1 (`A07BE7A0966F`) |
| 12 | `58599490` | `2026-11-20 06:22` | `COMPLETE` | `0.12` | `Agent_v0.20` P0–P3 consolidation + deadlock fix (`B2128116D46E`) |
| 13 | `58691850` | `2026-11-21 23:49` | `COMPLETE` | **`0.18` (PB)** | **`Agent_v0.21A`** 6-Tool Pure Coder (`F029E6E8E528`, `temp=0.2`, `4096`, `include_thoughts=true`, `30c/15m`, `6.1 KB`) |
| 14 | `58789747` | `2026-11-23 17:52` | `COMPLETE` | `0.13` | `Agent_v0.22` 6+1 graph sub-agent + asymmetric thinking (`33B6CE18513A`, `25c/10m`) |
| 15 | `58863249` | `2026-11-25 03:02` | `COMPLETE` | **`0.17`** | **`Agent_v0.23-Pure6`** 6-Tool Pure Coder (`3E017544D0AC`, `temp=0.15`, `4096`, `30c/15m`, `10.1 KB`) |
| 16 | `58954121` | `2026-11-26 15:27` | `COMPLETE` | `0.12` | `Agent_v0.24-TwoStage` Sequential Coder–Reviewer (`01A808EFE702`, `30c/15m`) |
| 17 | `59024314` | `2026-11-28 00:01` | `ERROR (Timeout)` | `—` | `Agent_v0.26-MiniH2-Fix1` 3-Agent Parallel Propose + Compose (`94A10C95F6E1`, `45c/15m`, `include_thoughts=false` proposers) |
| 18 | `59095269` | `2026-11-29 09:12` | `ERROR (Timeout)` | `—` | `Agent_v0.28-Pure6-FastClean` Pure-6 CleanThought (`26C222C5F0FF`, `4096`, `include_thoughts=false`, `35c/12m`) |
| 19 | `59164178` | `2026-11-30 15:24` | `COMPLETE` | `0.13` | `Agent_v0.29-Pure6-Swift` Pure-6 (`29D9D08C9D9C`, `3072`, `include_thoughts=true`, `30c/10m`, `6.7 KB`) |
| 20 | `59228599` | `2026-12-02 00:10` | `PENDING` | `TBD` | **`Agent_v0.30-Pure6-Final`** PB `v0.21A` `4096/30c/15m` + StaleRead/Pipefail/R1Fix (`A7E05E0F0D52`, `7.8 KB`) |

---

## 2. Core Technical & Empirical Findings

### Verified (`VERIFIED`)
1. **1-Agent Pure-6 dominated every graph and multi-agent variant:**
   - All four `0.17–0.18` submissions (`C1`, `C5`, `v0.23-Pure6`, `v0.21A`) were single-agent Pure-6 configurations with `thinking_budget = 4096` and `include_thoughts = true`.
   - Every graph-enabled or multi-agent submission (`B2`, `v0.10–v0.20`, `v0.22`, `v0.24`, `v0.26-MiniH2-Fix1`) scored `<= 0.13` or hit Kaggle's 12-hour global notebook timeout.
2. **Official sandbox & harness mechanics verified directly from installed `adk-submission 0.2.13` + `swegemma 0.2.11`:**
   - `swegemma` runs `run_command` via `/bin/bash -c` without `pipefail`: piping verification tests to `tail` masks exit codes `1 -> 0` and `127 -> 0` unless prefixed with `set -o pipefail;` (and `pipefail` must not be paired with `| head`, which emits SIGPIPE `141`).
   - `## Workspace Layout` automatically prunes `tests/` and `docs_src/`.
   - `get_status` and `submit_patch` do not consume counted tool calls; Phase 2 resets protected test/config files before scoring.
   - `compile_submission(...)` in `swegemma/harness/agent_runner.py` does not pass `callback_registry`, so custom Python callbacks are disallowed, whereas ADK `skills:` (`SkillToolset` + `AdkSandboxCodeExecutor`) and LoRA `adapters/` (`.safetensors`, up to 8 adapters, rank `<= 128`, `< 3 GiB`) are officially wired in the harness.
3. **Zero broken/schema-invalid submissions across all 20 uploads:**
   - Enforced deterministic ZIP packaging (fixed `1980-01-01` timestamps, `0644` mode, LF-only, CRC & SHA-256 verification), Windows + WSL contract suites, isolated WSL official compiler gate (`sys.addaudithook` blocking network/external writes), and independent Codex audits (`v0.24`, `v0.25`, `v0.26`, `v0.28`, `v0.29` including a 22-case cross-task flexibility matrix).

### Inferred & Bounded Open Limitations (`INFERRED` / `NOT_VERIFIED`)
- **Runtime vs. reasoning depth trade-off (`INFERRED`):** Both `Notebook Timeout` runs (`v0.26-MiniH2-Fix1`, `v0.28-Pure6-FastClean`) used `include_thoughts: false` and `max_tool_calls > 30`, whereas restoring `include_thoughts: true` + `30` calls (`v0.29`) immediately eliminated timeout (`Succeeded`). Cutting `thinking_budget` from `4096 -> 3072` in `v0.29` corresponded to a drop from `0.17–0.18` to `0.13`, motivating `Agent_v0.30-Pure6-Final` to preserve `v0.21A`'s exact `4096 / include_thoughts: true / 30 calls / 15m` envelope verbatim.
- **Unverified local behavioral parity (`NOT_VERIFIED`):** Local hardware cannot run the official 4×L4 `gemma-4-31b-it-qat-w4a16-ct` serving stack; all behavioral/leaderboard performance evidence comes strictly from Kaggle evaluations. Private LB score and `59228599` final score remain pending at closeout time.

---

## 3. Final Private LB Selection Plan

- **Owner lock state (`2026-12-02`):** `1/2` submission locked manually; slot `2/2` left on Kaggle automatic best-score selection so that if `59228599` (`Agent_v0.30-Pure6-Final`) finishes above existing scores it is automatically captured, and otherwise the strongest completed `0.17–0.18` submission (`Agent_v0.21A` `0.18` / `CASR C5` `0.17` / `Agent_v0.23-Pure6` `0.17`) fills the pair.

## 4. Key Source & Archive References

- **PB `Agent_v0.21A` (`0.18`):** `experiments/gemma4-v0.21a/` · `docs/versions/Agent_v0.21A/VERSION_RECORD.json` · frozen SHA-256 `F029E6E8E5285CA5751ADEF7B1BD4D367777475228493CBCC18D8CC386917126`
- **Final Shot `Agent_v0.30-Pure6-Final` (`59228599`):** `experiments/gemma4-v0.30-pure6-final/` · `docs/versions/Agent_v0.30-Pure6-Final/VERSION_RECORD.json` · frozen SHA-256 `A7E05E0F0D52890E057253E59FF831668D04B9C8AB40B3EFF11C448697705198`
- **GitHub Checkpoints:** `origin/codex/agent-v0.23-v0.24-source-checkpoint` (`c84b5d0`) → `origin/checkpoint/agent-v0.29-pure6-swift-20261201` (`8598d2f`) → `origin/checkpoint/final-closeout-20261202`
