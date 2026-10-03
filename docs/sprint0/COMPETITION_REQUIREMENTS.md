# Gemma 4 Developer Agent — Competition Requirements Baseline v1.3

Date: 2026-10-03
Planning timezone: Asia/Ho_Chi_Minh (GMT+7)
Mode: PLAN_ONLY
Status: CONTRACT_VERIFIED / WORKSPACE_PENDING

## Evidence convention
- `VERIFIED`: direct evidence from current official Kaggle competition pages, owner-provided artifacts, or actual harness output.
- `INFERRED`: derived from verified evidence but not explicitly stated.
- `ASSUMED`: planning assumption; must be revisited if it can change implementation.
- `NOT_VERIFIED`: insufficient direct evidence; cannot be used to declare PASS/READY.

## Main competition — VERIFIED from current official public competition material
1. Competition: Google - The Gemma 4 Developer Agent Competition.
2. Objective: build an autonomous software-engineering agent that navigates repositories and drafts fixes.
3. Main agent/sub-agent model is restricted to `gemma-4-31b-it-qat-w4a16-ct`.
4. LoRA adapters are optional.
5. Organizer-provided tools include ordinary repository/command tools plus graph/embedding tools; graph/embedding use is encouraged but not mandatory.
6. Current public tool surface identified for the agent baseline:
   - `run_command`
   - `submit_patch`
   - `get_status`
   - `read_file`
   - `edit_file`
   - `write_file`
   - `get_code_neighbors`
   - `search_similar_code`
   - `get_code_subgraph`
7. The project must treat the current `HARNESS_README.md` and actual harness behavior as the implementation authority for exact schema, budgets and package restrictions.

## Main timeline
Official UTC deadlines are converted to the project's GMT+7 planning timezone:

| Event | Official UTC | GMT+7 planning time |
|---|---|---|
| Main start | 2026-09-23 | 2026-09-23/24 depending published start time |
| Entry deadline | 2026-11-25 23:59 UTC | **2026-11-26 06:59 GMT+7** |
| Team merger deadline | 2026-11-25 23:59 UTC | **2026-11-26 06:59 GMT+7** |
| Final main submission | 2026-12-02 23:59 UTC | **2026-12-03 06:59 GMT+7** |

## Paper Track — VERIFIED
1. Paper Track is a separate competition/track.
2. Submission is a Kaggle Writeup describing original, unpublished research; participation in main is not required, though this project targets both.
3. Maximum paper scope: 3,000 words.
4. Required content includes title/subtitle, abstract, introduction, methods/experiments, related work and citations.
5. Evaluation has five equally weighted criteria: Novelty, Quality, Relevance, Verifiability and Clarity.
6. Official deadline: 2026-11-12 23:59 UTC = **2026-11-13 06:59 GMT+7**.
7. Paper prize pool shown on the official track: USD 35,000.

## Owner/runtime constraints — FROZEN
1. Competition implementation is hand-written; AI can analyze, design, review, test/debug and assist documentation, but does not provide implementation to paste as the final competition code.
2. No external LLM/API dependency in the competition agent core.
3. Prefer local/offline, reproducible behavior and minimal dependencies.
4. One integrated engineering/research line feeds both main competition and Paper Track.
5. Graph assistance must have a non-graph fallback.
6. LoRA and additional sub-agents are evidence-gated, not default scope.
7. Main Competition joined/rules accepted (owner confirmation, 2026-10-03 GMT+7).
8. Implementation repository host: GitHub; exact repository/worktree TBD until creation.
9. Core capacity baseline: at least 4 owner-hours/day.
10. Development workflow: local hand-written authoring/static checks; Kaggle for official harness/model execution.
11. Local machine is not assumed capable of running the required 31B model and must not be used as evidence for official model behavior.

## Direct harness contract — VERIFIED from current `HARNESS_README.md`
- Submission format is declarative-only; no arbitrary Python agent entrypoint is executed.
- Exactly one root config (`agent.yaml`, `agent.yml`, `root_agent.yaml`, or `root_agent.yml`) must exist at archive root.
- Optional `eval_config.yaml` supports `timeout_seconds`, `max_tool_calls`, `max_time_minutes`, and `max_turns`.
- Total unpacked submission size must be < 3 GiB.
- Allowed competition base model is `gemma-4-31b-it-qat-w4a16-ct`; all agents share one base model.
- Evaluation host uses 4 x NVIDIA L4 24 GiB, tensor parallel 4, with `max_model_len=32768`.
- LoRA serving supports up to 8 adapters and max rank 128, within the total archive budget.
- Sandbox is offline with 4 GiB RAM, 2 vCPU, and `/workspace` as working directory.
- Harness/inference defaults include 60 min session, 100 tool calls, 500 turns, 300 s single-command timeout, 5,000-char command output, 150-line/10,000-char file reads.
- Sample starter budget documented by the harness is 1 min, 10 tool calls, 50 turns.
- Context compaction uses interval 5, overlap 2, token threshold 14,336, event retention 5.
- All 9 built-in tools and their budget behavior are now directly verified.
- Test/config modifications are reset before Phase 2 verification; underlying library code must be fixed.

## Still NOT_VERIFIED / separate from implementation contract
- Main Competition exact daily submission limit/final selection mechanics.
- Main Competition exact team-size and winner licensing obligations.
- Current graph/embedding file integrity for every task (must be checked by actual task runs).
- Exact contents of the starter `sample_submission/` directory; useful as a reference but no longer required to freeze the schema because the harness document is authoritative.

## Remaining authoritative artifacts/actions
- Copy the small `sample_submission/` text/config files when convenient during Sprint 1.
- Create/select the actual GitHub repository + local worktree before implementation edits.
- Retain official rules text for any licensing/team/submission-limit decision.

## Public sources checked on 2026-10-03
- Official Main Competition overview/data pages on Kaggle.
- Official Paper Track overview on Kaggle.

## Gate
Competition contract: `PASS`.
Implementation readiness: `WORKSPACE_PENDING` until the exact GitHub repository/local worktree is created and recorded.
No implementation decision may rely on a remaining `NOT_VERIFIED` competition-rule item.
