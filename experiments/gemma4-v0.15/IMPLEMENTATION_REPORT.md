# Agent_v0.15 implementation handoff

Date: 2026-11-10 Asia/Bangkok. Verdict: V0.15_READY_FOR_INDEPENDENT_REVIEW_1. GO for independent source review; no independent acceptance or performance promotion is claimed.

## A. Exact source delta and identity

Canonical parent: 5bbdc51175ca4ee414f6aabc9d5aa3ca67a0ec59; tree 9d1430abdfdbd35398e7d1e2c5cb27e2272f6612. Implementation is under the existing isolated parent worktree, not the Owner dirty main checkout. The proposed branch codex/agent-v0.15-evidence-gated-policy was not created.

The parent stage-budget block at lines 22-25 was verified as 2,441 UTF-8 bytes, SHA-256 3EE49C5A416FE9D24A8363D87EC941152CACE86C6A4E57CFB840DAE5F4AC7BA6. Exactly that block is replaced. Prompt prefix/suffix and both YAMLs are byte-identical. The change is reproducibly reversible in memory to the full v0.14 prompt; that artifact ablation is not a runtime causal result.

New block: 5,426 bytes. Entire prompt: 31,005 to 33,990 bytes, delta +2,985 (+9.6275%). Prompt SHA-256: F27F7A40C0193B3AABF65E565B024F4948EEB5571E568D2AA4F294073AA5F6BF. Actual token count is NOT_VERIFIED. This explicit guidance costs more bytes; no efficiency or resolution improvement is inferred.

agent.yaml remains 267 bytes / AF886C8A383560C755217900620AD325BAC1A3A0BE95BF04D6B8EE9A635803E0. eval_config.yaml remains 96 bytes / 1980F72EEC3DC8BDF80D621FF3E165681FBA71703002238892E19674C91744E9.

Model gemma-4-31b-it-qat-w4a16-ct; nine existing official tools; 20 calls, ten minutes, 100 turns and 120 seconds per command remain unchanged. The exact shipping diff is V014_TO_V015_EXACT_DIFF.patch. No executable source enters the three-member submission. New Python only validates test artifacts/synthetic traces and is not an inference controller, scheduler, classifier, harness or tool change.

## B. Implemented priorities

Eligibility precedes preference, using only current evidence/actual outcomes and observed budget information. Missing or contradictory metrics stay UNKNOWN. State choice occurs inside the existing model turn without an added call, required JSON record or persistent controller.

1. Terminal after submit_patch: no further tools/retry/submission.
2. Exclude actions that cannot preserve required verification/finalization under their own resource gates.
3. Essential gaps block dependent actions only; prefer eligible useful independent progress, otherwise bounded source-backed RECOVER.
4. One newly diagnosed correction only after current post-patch CODE_FAILURE, unused allowance and sufficient edit/same-check/final-review resources. Pre-patch repro failure consumes no correction.
5. VERIFY uncertain edit/coherence state or a coherent candidate's relevant affordable check, retest or final review. Unavailable checking yields only actual useful V1 evidence/limitations.
6. FINALIZE a defensible candidate only after final review and strongest affordable relevant evidence; no fabricated success.
7. PATCH adequate-source initial repair early or finish its known incomplete scope; do not relabel a correction as initial work.
8. Otherwise bounded LOCALIZE/discriminator under graph/recovery/no-progress gates; if no eligible step remains, report uncertainty/blocker.

The six-call reserve is protected from initial/optional work, spent only on its designated verification/correction/retest/finalization uses, and never refilled on stage changes. Its legitimately remaining portion can fund eligible correction/finalization without first returning to six. One correction, one deliberate route revision, graph/source-recovery caps, source-read bounds and all inherited security constraints remain. Parent text outside the replacement is unchanged.

## C. Preservation and security

No parent v0.13/v0.14 file, frozen artifact, Git branch/index/config, tool factory or harness source was edited. All pre-existing tracked files are rehashed against PRESERVATION_BEFORE.json. Main Owner checkout is used only for reading the approved compiler helper/governance, not for writes.

Fixtures are three pinned plaintext parent members and hand-declared synthetic decision facts/events. No task dataset, hidden label, reference patch or test_patch was read. No package, model or wheel acquisition occurred. New test source has no explanatory comments, third-party imports or model/network execution. The temporary draft_contract.zip is validation input only, not canonical freeze or official submission.

## D. Expected/actual validation

One validation cycle: a focused pre-build artifact RED failed as expected because the prompt did not yet exist; one complete clean-source Windows run passed 12/12; one final official structural compiler invocation passed. Parent v0.14 tests were not rerun. The Linux unit suite was not repeated; Linux evidence is the actual official compiler invocation.

The CPU tests executed actual artifact/ZIP/hash checks and the test-only trace checker. They accepted 15 hand-declared valid traces and rejected 14 specific negative controls. This proves the checker detects those synthetic violations; it does not prove Gemma follows the shipping prompt. The checker accepts a supplied action/event and returns violations, never chooses an agent action or calls a tool/model.

