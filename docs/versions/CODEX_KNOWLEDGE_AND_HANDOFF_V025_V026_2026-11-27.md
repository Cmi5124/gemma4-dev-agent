# Codex Knowledge Base & Independent Review 1 Handoff (`Agent_v0.25-DeepLean`, `Agent_v0.26-MiniH2`)

- **Document Date:** `2026-11-27` (`12:05 UTC+7`, Asia/Bangkok)
- **Repository:** `c:\Users\ADMIN\Documents\Project\gemma4-dev-agent`
- **Main Checkout Branch / HEAD:** `checkpoint/r2-s4-gate-review-20261019` (`d5d6ba0`)
- **Latest Codex Source Checkpoint Worktree:** `C:\Users\ADMIN\.codex\worktrees\gemma4-v023-v024-checkpoint\gemma4-dev-agent` (`codex/agent-v0.23-v0.24-source-checkpoint`, `c84b5d0`)
- **Governance Anchors:** `AGENTS.md`, `docs/governance/CASR_GOVERNANCE_CURRENT.md`
- **Prior Handoff Anchor:** `docs/versions/CODEX_HANDOFF_V023_V024_2026-11-24.md`
- **Competition Deadline:** `2026-12-02 23:59 UTC` (`2026-12-03 06:59 UTC+7`) · **Adopted New-Candidate Cutoff:** `2026-12-01`
- **Authority Notice:** This document transfers verified empirical history, harness internals, architectural rationale, frozen candidate artifacts, and Independent Review 1 targets to Codex. It grants **NO** standing authority for Git mutation (`add`/`commit`/`push`/`reset`/`clean`), Kaggle submission, overwrite of frozen artifacts, Docker/GPU execution, or candidate promotion without explicit scoped Owner GO.

---

## 1. Evidence Semantics & Current Project Rules (`VERIFIED`)

Per `AGENTS.md` and `docs/governance/CASR_GOVERNANCE_CURRENT.md`:
- Confidence labels are strictly limited to: `VERIFIED`, `INFERRED`, `ASSUMED`, `NOT_VERIFIED`.
- Structural/static contract tests, official WSL compilation (`LOCAL_COMPILER_PASS`), offline mock-LLM smoke tests, and Kaggle submission acknowledgment are **separate gates**; none of them proves real Gemma 4 runtime behavior, hidden-scorer parity, or leaderboard gain.
- First-party `.py` files under `experiments/` must have **zero `#` comments** (`tokenize.COMMENT == []`, stdlib-only contract tests).
- Never modify or silently regenerate any frozen historical version (`B0`–`B4`, `C1`–`C5`, `v0.8`–`v0.26-MiniH2`).
- Prolonged `SubmissionStatus.PENDING` on Kaggle is **not** failure; never auto-retry or issue a second submission to probe delivery.

---

## 2. Complete Official Kaggle Empirical Ledger (`VERIFIED` as of `2026-11-27 12:03 UTC+7`)

Verified via `C:\Users\ADMIN\Documents\Project\Name That LLM\.venv_kaggle\Scripts\kaggle.exe competitions submissions -c gemma-4-developer-agent -v` (authenticated account `ngcngcmi`, exit `0`, 16 total submissions):

