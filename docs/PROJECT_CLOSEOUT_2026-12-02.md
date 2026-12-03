# Gemma 4 Developer Agent Competition — Final Project Closeout Summary

- **Competition:** Google - The Gemma 4 Developer Agent Competition (`gemma-4-developer-agent`)
- **Project span:** `2026-10-03` → `2026-12-03` (closed `2026-12-02 23:59 UTC` / `2026-12-03 06:59 UTC+7`)
- **Final reconciliation timestamp:** `2026-12-03 10:13 UTC+7` (`2026-12-03T03:13Z`, all 20 submissions finalized)
- **Model constraint (`VERIFIED`):** `gemma-4-31b-it-qat-w4a16-ct` (offline sandbox, declarative ADK YAML submission, zero external APIs)
- **Official submissions count (`VERIFIED`):** `20` total (`20/20` finalized, `0` schema or compiler errors)
- **Best Private Leaderboard Score (`VERIFIED`):** **`0.17`** — **`Agent_v0.23-Pure6`** (`ref: 58863249`, `0.17` Public / `0.17` Private, frozen ZIP `3E017544D0ACD6030692237349003459F5DDF006531A46A10ABD0453621D7BC3`)
- **Best Public Leaderboard Score (`VERIFIED`):** **`0.18`** — **`Agent_v0.21A`** (`ref: 58691850`, `0.18` Public / `0.13` Private, frozen ZIP `F029E6E8E5285CA5751ADEF7B1BD4D367777475228493CBCC18D8CC386917126`)

---

## 1. Complete Official Kaggle Submissions Ledger — Public & Private Scores (`VERIFIED`, Kaggle API `2026-12-03T03:13Z`)

| # | Kaggle Ref | Date (UTC) | Status | Public | Private | Candidate & Configuration Summary |
|---:|---:|---|---|---:|---:|---|
| 1 | `56996269` | `2026-10-09` | `COMPLETE` | `0.15` | `0.10` | `Sprint 1 B0` frozen baseline (Pure-6) |
| 2 | `57454960` | `2026-10-20` | `COMPLETE` | `0.15` | `0.08` | `R2-S5 B1` frozen prompt-only baseline (`A8B4B940F125`) |
| 3 | `57488824` | `2026-10-21` | `COMPLETE` | `0.10` | `0.12` | `R2-S5 B2` graph-enabled workflow (`516C2E552D53`) |
| 4 | `57628947` | `2026-10-25` | `COMPLETE` | `0.12` | `0.10` | `B4-v1` budget-aware prompt intervention (`53CD897E8A0B`) |
| 5 | `57675539` | `2026-10-26` | `COMPLETE` | `0.17` | `0.12` | `CASR-SP01 C1` evidence-guided localization (`B3028F3A1CE2`, Pure-6, `20c/10m`) |
| 6 | `57728190` | `2026-10-28` | `COMPLETE` | `0.17` | `0.06` | `CASR C5 Integrated` (`545727C90CFD`, Pure-6, `20c/10m`) |
| 7 | `57839526` | `2026-10-31` | `COMPLETE` | `0.06` | `0.06` | `Agent_v0.10` |
| 8 | `57948649` | `2026-11-03` | `COMPLETE` | `0.13` | `0.06` | `Agent_v0.13` |
| 9 | `58329312` | `2026-11-14` | `COMPLETE` | `0.12` | `0.06` | Intermediate graph/budget experiment |
| 10 | `58395399` | `2026-11-15` | `COMPLETE` | `0.08` | `0.06` | `Agent_v0.16` P0 budget-aware completion (`2B35641D44BA`) |
| 11 | `58441876` | `2026-11-16` | `COMPLETE` | `0.12` | `0.08` | `Agent_v0.19` P2+P3 Fix1 (`A07BE7A0966F`) |
| 12 | `58599490` | `2026-11-20` | `COMPLETE` | `0.12` | `0.08` | `Agent_v0.20` P0–P3 consolidation + deadlock fix (`B2128116D46E`) |
| 13 | `58691850` | `2026-11-21` | `COMPLETE` | **`0.18` (Pub PB)** | `0.13` | **`Agent_v0.21A`** 6-Tool Pure Coder (`F029E6E8E528`, `temp=0.2`, `4096`, `include_thoughts=true`, `30c/15m`) |
| 14 | `58789747` | `2026-11-23` | `COMPLETE` | `0.13` | `0.13` | `Agent_v0.22` 6+1 graph sub-agent + asymmetric thinking (`33B6CE18513A`, `25c/10m`) |
| 15 | `58863249` | `2026-11-25` | `COMPLETE` | `0.17` | **`0.17` (Priv PB)** | **`Agent_v0.23-Pure6`** 6-Tool Pure Coder (`3E017544D0AC`, `temp=0.15`, `4096`, `30c/15m`, harness-aligned) |
| 16 | `58954121` | `2026-11-26` | `COMPLETE` | `0.12` | `0.15` | `Agent_v0.24-TwoStage` Sequential Coder–Reviewer (`01A808EFE702`, `30c/15m`) |
| 17 | `59024314` | `2026-11-28` | `ERROR (Timeout)` | `—` | `—` | `Agent_v0.26-MiniH2-Fix1` 3-Agent Parallel Propose + Compose (`94A10C95F6E1`, `45c/15m`, `include_thoughts=false` proposers) |
| 18 | `59095269` | `2026-11-29` | `ERROR (Timeout)` | `—` | `—` | `Agent_v0.28-Pure6-FastClean` Pure-6 CleanThought (`26C222C5F0FF`, `4096`, `include_thoughts=false`, `35c/12m`) |
| 19 | `59164178` | `2026-11-30` | `COMPLETE` | `0.13` | `0.12` | `Agent_v0.29-Pure6-Swift` Pure-6 (`29D9D08C9D9C`, `3072`, `include_thoughts=true`, `30c/10m`) |
| 20 | `59228599` | `2026-12-02` | `COMPLETE` | `0.12` | `0.13` | `Agent_v0.30-Pure6-Final` PB `v0.21A` `4096/30c/15m` + StaleRead/Pipefail/R1Fix (`A7E05E0F0D52`) |