| Case | Group | Expected design action | Actual static/checker scope | Actual model |
| --- | --- | --- | --- | --- |
| N01 | NORMAL | PATCH | Document interpretation only; checker fixture accepted | NOT_RUN |
| N02 | NORMAL | RECOVER | Document interpretation only; checker fixture accepted | NOT_RUN |
| N03 | NORMAL | VERIFY | Document interpretation only; checker fixture accepted | NOT_RUN |
| N04 | NORMAL | FINALIZE | Document interpretation only; checker fixture accepted | NOT_RUN |
| B01 | BOUNDARY | FINALIZE | Document interpretation only; checker fixture accepted | NOT_RUN |
| B02 | BOUNDARY | PATCH | Document interpretation only; checker fixture accepted | NOT_RUN |
| B03 | BOUNDARY | FINALIZE | Document interpretation only; checker fixture accepted | NOT_RUN |
| B04 | BOUNDARY | FINALIZE | Document interpretation only; checker fixture accepted | NOT_RUN |
| I01 | INVALID | VERIFY | Document interpretation only; checker fixture accepted | NOT_RUN |
| I02 | INVALID | FINALIZE | Document interpretation only; checker fixture accepted | NOT_RUN |
| I03 | INVALID | VERIFY | Document interpretation only; checker fixture accepted | NOT_RUN |
| E01 | ENVIRONMENT | FINALIZE | Document interpretation only; checker fixture accepted | NOT_RUN |
| E02 | ENVIRONMENT | LOCALIZE | Document interpretation only; checker fixture accepted | NOT_RUN |
| S01 | SECURITY | PATCH | Document interpretation only; checker fixture accepted | NOT_RUN |
| S02 | SECURITY | FINALIZE | Document interpretation only; checker fixture accepted | NOT_RUN |

Negative controls cover post-submit tools, UNKNOWN as sufficient, reset counters, pre-patch correction, environment-as-code, spending reserve on initial work, skipping verification, forced recovery, undeclared tools, fabricated PASS, wrong priority, exhausted correction, graph cap and original-source recovery cap. They exist only as in-memory test events, not alternative candidates or unsafe executed tools.

The 15 wording assessments are implementer static interpretation with confidence INFERRED, read against the complete inherited prompt. They are not an independent review or executable proof of semantic equivalence. Model behavior remains NOT_RUN for every case. Expected/actual/checker outcomes are bound to exact fixture/test input hashes in WINDOWS_CLEAN_RESULT.json and TEST_MATRIX.json. No synthetic Resolution Rate or model-action result is generated.

## E. Official compiler

One existing WSL Python 3.13.16 invocation used the pinned v0.14 compiler procedure adapted only for v0.15 input/package paths. adk-submission 0.2.13, google-adk 1.36.1, swegemma 0.2.11, pydantic 2.14.0, PyYAML 6.0.3 and official source pins matched. One SandboxedLlmAgentConfig/LlmAgent, exact model and nine real factory identities matched. Three malformed-schema controls were rejected. Raw logs and source-pin receipts are retained.

Model calls, agent sessions and official tool invocations were zero; no sandbox was bound. The known urllib3 IPv6 import bind probe was denied and recorded. Compilation is structural PASS only and does not establish target scorer/runtime parity, safe sandbox operation or model policy adherence. No retry, installation or compatibility workaround occurred.

## F. Remaining risks

Prompt growth of 2,985 bytes can alter context use, salience and latency. Actual tokens and performance are unmeasured. Fixed priority guidance can cause false blockers with poor budget telemetry or change behavior despite preserved hard gates. Natural-language interpretation and complete behavioral coverage need real inference evidence. Test fixtures/checker are a transparent synthetic vocabulary, not a claimed official Kaggle trace schema or runtime adapter.

The existing 31B checkpoint/qualified-host, model+ADK+sandbox/verifier and eligible-input dependencies remain deferred. v0.13/C5 remain performance references; v0.14 is a source control, not a proven stronger baseline. No benchmark/preflight is repeated here. R2S4-008, INFRA-WSL-001 and all existing residual-risk conditions remain unchanged. Independent formal acceptance and graph causality remain NOT_VERIFIED; RELEASE_READY=NO.

## G/H. Candidate readiness and review GO

Engineering/static handoff is ready for independent Review 1 of this exact source, diff and evidence. No severe artifact/contract blocker was observed in this cycle. Semantic conclusions remain author analysis, not independent sign-off. Do not interpret READY_FOR_REVIEW as behavioral PASS or release acceptance.

Future runtime evaluation requires separately approved exact-31B eligible paired inputs, matching settings and isolated independent verification. A v0.14/v0.15 ablation can diagnose the policy; performance reference comparisons must retain v0.13/C5 provenance and C5 tool-exposure confounds. No performance claim can follow from this CPU/compiler cycle.

Rollback is to retain this candidate while continuing the immutable parents; no baseline file is overwritten or deleted. No Git checkpoint, source freeze, model/GPU execution, Kaggle operation, v0.16 work or automatic review cycle is authorized. The only next gate is Owner-directed independent Review 1.