| # | Kaggle ID | Submitted (UTC) | Candidate / Description | Architecture / Tools | Status | Public Score |
|---:|---|---|---|---|---|---:|
| 16 | `58954121` | `2026-11-26 15:27:40` | `Agent_v0.24-TwoStage` (`01A808EFE702`) | `SequentialAgent` Coder→Reviewer, Pure 6, `30 calls/15m` | `PENDING` *(~13.6h)* | `NOT_AVAILABLE` |
| 15 | `58863249` | `2026-11-25 03:02:41` | `Agent_v0.23-Pure6` (`3E017544D0AC`) | Single `LlmAgent`, Pure 6, `temp=0.15`, `10.1 KB` prompt, `30 calls/15m` | `COMPLETE` | **`0.17`** |
| 14 | `58789747` | `2026-11-23 17:52:16` | `Agent_v0.22` (`33B6CE18513A`) | 6+1 (`code_analyzer_agent` w/ 3 graph tools), `25 calls/10m` | `COMPLETE` | `0.13` |
| 13 | `58691850` | `2026-11-21 23:49:53` | **`Agent_v0.21A`** (`F029E6E8E528`) *(PB)* | Single `LlmAgent`, Pure 6, `temp=0.2`, `thinking=4096`, `6.1 KB` prompt, `30 calls/15m` | `COMPLETE` | **`0.18`** |
| 12 | `58599490` | `2026-11-20 06:22:29` | `Agent_v0.20` (`B2128116D46E`) | 9 tools (graph enabled) | `COMPLETE` | `0.12` |
| 11 | `58441876` | `2026-11-16 19:35:03` | `Agent_v0.19` (`A07BE7A0966F`) | 9 tools (graph enabled) | `COMPLETE` | `0.12` |
| 10 | `58395399` | `2026-11-15 17:46:00` | `Agent_v0.16` (`2B35641D44BA`) | 9 tools (graph enabled) | `COMPLETE` | `0.08` |
| 9 | `58329312` | `2026-11-14 02:57:04` | *(blank description)* | 9-tool lineage | `COMPLETE` | `0.12` |
| 8 | `57948649` | `2026-11-03 13:07:48` | *(blank description — `v0.13` era)* | 9-tool lineage | `COMPLETE` | `0.13` |
| 7 | `57839526` | `2026-10-31 13:14:29` | `Agent_v0.10` (`A01AEBD920DB`) | 9 tools (graph enabled) | `COMPLETE` | `0.06` |
| 6 | `57728190` | `2026-10-28 06:58:42` | `CASR C5` (`545727C90CFD`) | Pure 6 tools | `COMPLETE` | **`0.17`** |
| 5 | `57675539` | `2026-10-26 18:39:29` | `CASR C1` (`B3028F3A1CE2`) | Pure 6 tools | `COMPLETE` | **`0.17`** |
| 4 | `57628947` | `2026-10-25 11:56:32` | `B4-v1` (`53CD897E8A0B`) | Budget-aware B1 prompt | `COMPLETE` | `0.12` |
| 3 | `57488824` | `2026-10-21 15:56:57` | `B2` (`516C2E552D53`) | Graph-enabled workflow | `COMPLETE` | `0.10` |
| 2 | `57454960` | `2026-10-20 22:37:03` | `B1` (`A8B4B940F125`) | Pure 6 tools baseline | `COMPLETE` | `0.15` |
| 1 | `56996269` | `2026-10-09 06:36:12` | `B0` | Sprint 1 baseline | `COMPLETE` | `0.15` |

### Key Empirical Lessons (Distinguishing `VERIFIED` Facts vs `INFERRED` Hypotheses)
1. **Graph Tools Are Permanently Retired (`VERIFIED` pattern / `INFERRED` causal mechanism):**
   - **7/7** scored runs declaring graph tools anywhere (including `v0.22` via `AgentTool` sub-agent) scored **`0.06–0.13`**.
   - **Pure 6-tool** runs (`C1`, `C5`, `v0.23-Pure6`, `v0.21A`) scored **`0.17–0.18`**.
   - Verified root cause contributor in `swegemma/harness/agent_runner.py:198-247, 452-473`: `_extract_declared_tools` walks recursively into `AgentTool.agent`, causing `build_agent_prompt` to advertise raw `## Code Intelligence Tools` in Root's user prompt even when Root itself does not register those tools.
2. **Concise Prompt + Moderate Temperature (`0.2`) Outperformed Dense Shell-Prescriptive Prompt (`0.15`) (`INFERRED`):**
   - `v0.21A` (`6.1 KB` prompt, `temp=0.2`, `thinking=4096`) scored **`0.18`**, edging out `v0.23-Pure6` (`10.1 KB` prompt with heavy `PYTHONSAFEPATH=1` / `PYTHONNOUSERSITE=1` / `ast.parse` shell snippets, `temp=0.15`, `thinking=4096`) at **`0.17`** (`-0.01`, ~1 task on the ~58-task public split).
   - Design implication adopted in `v0.25-DeepLean` & `v0.26-MiniH2`: preserve `v0.21A`'s lean prompt posture (`7.2 KB` in `v0.25-DeepLean`; `7.4 KB` total across 3 agents in `v0.26-MiniH2`) and `temp=0.2`, remove brittle shell boilerplate, and raise reasoning + call budget (`thinking_budget: 6144`, `45 calls / 15 min / 120 turns`).
