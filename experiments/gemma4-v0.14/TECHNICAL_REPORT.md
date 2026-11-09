# Agent_v0.14 performance optimization sprint

Report date: 2026-11-08, Asia/Bangkok. Local development only.

## Decision

GO for independent Review 1 of this single local candidate. NO-GO for replacing the baseline, claiming performance improvement, freeze, release or Kaggle execution. PERFORMANCE_IMPROVEMENT=NOT_VERIFIED. RELEASE_READY=NO. INDEPENDENT_REVIEW=NOT_VERIFIED. FREEZE_STATUS=NOT_FROZEN. GIT_MUTATION=NONE.

The one shipping change compacts the four stage-allocation bullets at prompt lines 22-25. Source-backed routing, graph, recovery, verification and finalization sections outside that block are byte-identical. Both YAMLs are byte-identical to v0.13. No runtime code, scheduler, tools, oracle or dependency is added to the submission. Supporting Python is test/evidence tooling only.

## Evidence and selected optimization

VERIFIED: parent is Git commit d5d6ba061be653e23665ffd26735bb178860f42e on checkpoint/r2-s4-gate-review-20261019. Its three shipping files match the canonical v0.13 ZIP with SHA-256 5E5C36DDC73ABD8630008B4774C6DBC085D9AE2FCF94BC0B394E017D95ABDD34. Reference text fixtures were read from the commit and compared against the frozen members before candidate construction. They are portable test inputs, not a copied frozen ZIP.

VERIFIED: C5 source commit 2ffcb39caab8f2c27a1c76c3c4e20d6f42f9d826 matches its frozen ZIP, SHA-256 545727C90CFD09F2CC6436DA3AB12A437ED36982F809E7FE7A2F276165CD5DA0. C5 prompt is 13,884 bytes with six declared tools. v0.13 prompt is 31,429 bytes with nine tools. Their many prompt and tool-exposure differences confound the aggregate score comparison. Exact member hashes and inspected delivery inventories are in EVIDENCE_REVIEW.json.

Owner-reported scores are C5=0.17 and v0.13=0.13. v0.13 SCORE_PROVENANCE=OWNER_SCREENSHOT and ARTIFACT_MAPPING=NOT_VERIFIED remain unchanged. No current official score or per-task outcome was acquired. The target above 0.17 is a research objective.

NOT_VERIFIED: unnecessary tool calls, overly broad localization, graph/search with no new information, incorrect verification allocation, budget exhaustion and stage-decision failures for scored C5/v0.13 tasks. The inspected delivery/auth/CPU-carrier files and static/synthetic receipts do not establish scored SWE trajectories. This is a bounded evidence search, not a claim that no trace exists anywhere. No reference patches, test_patch, hidden labels or hidden scorer tasks were opened.

INFERRED: duplicated budget, recovery and finalization instructions impose avoidable input overhead. Compaction was selected because its byte cost and scope are measurable without inventing task behavior. A lower instruction byte count might affect context use or attention. Token count, model adherence and runtime benefit remain NOT_VERIFIED. Regression root cause is NOT_CONFIRMED. The measured reduction is small, so this candidate is an inexpensive hypothesis probe rather than an established high-impact repair.

## Exact delta and preserved contract

| Property | v0.13 | v0.14 | Actual result |
| --- | --- | --- | --- |
| Entire prompt UTF-8 bytes | 31,429 | 31,005 | 424 fewer, 1.3491% |
| Stage-block UTF-8 bytes | 2,865 | 2,441 | 14.7993% reduction within block |
| Model | gemma-4-31b-it-qat-w4a16-ct | same | Byte parity in YAML; compiler PASS |
| Official tools | 9 | same exact ordered factories | Compiler identity PASS |
| Calls / issue minutes / turns / command seconds | 20 / 10 / 100 / 120 | unchanged | YAML byte parity and schema PASS |
| Other prompt content | frozen parent bytes | unchanged | Exact reversible transformation PASS |
| Runtime implementation or dependencies | parent | unchanged | No new submission module/dependency |