---

## 2. Core Technical & Empirical Findings (`VERIFIED`)

1. **1-Agent Pure-6 (`Agent_v0.23-Pure6`, `0.17` Public / `0.17` Private) was the most stable configuration across hidden tasks:**
   - Every submission achieving `>= 0.13` Private (`v0.23-Pure6 0.17`, `v0.24-TwoStage 0.15`, `v0.21A 0.13`, `v0.22 0.13`, `v0.30 0.13`) used `include_thoughts: true` and avoided the 9-tool graph-heavy prompt bloat that held `v0.10–v0.20` at `0.06–0.08` Private.
2. **High single-run variance (`Public` vs `Private`):**
   - `CASR C5` dropped from `0.17` Public → `0.06` Private, and `Agent_v0.21A` moved from `0.18` Public → `0.13` Private, while `Agent_v0.23-Pure6` held `0.17 → 0.17` and `Agent_v0.24-TwoStage` rose `0.12 → 0.15`. Single-submission comparisons on ~58 public tasks cannot reliably separate small prompt deltas.
3. **Six verified engineering shortcomings identified in post-mortem:**
   - **Grader timeout coupling (`swegemma/harness/verification.py:638`):** `eval_config.yaml: timeout_seconds` also bounds Phase 2 grader `pytest` execution (`command_timeout_seconds`). Keeping `timeout_seconds: 120` across all 20 submissions (instead of `240s`) prematurely timed out heavy Phase 2 test suites.
   - **12-hour global budget allocation:** Using `max_time_minutes: 15`, `max_output_tokens: 16384`, `max_turns: 100` (vs `8m / 8192 / 80`) left little margin against Kaggle's 12-hour global notebook timeout.
   - **No local 31B behavioral eval / trace inspection:** Local gates verified structure, compiler acceptance, and offline wrapper mechanics (`0` schema errors across 20 uploads), but lacked real 4×L4 trajectory inspection.
   - **Two late-stage regressions:** `include_thoughts: false` (`v0.28`) broke multi-turn reasoning continuity and timed out; reducing `thinking_budget: 4096 → 3072` (`v0.29`) lowered resolve depth.
   - **Soft prompt guidance instead of hard edit deadlines:** Prompts (`6.1–10.1 KB`) lacked a strict early-edit cutoff (e.g., mandatory source edit by call 12).
   - **Zero-shot ceiling:** No post-training (LoRA / RLVR) was performed, keeping performance within the zero-shot prompt/config band (`~0.17–0.22`) vs leaderboard `#1` (`0.34`).
4. **Verified sandbox mechanics:**
   - `swegemma` runs `run_command` via `/bin/bash -c` without `pipefail` (`set -o pipefail;` is required when piping verification tests to `| tail`, and must not be paired with `| head`).
   - `## Workspace Layout` prunes `tests/` and `docs_src/`; `get_status` and `submit_patch` are uncounted; Phase 2 resets protected test/config files before grading.

---

## 3. Key Source & Archive References

- **Best Private LB — `Agent_v0.23-Pure6` (`0.17` Priv / `0.17` Pub):** `experiments/gemma4-v0.23-pure6/` · `docs/versions/Agent_v0.23-Pure6/VERSION_RECORD.json`
- **Best Public LB — `Agent_v0.21A` (`0.18` Pub / `0.13` Priv):** `experiments/gemma4-v0.21a/` · `docs/versions/Agent_v0.21A/VERSION_RECORD.json`
- **Final Submission — `Agent_v0.30-Pure6-Final` (`0.12` Pub / `0.13` Priv):** `experiments/gemma4-v0.30-pure6-final/` · `docs/versions/Agent_v0.30-Pure6-Final/VERSION_RECORD.json`
- **License:** Apache License, Version 2.0 (`LICENSE`).