3. **Leaderboard Context (`VERIFIED` snapshot earlier in session):**
   - Public LB ceiling is **`0.24`** (19+ teams tied at `0.24`, ~14/58 tasks; none above `0.24` out of ~6,838 teams). Moving from `0.18` (`~10–11` solved) to `0.21–0.24` (`+2` to `+4` tasks) is realistic via deeper budget/thinking and architectural diversity.

---

## 3. Verified Competition Harness Mechanics (`VERIFIED` in Official WSL Packages)

Official WSL validation venv:
`/root/.local/share/gemma4-validation/r2-s4/20261018T110334Z-bounded-acquisition/harness-venv313/bin/python`
(`Python 3.13.16`, `adk-submission 0.2.13`, `google-adk 1.36.1`, `swegemma 0.2.11`).

| Mechanism | Source Location | Verified Fact |
|---|---|---|
| Git exclude for scratch/bytecode | `swegemma/harness/container_setup.py:503-508` | `setup_git_exclude` already excludes `__pycache__/`, `*.pyc`, `.pytest_cache/`, `*.egg-info/`, `build/`, `dist/`, `.coverage`, `.adk_exec_*.py` in `/workspace/.git/info/exclude`. |
| Initial workspace layout injection | `swegemma/harness/agent_runner.py:290-320, 700-706` | `build_agent_prompt` injects depth-3 source files under `## Workspace Layout` in `initial_prompt`, while `_PRUNED_TOP_DIRS` prunes `tests/`, `docs_src/`, `docs/`, `examples/`, `test_data/`, `benchmarks/`. |
| Recursive declared-tool extraction | `swegemma/harness/agent_runner.py:198-247, 452-473` | `_extract_declared_tools` walks `sub_agents` AND `AgentTool.agent`. Keeping zero graph tools across all agents guarantees `extracted_declared_tools == 6 workspace tools`. |
| `session.state` hydration | `swegemma/harness/agent_runner.py:676-686` | Runner creates session with `state={'problem_description': task.problem_statement}` plus `'hints': hints.strip()` if non-empty. **Note:** `workspace_tree` is NOT placed in `session_state`; it appears only in `initial_prompt`. |
| Phase 2 verification runner | `swegemma/harness/verification.py:1239-1244` | Executes `PYTHONSAFEPATH=1 PYTHONNOUSERSITE=1 python3 -s -m pytest <target_test_files> -p no:anyio -o timeout=0 -o python_classes="Test* *Test" -q` after resetting protected test/config files. |
| Free finalization tools & thread safety | `swegemma/context.py:476-556`, `swegemma/tools/execution.py` | `submit_patch` and `get_status` have `count_tool_call=False` and still succeed at `tool_calls_used == max_tool_calls` while `time_minutes` remains. `check_budget` uses `threading.RLock()`; all 6 workspace tools are synchronous functions. |
| `budget_warning` trigger | `swegemma/tools/base.py` | Emitted only when remaining counted calls reach `<= 10`. |
| Thinking config forwarding | `swegemma/config.py:62`, `adk_submission/resolvers/generation.py:365-465`, `docs/sprint0/HARNESS_README.md:149` | `thinking_budget` (`NumericRange(0, 32768)`) forwards to vLLM `extra_body["thinking_token_budget"]`. **Omit `thinking_level`** on vLLM OpenAI endpoints. |
| Default inference caps & compaction | `docs/sprint0/HARNESS_README.md:538-563`, `agent_runner.py:692-696` | Default caps are `max_tool_calls=100`, `max_time_minutes=60.0`, `max_turns=500`, `timeout_seconds=300` within a 12-hour global evaluation cap. `EventsCompactionConfig` (`token_threshold=14,336`, `compaction_interval=5`) and `ContextCacheConfig` are enabled automatically by the runner. |
| ADK template substitution hazard | `google/adk/utils/instructions_utils.py:72-125` | Any unguarded `{identifier}` in an ADK `instruction` raises `KeyError` if missing from `session.state`. Always use optional `{var?}` syntax (`{problem_description?}`, `{hints?}`, `{proposal_a?}`, `{proposal_b?}`). |
| Continuation nudge loop | `swegemma/harness/agent_runner.py:784-1025` | If `runner.run_async(...)` finishes without `context.patch_submitted`, harness sends up to `max_nudges=3` user nudge prompts back to `root_agent`. Detects `MAX_TOKENS`/`LENGTH` and truncated `<\|tool_call>` specifically. |
| `ParallelAgent` → `include_contents: none` | `google/adk/agents/parallel_agent.py`, `google/adk/flows/llm_flows/contents.py` | Each parallel proposer writes its `output_key` (`proposal_a`, `proposal_b`) into `session.state` cleanly. When `SequentialAgent` advances to `coder_composer` (`include_contents: none`), `coder_composer` sees both state variables in its instruction + 1 clean user context message with **zero** proposer `read_file`/`run_command` tool history leaked. |