Prompt SHA-256 is 889077727E9E2D826FA31AAC77C5B8E1CB08764380BA4DEC619580173151E238. Agent YAML SHA-256 is AF886C8A383560C755217900620AD325BAC1A3A0BE95BF04D6B8EE9A635803E0. Evaluation YAML SHA-256 is 1980F72EEC3DC8BDF80D621FF3E165681FBA71703002238892E19674C91744E9.

PROMPT_CHANGE_CONTRACT.json contains the exact old/new blocks, baseline commit, three member identities and 28 textual obligation witnesses. Retained obligations cover current-source evidence, unknown-resource stopping, no counter replenishment, source-grounded edit, conditional graph/recovery, protected tests, six-call reserve, one correction, V0-V4, environment/code distinction, no-progress stopping and exactly-once final submit_patch. This mapping is static editorial coverage; it does not prove equal model interpretation.

The unified diff is evidence/local-validation-v1/V013_TO_V014_EXACT_DIFF.patch. No original baseline file was edited. Supporting files are the change contract, README, technical report, issue-ledger handoff event, one stdlib test file and three plain-text baseline fixtures. All are under experiments/gemma4-v0.14/. Source identity is in SOURCE_SHA256_MANIFEST.json.

## One structured evaluation

| Group | Expected | Actual | Scope |
| --- | --- | --- | --- |
| Normal, 4 cases | Exact source/YAML contract, byte-restoration ablation, deterministic ZIP | PASS | Static contracts |
| Boundary, 3 cases | Unique replacement, exact UTF-8 reduction, 28 obligation witnesses | PASS | Text/byte limits |
| Invalid input, 3 cases | Reject unrelated prompt/YAML/hash/reference mutations | PASS | Synthetic negative controls |
| Environment, 3 cases | Reject missing files/reference and propagate permission failure | PASS | Mock/local file inputs |
| Security, 3 cases | Reject ZIP path/symlink members; exclude runtime imports and code comments | PASS | Synthetic local archive controls |
| Official compiler | Pinned compiler schema and nine real registered factories | PASS, one invocation | Structural, no tool invocation |
| Actual paired SWE tasks | Identical eligible inputs, isolated runtime, independent patch verifier | NOT_RUN / BLOCKED | Prerequisites not established |
| Resolution Rate / task wins-ties-losses | Independent verified task outcomes | NOT_RUN | No numeric value inferred |
| Tool efficiency / latency / first useful edit | Genuine per-task traces | NOT_RUN | Not inferred from byte counts |
| Runtime regression / model adherence | Matched runtime observations | NOT_VERIFIED | Compilation does not establish this |

Sixteen unique tests passed on the Windows working source, an isolated Windows source copy and an isolated WSL source copy, 16 executions per environment. These are not 48 independent benchmark tasks. A pre-build focused RED check failed with the expected missing-candidate ValueError, exit 1. Five groups are represented in TEST_MATRIX.json with raw evidence paths.

Windows command: Python314/python.exe -I -S -B -m unittest discover -s experiments/gemma4-v0.14/tests -p test_v014_contract.py -v. Clean-source commands, cwd, elapsed time, exit code and complete source hashes are recorded in CLEAN_WINDOWS.json and CLEAN_WSL.json. Windows uses Python 3.14.6 and WSL Python 3.13.16. Neither test source depends on Owner Documents/Data paths or external artifacts. Syntax and no-explanatory-comment checks passed for the test and two evidence helpers. No new linter/type-checker dependency was installed.

Official compiler command uses the existing isolated WSL harness-venv313 interpreter, -I -B and evidence/local-validation-v1/compile_v014_once.py. The helper is the original v0.13 compiler helper with only its input-manifest filename changed. The exact provenance is recorded. adk-submission 0.2.13, google-adk 1.36.1, swegemma 0.2.11, pydantic 2.14.0 and PyYAML 6.0.3 plus nine source pins were verified. It returned one SandboxedLlmAgentConfig and an LlmAgent bound to the correct nine factories. Three malformed schema controls were rejected. Agent sessions, model calls and official tool invocations were zero; no sandbox was bound. The known urllib3 import-time IPv6 bind probe was denied and preserved in raw compiler evidence. No target-runtime parity or hidden scorer PASS is claimed.

