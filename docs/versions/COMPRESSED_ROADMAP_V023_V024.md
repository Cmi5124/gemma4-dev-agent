# Compressed Execution Roadmap (`v0.23` – `v0.24`, Cutoff `2026-12-01`)

Decision date: `2026-11-24` (Asia/Bangkok). Competition deadline: `2026-12-03 06:59 UTC+7` (`https://www.kaggle.com/competitions/gemma-4-developer-agent`).

## 1. Current Verified Baseline & Pending Run

- **Scored Control (`VERIFIED`):** `Agent_v0.21A` (`58691850`, frozen SHA-256 `F029E6E8E5285CA5751ADEF7B1BD4D367777475228493CBCC18D8CC386917126`, 6 pure workspace tools, `temp=0.2`, `thinking_budget=4096`, `30 calls / 15 min / 100 turns`) = **`0.18`** (`SubmissionStatus.COMPLETE`).
- **In-Flight Run (`VERIFIED`):** `Agent_v0.22` (`58789747`, frozen SHA-256 `33B6CE18513A3F352B38C10B83A887C634FEBDC1859C814D790E6860322BED7A`, 6+1 isolated `code_analyzer_agent`, `temp=0.1`, `25 calls / 10 min / 80 turns`) = **`SubmissionStatus.PENDING`** (submitted `2026-11-23T17:52:16.303Z`).

## 2. Rationale for Compression (Why 2–3 High-Leverage Shots Instead of 5 Micro-Deltas)

1. **Verified harness fact (`swegemma/harness/container_setup.py:503-508`):** `setup_git_exclude` already ignores `__pycache__/`, `*.pyc`, `.pytest_cache/`, `*.egg-info/`, `build/`, `dist/`, `.coverage`, and `.adk_exec_*.py` before any agent command runs. In-memory syntax checking (`python3 -B` / `ast.parse`) + an explicit inline sentinel (`INLINE_VERIFY_OK`) is a good clean-hygiene polish, but does **not** merit a standalone Kaggle slot.
2. **Quota & noise floor (`VERIFIED` calendar / `INFERRED` variance):** With 1 submission/day, 10–15h scoring latency, and a hard new-candidate cutoff on `2026-12-01`, only ~4–5 evaluation slots remain. Micro-deltas (`py_compile` swap, minor prompt compaction on 6–9 KB prompts, or unvalidated `thinking_budget` cuts from `3072 -> 2048`) fall below the ~±1-task stochastic noise floor on the public split.
3. **High-leverage harness mechanics verified directly from `swegemma 0.2.11` & `google-adk 1.36.1`:**
   - `_PRUNED_TOP_DIRS` (`agent_runner.py:290-320`) injects depth-3 source paths in `## Workspace Layout` at Turn 1 while hiding `tests/`, `docs_src/`, and `examples/`.
   - Phase 2 verifier (`verification.py:1240`) executes `PYTHONSAFEPATH=1 PYTHONNOUSERSITE=1 python3 -s -m pytest <target> -p no:anyio -o timeout=0 -o python_classes="Test* *Test" -q`.
   - `_extract_declared_tools` (`agent_runner.py:198-247, 452-473`) recurses into `AgentTool` sub-agents, causing `build_agent_prompt` to advertise raw graph tools in Root's user prompt whenever a sub-agent declares them.
   - `SequentialAgent` + `include_contents: none` (`adk_submission/builders/workflows.py`, `google/adk/flows/llm_flows/contents.py`) cleanly hands Stage 1's summary to a fresh 0-history Stage 2 Reviewer with `{problem_description?}` and `{hints?}` from `session.state`, advancing smoothly when Stage 1 omits `submit_patch` (`agent_runner.py:865`).

## 3. Compressed Slot Plan (Strict Parent Gate + `2026-12-01` Cutoff)

| Slot | Candidate | Parent Selection Gate | Bundled Scope |
|---|---|---|---|
| **Slot 1** | **`Agent_v0.23-Pure6`** *(if `v0.22 <= 0.18`)* **OR** **`Agent_v0.23-6plus1`** *(if `v0.22 > 0.18`)* | Wait for `58789747` (`v0.22`) `COMPLETE` score first. Never promote a regressed parent. | Harness-aligned `## Workspace Layout` + `_PRUNED_TOP_DIRS` guidance, Phase-2-aligned `PYTHONSAFEPATH=1 ... pytest -p no:anyio`, clean in-memory `python3 -B` / `ast.parse` + `INLINE_VERIFY_OK` fallback, concise pre-submit Patch Completeness check, proven `30 calls / 15 min / 100 turns` budget. *(If `6plus1` branch wins: also add explicit root guard against leaked `## Code Intelligence Tools` + aligned analyzer invocation criteria.)* |
| **Slot 2** | **`Agent_v0.24-TwoStage`** (`SequentialAgent`: `coder_agent` -> `reviewer_agent`) | Inherits clean 6-tool verified practices (`30/15/100`), zero graph-tool leakage. | Architectural Patch Completeness: Stage 1 (`coder_agent`, 5 tools without `submit_patch`, `output_key: coder_summary`) edits & verifies; Stage 2 (`reviewer_agent`, `include_contents: none`, 6 tools with `submit_patch`) inspects `git diff` + `{problem_description?}` with fresh 0-noise context, catches missed requirements/edge cases, and calls `submit_patch`. |
| **Slots 3–4** *(optional, before `2026-12-01`)* | Evidence-gated refinement on winning branch | Opened only if Slot 1 or Slot 2 yields a clear signal and time allows. | Targeted refinement on the winning lineage; reserve final buffer before `2026-12-01` to select the top 2 `COMPLETE` submissions prior to `2026-12-03 06:59 UTC+7`. |

## 4. Mandatory Gates for Every Candidate

1. Lock parent by exact frozen SHA-256; preserve all historical frozen artifacts unmodified.
2. Run cross-platform stdlib-only contract tests (normal, boundary, invalid, environment, security; zero `#` comments) on both Windows and WSL.
3. Run official WSL structural compiler (`adk-submission 0.2.13` + `google-adk 1.36.1` + `swegemma 0.2.11`) -> `LOCAL_COMPILER_PASS` (`0` real model calls, audit-hook isolated).
4. Keep 3 evidence layers strictly separated: static/compiler PASS, local deterministic/synthetic harness smoke, and official Kaggle score (`BEHAVIORAL_VALIDATION=NOT_RUN` and `HIDDEN_SCORER_PARITY=NOT_VERIFIED` until real official evaluation).
5. At most 1 official Kaggle submission per candidate, strictly after explicit candidate-scoped Owner GO.