---

## 4. Architecture Rationale: Harness 1 vs Harness² (`arXiv:2610.14224`)

- **Why full Harness² cannot run inside Kaggle scoring (`VERIFIED` contract boundary):** Kaggle `adk-submission` packages are declarative, immutable YAML+Markdown archives with no cross-task persistent memory, no self-modifying YAML/prompt loop across benchmark tasks, and no external model APIs.
- **How we combine both paradigms cleanly within Kaggle rules:**
  1. **Outer-Loop Harness² (Offline):** Disciplined human+agent empirical evolution across scored Kaggle submissions (`B0` → `v0.21A` → `v0.24-TwoStage` → `v0.25`/`v0.26`).
  2. **Harness 1 Enhanced (`Agent_v0.25-DeepLean`):** Ultra-lean single-agent pure-6 evolution of PB `Agent_v0.21A` (`0.18`) focusing on higher reasoning headroom (`thinking_budget: 6144`) and deeper call/turn headroom (`45 calls / 15m / 120 turns`) without prompt bloat.
  3. **Inner-Loop Mini-Harness² (`Agent_v0.26-MiniH2`):** In-task *Propose → Probe → Compose* via ADK `SequentialAgent` → `ParallelAgent` (2 temperature-diverse read-only proposers: Direct `temp=0.15` vs Contrastive/Boundary `temp=0.45`) → fresh-context `coder_composer` (`include_contents: none`, `temp=0.2`, `thinking=6144`, 6 pure workspace tools) that contrasts both hypotheses against real source, composes the minimal complete fix, probes with targeted tests, and submits.

---

## 5. Frozen Local Candidates — Exact Inventory & Receipts (`VERIFIED`)

### Candidate A — `Agent_v0.25-DeepLean`
- **Locked Parent:** `Agent_v0.21A` (`0.18`, frozen SHA-256 `F029E6E8E5285CA5751ADEF7B1BD4D367777475228493CBCC18D8CC386917126`)
- **Architecture:** Single `LlmAgent` (`gemma4_v025_deeplean_agent`), model `gemma-4-31b-it-qat-w4a16-ct`, 6 pure workspace tools (`run_command`, `read_file`, `edit_file`, `write_file`, `get_status`, `submit_patch`), `temperature: 0.2`, `top_p: 0.95`, `max_output_tokens: 16384`, `thinking_budget: 6144`, `include_thoughts: true`, budget `45 calls / 15 min / 120 turns / 120s`.
- **Submission Members (4 LF files, `0` CRLF, `0` unguarded `{var}`, byte-exact ZIP match):**
  - `experiments/gemma4-v0.25-deeplean/submission/agent.yaml`: `262` B, SHA-256 `226FDF2B8A6C776D61D41976CC34F968777768BB3D91236F0D3AC9F748793BC1`
  - `experiments/gemma4-v0.25-deeplean/submission/configs/sampling.yaml`: `120` B, SHA-256 `B737211878D683D11429EF57A6622EE40AB685BAB052A30AD4D57A3E885D06DF`
  - `experiments/gemma4-v0.25-deeplean/submission/eval_config.yaml`: `96` B, SHA-256 `06F674F5B5C913E064400B8FA5A5718E8755C7F40D31C990AD5C5B8ED7807D21`
  - `experiments/gemma4-v0.25-deeplean/submission/prompts/system.md`: `7,269` B, SHA-256 `5DE0DE511F8FECB5CA11F36ADA396CC24AC527A188350CE96B25DD859BA3CBFB`