Baseline 145-test evidence was reused rather than rerun. The historical receipt and stdout/stderr checksums match; all 16 recorded suite source inputs match their qualified hashes. Parent evidence remains applicable to the unchanged parent. It is not relabeled a v0.14 behavioral PASS. Copied receipts and applicability checks are in parent-receipts/ and PARENT_RECEIPT_APPLICABILITY.json.

Ablation: replacing only the compact block in memory with the original block reconstructs the full frozen v0.13 prompt byte-for-byte, SHA-256 E62B9E8117BE4B445CBDA0DCF40E74777A60DEEE5A44797E9A24AEC04D2CA3E4. No third candidate was created. This tests single-factor artifact identity, not graph causality or model behavior. A temporary draft_contract.zip checks the three-member submission format; it is not a frozen or official submission artifact.

## Minimum future falsification experiment

Reuse existing evaluation facilities after prerequisites are actually established. Counterbalance two documented eligible development tasks as A:v0.13/v0.14 and B:v0.14/v0.13, four evaluations maximum. Pin the exact same 31B checkpoint/revision, runtime, decoding, nine tools and all four budgets. Use an independent pristine repository, agent context and artifact directory per cell, plus independent patch/test verification. Do not use requests_7315 or fastapi_13537 as an approved clean roster; their UNKNOWN access history is retained. No renewed infrastructure audit was performed.

Record candidate/task identity, model and tool attempts, useful first edit, evidence-based redundant-call annotations, graph errors/fallback, selected test/patch validity, independent resolution, call/time consumption, termination reason and cleanup. Judge efficiency within matching verified-outcome strata; early failure is not an efficiency win. Any serious correctness/security regression stops promotion. Reduced tokens/calls alone cannot promote a candidate. Two tasks are diagnostic, not statistical proof. A broader representative matched evaluation is needed for an improvement claim.

The existing task eligibility, supported model+sandbox route, verifier/telemetry and explicit execution permissions are not established here. Paired evaluation remains BLOCKED, with details in PAIRED_EVALUATION_STATUS.json. Four task budgets total at most 2,400 agent seconds; setup/verification and GPU topology/quota are not silently included or guessed. No GPU or remote operation is authorized in this sprint.

## Residual risks, preservation and rollback

Wording compaction can alter model salience despite textual coverage. Byte reduction is not token reduction and cannot predict Resolution Rate. C5/v0.13 score provenance and artifact mapping remain limited. Independent Review 1 is required by governance for this new version; no independent PASS or extra review cycle was created. Reader Review 4, post-IR001 integration, inherited v0.13 independent acceptance and all existing release risks remain unchanged. R2S4-008 remains P1 OPEN_NOT_VERIFIED. INFRA-WSL-001 remains P1 ROOT_CAUSE_UNRESOLVED with its accepted operating conditions preserved.

PRESERVATION_AFTER.json compares 828 previously existing tracked/relevant v0.13/C5 files, canonical ZIPs, dirty tracked worktree bytes, HEAD/branch, status and raw Git index identity against the pre-change snapshot. This is an explicit checked scope, not an assertion that every untracked file on the disk was rehashed. No Git command with mutation rights was executed. Historical evidence and freezes were not regenerated.

Rollback requires no baseline rewrite: continue using frozen v0.13 and retain v0.14 separately under PRESERVE_ALL_NO_AUTOMATIC_DELETE. No automatic deletion, overwrite, staging, commit, push, freeze, score submission or version promotion is included. Packaging the review evidence retains its original and creates one byte-identical no-overwrite copy in Downloads.

Next action: independent Review 1 of the candidate and this exact evidence. Performance acceptance remains NO-GO until a separately authorized, eligible and supported matched runtime experiment supplies actual outcomes. No further static audit is proposed.

## Authority references

Current Owner Agent_v0.14 LIMITED IMPLEMENT / TEST request is the implementation authority. AGENTS.md and docs/governance/CASR_GOVERNANCE_CURRENT.md remain unchanged. The current PROMT-IT document at https://raw.githubusercontent.com/Cmi5124/promt-it-ai-agent/main/PROMT-IT-AI-AGENT.md was read as a reference; it does not add permissions or supersede scoped project governance. Existing historical permissions are not replayed.