- **Parent Diff & Tests (zero `#` comments, stdlib-only):**
  - `experiments/gemma4-v0.25-deeplean/V021A_TO_V025_DEEPLEAN.patch`: `12,256` B, SHA-256 `7C19C3398214ABA537E3D44A7283A7F98C6DE0BFFB9D7476AE787C7F7E806153`
  - `experiments/gemma4-v0.25-deeplean/tests/test_v025_deeplean_contract.py`: `8,031` B, SHA-256 `49DD818363B70895391307E74F884CB7FBBDAB321C9447F22D8949D854429E84`
- **Frozen Package & Verification Receipts:**
  - `submission.zip`: `.local/artifacts/gemma4-v0.25-deeplean/frozen/Agent_v0.25-DeepLean/submission.zip` — **`3,991` B**, SHA-256 `240C988D97DC18A9B808D6358819383A25719CC401B7939F05CFE5D264DA4B0E`
  - `FREEZE_MANIFEST.json`: `1,894` B, SHA-256 `2B2FDFF1F2D40D28F4AAF5A7A2FDAA711FA8F366A694D0E95A8C9EF9B8788D3D`
  - `FREEZE_RECEIPT.json`: `654` B, SHA-256 `3BB59EF96993DB69CAC89F7322EF1AAC0D1287DD971F98E826F38F4E871CFBAF`
  - `VERSION_RECORD.json`: `docs/versions/Agent_v0.25-DeepLean/VERSION_RECORD.json` (`3,293` B, SHA-256 `931070A356839E4CA11F400CC96F533455389E2D0313A346677B580AE1188C3D`)
  - `COMPILER_RESULT.json`: `.local/artifacts/gemma4-v0.25-deeplean/local-validation-v1/official-compiler/COMPILER_RESULT.json` (`5,052` B, SHA-256 `4D7EFF019739ACD371A1BC2695526ECBD7DAD732DE08151DC5BB7E59952F8C5D`)
- **Checks Executed (`VERIFIED`):** Windows contract `8/8 PASS` (`0.087s`), WSL contract `8/8 PASS` (`0.219s`), Official WSL compiler **`LOCAL_COMPILER_PASS`** (`exit 0`, `7.59s`, `6` workspace tools, `runtime_model_calls == 0`).

### Candidate B — `Agent_v0.26-MiniH2`
- **Locked Parent:** `Agent_v0.25-DeepLean` (`240C988D97DC...`) & `Agent_v0.24-TwoStage` (`01A808EFE702...`)
- **Architecture:** Root `SequentialAgent` (`gemma4_v026_minih2_agent`) sharing `45 calls / 15 min / 120 turns / 120s`:
  1. `propose_parallel_stage` (`ParallelAgent`):
     - `proposer_direct`: `output_key: proposal_a`, `tools: [read_file, run_command]`, `disallow_transfer_to_parent/peers: true`, `temp=0.15`, `thinking=2048`, `include_thoughts=false`, `max_output_tokens=4096`.
     - `proposer_boundary`: `output_key: proposal_b`, `tools: [read_file, run_command]`, `disallow_transfer_to_parent/peers: true`, `temp=0.45`, `thinking=2048`, `include_thoughts=false`, `max_output_tokens=4096`.
  2. `coder_composer`: `include_contents: none`, `tools: [run_command, read_file, edit_file, write_file, get_status, submit_patch]`, `disallow_transfer_to_parent/peers: true`, `temp=0.2`, `thinking=6144`, `include_thoughts=true`, `max_output_tokens=16384`; consumes `{problem_description?}`, `{hints?}`, `{proposal_a?}`, `{proposal_b?}`.
- **Submission Members (12 LF files, `0` CRLF, `0` unguarded `{var}`, byte-exact ZIP match):**
  - `agent.yaml`: `382` B, `6AA295B441915A8646C8EFB6DFE3ADD184C668CAC43B487CBD72E1D9CE6F4E49`
  - `eval_config.yaml`: `96` B, `06F674F5B5C913E064400B8FA5A5718E8755C7F40D31C990AD5C5B8ED7807D21`
  - `configs/composer_sampling.yaml`: `120` B, `B737211878D683D11429EF57A6622EE40AB685BAB052A30AD4D57A3E885D06DF`
  - `configs/proposer_direct_sampling.yaml`: `121` B, `A6C22A7A2DF0BFA7E93A14574CEA8B6368E18CCB39957D20B0A5684DDBA63D8C`
  - `configs/proposer_boundary_sampling.yaml`: `121` B, `C9486103A70383D4BA541A8EB7BF3469334A7B0AFB3AA39AE19E5B072F65456A`
  - `sub_agents/propose_parallel.yaml`: `296` B, `8F9408331068665F782B73A554DA778D0766DD697B61BD5602BD7B1FA9490336`
  - `sub_agents/proposer_direct.yaml`: `452` B, `1DB9905D02DE84ED713DB2F67F1AF1E15982F7221D36D619AC7B1F971C3649B6`
  - `sub_agents/proposer_boundary.yaml`: `446` B, `23E4C7E6CCA288E0E6BF0FC9C14966ABDFF6C4CC89BB3AB6F24FDAE2B158EE31`
  - `sub_agents/coder_composer.yaml`: `579` B, `A593690E73D96BD1337B7FFBE1E0AFD525F6A89E8287E9C3679C4DB1B63A939C`
  - `prompts/proposer_direct.md`: `1,256` B, `F3A5404CE2B604C38FC397BC3655580A15712CE6E92702BB352986E72DE42730`
  - `prompts/proposer_boundary.md`: `1,489` B, `A12D219F8862B5D14E467A3C9386BD82A499766D5AD26C95811041ACAF36000E`
  - `prompts/coder_composer.md`: `4,694` B, `A4160A4DFB234D7ECB42F4BDF1D557C3B78AE8F7D005A98D60DE10F8FC2007DA`
- **Tests, Smoke Script, Frozen Package & Receipts:**
  - `experiments/gemma4-v0.26-minih2/tests/test_v026_minih2_contract.py`: `9,520` B, SHA-256 `5AB48030190EA3D602CFCB6668AA91C990C024D32F4A30FBFEA555CCFF15AB39` (zero `#` comments, stdlib-only)
  - `.local/artifacts/gemma4-v0.26-minih2/local-validation-v1/smoke_minih2_parallel_handoff.py`: `9,354` B, SHA-256 `7AC7475E7B60ECDDC787CC0F6E0EA572D32754704F59EF2C8755DA45AB8877A1`
  - `submission.zip`: `.local/artifacts/gemma4-v0.26-minih2/frozen/Agent_v0.26-MiniH2/submission.zip` — **`7,123` B**, SHA-256 `1A4297120BB293AF5C01C55155668F88C97FEAF7C8295671C42949DEEC8ADE48`
  - `FREEZE_MANIFEST.json`: `3,551` B, SHA-256 `EBF4B80FE9792474CF50827DC6FC7BDB89C0D39CD65C8457276E4FDB0492E679`
  - `FREEZE_RECEIPT.json`: `737` B, SHA-256 `DC585A6ACE13F0899A2F1D3694009D8B0AD5DFB76FBDF4BAF6EA363074AA59DE`
  - `VERSION_RECORD.json`: `docs/versions/Agent_v0.26-MiniH2/VERSION_RECORD.json` (`5,208` B, SHA-256 `EAB9230D82BBA93644E761E33DD277E3AE36471C208ABA61B0E648CED4D416FA`)
  - `COMPILER_RESULT.json`: `.local/artifacts/gemma4-v0.26-minih2/local-validation-v1/official-compiler/COMPILER_RESULT.json` (`5,643` B, SHA-256 `AF9DE0EC514C4EBEB815AB85C61940B84003E24603F83A280513EEB234CF5B9E`)
  - `PARALLEL_HANDOFF_SMOKE_RESULT.json`: `.local/artifacts/gemma4-v0.26-minih2/local-validation-v1/PARALLEL_HANDOFF_SMOKE_RESULT.json` (`1,491` B, SHA-256 `4F87A235DA7FE9CAEEFBB1734C44ADCB4215A243C59862A234FFB33CDAE0908A`)
- **Checks Executed (`VERIFIED`):** Windows contract `8/8 PASS` (`0.254s`), WSL contract `8/8 PASS` (`0.544s`), Official WSL compiler **`LOCAL_COMPILER_PASS`** (`exit 0`, `6.57s`, `6` workspace tools, `runtime_model_calls == 0`), Offline Deterministic ADK Parallel→Sequential Smoke **`OFFLINE_DETERMINISTIC_PARALLEL_HANDOFF_SMOKE_PASS`** (`6` synthetic calls, `0` real model calls).

---

## 6. Evidence Boundary (`NOT_VERIFIED`) & Priority Audit Targets for Codex Independent Review 1

For BOTH `Agent_v0.25-DeepLean` and `Agent_v0.26-MiniH2`:
- `BEHAVIORAL_VALIDATION = NOT_RUN`
- `HIDDEN_SCORER_PARITY = NOT_VERIFIED`
- `PERFORMANCE_IMPROVEMENT = NOT_VERIFIED`
- `RELEASE_READY = NO`
- `KAGGLE_SUBMITTED = NO`
- `INDEPENDENT_REVIEW_1 = PENDING` (requested from Codex)

### Specific Runtime & Harness Edge Cases Flagged for Codex Independent Review 1
1. **`SequentialAgent` Continuation-Nudge Re-Entry (`swegemma/harness/agent_runner.py:784-1025`, `VERIFIED` mechanic):**
   - If `coder_composer` in `v0.26-MiniH2` exits without calling `submit_patch` (e.g., premature text summary or `MAX_TOKENS` truncation), `agent_runner.py` re-invokes `runner.run_async` on the root `SequentialAgent` with a nudge prompt (`max_nudges=3`), which re-runs `propose_parallel_stage` before returning to `coder_composer`.
   - **Review question:** Is this residual risk acceptable given `max_output_tokens: 16384` + `thinking_budget: 6144` + explicit `submit_patch` rule, OR should Codex recommend a scoped Fix1 clause in `proposer_direct.md` / `proposer_boundary.md` instructing proposers to emit a 1-sentence zero-tool pass-through if the incoming message is a continuation nudge?
2. **Prompt-Only Enforcement of Proposer Call Count & Shell Read-Only Constraint (`VERIFIED` structure / `INFERRED` runtime risk):**
   - Neither ADK nor `swegemma` supports per-sub-agent `max_tool_calls`. `proposer_direct` and `proposer_boundary` omit `edit_file`, `write_file`, and `submit_patch` structurally, but retain `run_command` for `grep`/`find`; their "at most 3–4 calls" and "strictly read-only" rules rely on prompt compliance.
   - **Review question:** Evaluate whether the prompt constraints are crisp enough, or whether `proposer_direct` / `proposer_boundary` carry a material risk of burning too many shared calls or racing on `run_command` under `ParallelAgent`.
3. **`## Workspace Layout` Visibility in `coder_composer` (`agent_runner.py:676-711`, `VERIFIED`):**
   - `proposer_direct` and `proposer_boundary` see `## Workspace Layout` in `initial_prompt`, whereas `coder_composer` (`include_contents: none`) receives `{problem_description?}`, `{hints?}`, `{proposal_a?}`, `{proposal_b?}` (plus ADK's single `"For context: [proposer_boundary] said: ..."` user message). Confirm `coder_composer.md` handles missing/weak proposals gracefully without wasting calls.
4. **Global 12-Hour Wall-Clock Budget vs `45 calls / 15 min / thinking 6144` (`INFERRED` risk):**
   - Assess whether raising `max_tool_calls` from `30 → 45` and `thinking_budget` from `4096 → 6144` (plus 2 parallel proposers in `v0.26-MiniH2`) creates any risk of hitting the Kaggle 12-hour global session limit across all hidden evaluation tasks — especially once `58954121` (`v0.24-TwoStage`, `30 calls / 15m`) finishes and reveals actual wall-clock latency.
5. **Exact Artifact, Hash, LF, and Comment Verification:**
   - Independently re-verify all SHA-256 hashes, ZIP byte equality against `submission/`, zero unguarded `{identifier}` templates, zero `#` comments in first-party `.py`, and zero edits to historical frozen versions (`B0`–`v0.24-TwoStage`).

---

## 7. Decision Matrix After `58954121` (`Agent_v0.24-TwoStage`) Scores

1. **First action before any submission:** Run read-only Kaggle check to confirm `58954121` transitions from `PENDING` to `COMPLETE`, record its reconciliation receipt under `.local/artifacts/gemma4-v0.24-twostage/submissions/`, and update `docs/versions/Agent_v0.24-TwoStage/VERSION_RECORD.json`.
2. **Branch A — If `Agent_v0.24-TwoStage <= 0.18`:**
   - Request Owner GO to submit **`Agent_v0.25-DeepLean`** (`240C988D97DC...`) after Independent Review 1 PASS on the next daily slot (strongest low-risk Harness 1 upgrade over PB `0.18`).
   - Request Owner GO to submit **`Agent_v0.26-MiniH2`** (`1A4297120BB2...`) after Independent Review 1 PASS (or Fix1 if Review 1 flags a mandatory defect) on the following slot for high-upside architectural diversity.
3. **Branch B — If `Agent_v0.24-TwoStage >= 0.19`:**
   - Confirm Two-Stage Coder→Reviewer lifts Gemma 4 above `0.18`.
   - Consider building **`Agent_v0.25-TwoStage-V2`** (`45 calls / 15m / 120 turns`, `thinking 6144/4096`, leaner Coder/Reviewer prompts retaining `v0.21A` conciseness) AND still evaluate **`Agent_v0.26-MiniH2`** so the 2 Final Submission slots pair two distinct strong architectures before `2026-12-01`.
4. **Final Selection Reminder (`2026-12-01` – `2026-12-02`):**
   - Explicitly select the **2 Final Submissions** in Kaggle UI (preferring 1 best pure single-agent / Harness 1 + 1 best multi-stage / Mini-Harness² if scores are competitive, to hedge against private-split variance).

---

## 8. Exact Reproducible Commands & Rollback Paths

```powershell
# 1. Read-only Kaggle status check
$env:PYTHONIOENCODING='utf-8'; & 'C:\Users\ADMIN\Documents\Project\Name That LLM\.venv_kaggle\Scripts\kaggle.exe' competitions submissions -c gemma-4-developer-agent -v

# 2. Windows contract tests (stdlib-only)
python experiments/gemma4-v0.25-deeplean/tests/test_v025_deeplean_contract.py
python experiments/gemma4-v0.26-minih2/tests/test_v026_minih2_contract.py
```

```bash
# 3. WSL contract tests & offline parallel-handoff smoke (0 real model calls)
wsl -e /root/.local/share/gemma4-validation/r2-s4/20261018T110334Z-bounded-acquisition/harness-venv313/bin/python /mnt/c/Users/ADMIN/Documents/Project/gemma4-dev-agent/experiments/gemma4-v0.25-deeplean/tests/test_v025_deeplean_contract.py
wsl -e /root/.local/share/gemma4-validation/r2-s4/20261018T110334Z-bounded-acquisition/harness-venv313/bin/python /mnt/c/Users/ADMIN/Documents/Project/gemma4-dev-agent/experiments/gemma4-v0.26-minih2/tests/test_v026_minih2_contract.py
wsl -e /root/.local/share/gemma4-validation/r2-s4/20261018T110334Z-bounded-acquisition/harness-venv313/bin/python /mnt/c/Users/ADMIN/Documents/Project/gemma4-dev-agent/.local/artifacts/gemma4-v0.26-minih2/local-validation-v1/smoke_minih2_parallel_handoff.py
```

- **Scoped Rollback Paths (if either candidate is discarded):**
  - `Agent_v0.25-DeepLean`: `experiments/gemma4-v0.25-deeplean/`, `docs/versions/Agent_v0.25-DeepLean/`, `.local/artifacts/gemma4-v0.25-deeplean/`
  - `Agent_v0.26-MiniH2`: `experiments/gemma4-v0.26-minih2/`, `docs/versions/Agent_v0.26-MiniH2/`, `.local/artifacts/gemma4-v0.26-minih2/`
  - This document: `docs/versions/CODEX_KNOWLEDGE_AND_HANDOFF_V025_V026_2026-11-27.md`
